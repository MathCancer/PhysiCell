"""
  add_missing_custom_data.py - fix a common <custom_data> mismatch: add to the FIRST
  <cell_definition>'s <custom_data> every variable that another cell definition defines but
  the first one doesn't (PhysiCell requires every cell definition to end up with the same
  custom_data variables; see check_custom_data.py).

  Each added variable is copied as written in the first other cell definition that has it
  (value, units, description, conserved). If cell definitions disagree on its value, a note
  is printed. Since the other cell definitions inherit from the first one, the ones that
  didn't list a variable will now get this value.

  Without --apply this is a dry run that only lists what would be added. With --apply, each
  file is edited IN PLACE (the new lines are inserted at the end of the first cell definition's
  <custom_data> block; the rest of the file, including formatting and comments, is unchanged),
  so make a backup first.

  Not handled: a first cell definition with no <custom_data>...</custom_data> block (the script
  stops), variables missing from cell definitions other than the first, and scalar/vector or
  vector-length conflicts (run check_custom_data.py afterwards).

  Usage:
    python beta/add_missing_custom_data.py [--apply] file.xml [more.xml ...]
"""
import re, sys, xml.etree.ElementTree as ET

def plan(path):
    root = ET.parse(path).getroot()
    cds = root.findall("cell_definitions/cell_definition")
    first = cds[0]
    have = {c.tag for c in (first.find("custom_data") if first.find("custom_data") is not None else [])}
    add, notes = {}, []
    for cd in cds[1:]:
        for c in (cd.find("custom_data") if cd.find("custom_data") is not None else []):
            if c.tag in have:
                continue
            if c.tag in add:
                if (add[c.tag][1].text or "").strip() != (c.text or "").strip():
                    notes.append(f'{c.tag}: "{cd.get("name")}" has {c.text!r}, using {add[c.tag][1].text!r} from "{add[c.tag][0]}"')
                continue
            add[c.tag] = (cd.get("name"), c)
    return first, add, notes

def element_line(e):
    attrs = "".join(f' {k}="{v}"' for k, v in e.attrib.items())
    return f"<{e.tag}{attrs}>{(e.text or '').strip()}</{e.tag}>"

def apply(path, first, add):
    text = open(path).read()
    # locate the first <cell_definition ...> ... </cell_definition>
    m = re.search(r"<cell_definition\b[^>]*>", text)
    end = text.index("</cell_definition>", m.end())
    block = text[m.end():end]
    cdm = re.search(r"<custom_data\s*>(.*?)</custom_data>", block, re.S)
    if cdm is None:
        raise SystemExit(f"{path}: first cell definition has no <custom_data>...</custom_data> block; not handled")
    inner = cdm.group(1)
    child_indent = re.search(r"\n([ \t]*)<", inner)
    indent = child_indent.group(1) if child_indent else "    "
    stripped = inner.rstrip(" \t")
    new_inner = stripped + "".join(f"{'' if stripped.endswith(chr(10)) and i==0 else chr(10)}{indent}{element_line(e)}" for i, (_, e) in enumerate(add.values()))
    if not new_inner.endswith("\n"):
        closing_indent = re.search(r"\n([ \t]*)$", inner)
        new_inner += "\n" + (closing_indent.group(1) if closing_indent else "")
    else:
        new_inner += inner[len(stripped):]
    pos = m.end() + cdm.start(1)
    text = text[:pos] + new_inner + text[m.end() + cdm.end(1):]
    open(path, "w").write(text)

do_apply = "--apply" in sys.argv
for path in [a for a in sys.argv[1:] if a != "--apply"]:
    first, add, notes = plan(path)
    print(f'{path}: first = "{first.get("name")}" (ID {first.get("ID")}); add {len(add)}')
    for var, (src, e) in add.items():
        print(f"    + {element_line(e)}   (from \"{src}\")")
    for n in notes:
        print(f"    note: {n}")
    if do_apply and add:
        apply(path, first, add)
