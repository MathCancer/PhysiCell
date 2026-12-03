"""
  xml_hier2flat.py - convert a hierarchical PhysiCell_settings.xml (whose <cell_definition>s
  inherit from one another) into a "flat" one in which every <cell_definition> is complete
  and explicit, with no "parent_type" attribute.

  Inheritance is resolved the way PhysiCell's parser does it
  (initialize_cell_definition_from_pugixml in core/PhysiCell_cell.cpp):

  - The cell definition named "default" (or with ID="0") is the base and inherits nothing.
  - Every other cell definition starts as a copy of its (already flattened) parent:
      * parent_type="X", if X is a cell definition that appears EARLIER in the file;
      * otherwise the default cell definition ("implicit" inheritance). In that case, unless
        <options><legacy_cell_defaults_copy> is true, PhysiCell zeroes motility, chemotaxis,
        secretion, cell interactions (attack_damage_rate = 1), transformation rates, and
        asymmetric division probabilities before applying the cell definition's own values.
  - The cell definition's own elements then override the copy, element by element. Elements
    in lists are matched by tag plus their identifying attribute (name, substrate, index,
    start_index/end_index, code), so a child can override one substrate, one phase duration,
    one custom_data variable, etc. An empty <custom_data/> keeps all inherited variables.
  - Special cases, as in PhysiCell:
      * <cycle> with a different model code than the parent's replaces the parent's cycle.
      * phase_durations and phase_transition_rates are alternatives: giving one drops the other.
      * dead_phagocytosis_rate in a child replaces the parent's apoptotic/necrotic/other_dead
        phagocytosis rates (unless the child also gives those).
      * <intracellular> and <initial_parameter_distributions> are NOT inherited: only the cell
        definition's own blocks are kept.

  Everything outside <cell_definitions> is copied unchanged (XML comments are kept). Comments
  inside a parent cell definition are not repeated in its children, and comments inside a child
  cell definition that inherits are dropped.

  custom_data check (same rule as beta/check_custom_data.py and PhysiCell's startup check):
  after flattening, every cell definition must have the same set of <custom_data> variable
  names (if no parent_type is used at all, the <custom_data> blocks as written must match,
  as in PhysiCell). A child that adds a variable (in its own <custom_data> or via its parent) or lacks one
  is reported, with where the extra variable came from. PhysiCell refuses to run such a model.

  Usage:
    python beta/xml_hier2flat.py hierarchical.xml [-o flat.xml] [--check]

    -o        output file (default: <input name>_flat.xml next to the input; never the input
              itself unless given explicitly)
    --check   only report inheritance and custom_data problems; don't write a file

  Exit status: 0 on success, 1 on an inheritance or custom_data problem (the output is still
  written unless --check), 2 if the input can't be read.
"""
import sys
import os
import copy
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_custom_data import custom_data_names

# attributes that identify one element among same-tag siblings
KEY_ATTRS = ("name", "substrate", "index", "start_index", "end_index", "code")

# elements that occur once even though they carry one of KEY_ATTRS (e.g. <cycle code=.. name=..>)
SINGLETON_TAGS = ("cycle",)

# a <cycle> or death <model> holds one of these alternative ways to give phase timing
PHASE_TIMING_TAGS = ("phase_durations", "phase_transition_rates", "transition_rates")

DEAD_PHAGOCYTOSIS_TAGS = ("apoptotic_phagocytosis_rate", "necrotic_phagocytosis_rate",
                          "other_dead_phagocytosis_rate")

# blocks that PhysiCell reads only from the cell definition's own XML node
NOT_INHERITED = ("phenotype/intracellular", "initial_parameter_distributions")


def check_custom_data(original_cds, flat, parent_of):
    """Compare the flattened cell definitions' custom_data variables (= the variables each
    cell definition ends up with after inheritance, as PhysiCell checks them) against the base
    cell definition. Return a list of report lines; empty if they all match."""
    if not flat:
        return []
    own = {cd.get("name"): custom_data_names(cd) for cd in original_cds}
    # As PhysiCell does: without any parent_type, the <custom_data> blocks as written must match
    literal = not any(cd.get("parent_type") is not None for cd in original_cds)
    names = own if literal else {name: custom_data_names(cd) for name, cd in flat.items()}
    ref = next((n for n in flat if is_base(flat[n])), next(iter(flat)))

    def introduced_by(name, var):
        """The ancestor (or the cell definition itself) furthest up the chain that lists var."""
        origin, n = None, name
        while n is not None and n != ref:
            if var in own.get(n, set()):
                origin = n
            n = parent_of.get(n)
        return origin

    lines = []
    for name, vars_ in names.items():
        if name == ref or vars_ == names[ref]:
            continue
        lines.append(f'  cell definition "{name}":')
        for var in sorted(names[ref] - vars_):
            lines.append(f"    missing: {var}")
        for var in sorted(vars_ - names[ref]):
            origin = introduced_by(name, var)
            where = ("its own <custom_data>" if origin == name
                     else f'inherited from "{origin}"' if origin else "unknown origin")
            lines.append(f"    extra:   {var}  ({where})")
    if lines:
        what = ("the variables listed in each <custom_data> block (no parent_type is used)"
                if literal else "each cell definition's variables after inheritance")
        lines.insert(0, f'  Comparing {what} against "{ref}":')
    return lines


def is_base(cd):
    return cd.get("name") == "default" or cd.get("ID") == "0"


def same_element(a, b):
    """True if b (from the child) overrides a (from the parent)."""
    if a.tag != b.tag:
        return False
    if a.tag in SINGLETON_TAGS:
        return True
    shared = [k for k in KEY_ATTRS if k in a.attrib and k in b.attrib]
    if shared:
        return all(a.get(k) == b.get(k) for k in shared)
    # neither identifies itself: match by tag alone
    return not any(k in a.attrib for k in KEY_ATTRS) and not any(k in b.attrib for k in KEY_ATTRS)


def merge(parent, child):
    """Return a new element: parent's content overridden by child's."""
    result = copy.deepcopy(parent)
    result.attrib.update(child.attrib)

    if len(child) == 0:
        # A leaf in the child. If the parent's element has sub-elements (e.g. an empty
        # <custom_data/> in the child), there is nothing to override; otherwise take the value.
        if len(parent) == 0:
            result.text = child.text
        return result

    # PhysiCell: a different cycle model does not inherit the parent's cycle data
    if child.tag == "cycle" and "code" in child.attrib and child.get("code") != parent.get("code"):
        return copy.deepcopy(child)

    child_tags = {c.tag for c in child}
    if child.tag in ("cycle", "model") and child_tags & set(PHASE_TIMING_TAGS):
        for old in [c for c in result if c.tag in PHASE_TIMING_TAGS and c.tag not in child_tags]:
            result.remove(old)
    if child.tag == "cell_interactions" and "dead_phagocytosis_rate" in child_tags:
        for old in [c for c in result if c.tag in DEAD_PHAGOCYTOSIS_TAGS and c.tag not in child_tags]:
            result.remove(old)

    for c in child:
        if not isinstance(c.tag, str):  # comment
            continue
        match = next((r for r in result if isinstance(r.tag, str) and same_element(r, c)), None)
        if match is None:
            result.append(copy.deepcopy(c))
        else:
            idx = list(result).index(match)
            result.remove(match)
            result.insert(idx, merge(match, c))

    # keep the order the schema expects: dead_phagocytosis_rate comes first
    dead = result.find("dead_phagocytosis_rate")
    if result.tag == "cell_interactions" and dead is not None:
        result.remove(dead)
        result.insert(0, dead)
    return result


def strip_comments(elem):
    for c in list(elem):
        if not isinstance(c.tag, str):
            elem.remove(c)
        else:
            strip_comments(c)


def set_all(elem, xpath, value):
    if elem is None:
        return
    for e in elem.findall(xpath):
        if len(e) == 0:
            e.text = value


def zero_for_implicit_default(cd):
    """Apply PhysiCell's April-2022 bugfix to a copy of the default cell definition."""
    ph = cd.find("phenotype")
    if ph is None:
        return
    set_all(ph, "motility/options/enabled", "false")
    set_all(ph, "motility/options/chemotaxis/enabled", "false")
    set_all(ph, "motility/options/advanced_chemotaxis/enabled", "false")
    set_all(ph, "motility/options/advanced_chemotaxis/chemotactic_sensitivities/chemotactic_sensitivity", "0")
    for tag in ("secretion_rate", "secretion_target", "uptake_rate", "net_export_rate"):
        set_all(ph, f"secretion/substrate/{tag}", "0")
    ci = ph.find("cell_interactions")
    for tag in DEAD_PHAGOCYTOSIS_TAGS + ("dead_phagocytosis_rate",):
        set_all(ci, tag, "0")
    set_all(ci, "live_phagocytosis_rates/phagocytosis_rate", "0")
    set_all(ci, "attack_rates/attack_rate", "0")
    set_all(ci, "fusion_rates/fusion_rate", "0")
    set_all(ci, "attack_damage_rate", "1")
    set_all(ph, "cell_transformations/transformation_rates/transformation_rate", "0")
    set_all(ph, "cycle/standard_asymmetric_division/asymmetric_division_probability", "0")


def remove_path(elem, path):
    parent_path, _, tag = path.rpartition("/")
    parent = elem.find(parent_path) if parent_path else elem
    if parent is not None:
        for e in parent.findall(tag):
            parent.remove(e)


def flatten(root):
    """Flatten root's <cell_definitions> in place. Return (report_lines, problems, cds, flat,
    parent_of): the original cell definition elements, {name: flattened element}, and
    {name: name of the cell definition it inherits from, or None}."""
    cell_defs_node = root.find("cell_definitions")
    if cell_defs_node is None:
        return ["no <cell_definitions> found"], [], [], {}, {}
    cds = cell_defs_node.findall("cell_definition")

    legacy = (root.findtext("options/legacy_cell_defaults_copy") or "").strip().lower() in ("true", "1")
    report, problems = [], []
    flat = {}  # name -> flattened element
    parent_of = {}
    base_flat = None
    base_seen = False

    for cd in cds:
        name = cd.get("name")
        parent_type = cd.get("parent_type")
        if is_base(cd):
            parent, how = None, "none (base)"
            base_seen = True
            if parent_type is not None:
                problems.append(f'"{name}" is the default cell definition; its parent_type="{parent_type}" is ignored')
        elif parent_type is not None and parent_type in flat:
            parent, how = flat[parent_type], f'"{parent_type}" (parent_type)'
            parent_of[name] = parent_type
        else:
            if parent_type is not None:
                problems.append(f'"{name}": parent_type="{parent_type}" is not an earlier cell definition; '
                                f'PhysiCell falls back to the default cell definition')
            if not base_seen:
                problems.append(f'"{name}" comes before the default cell definition, so PhysiCell copies '
                                f'built-in defaults that this script can\'t reproduce; only its own XML is kept')
                parent, how = None, "none (default not yet defined)"
            else:
                parent = copy.deepcopy(base_flat)
                if not legacy:
                    zero_for_implicit_default(parent)
                parent_of[name] = base_flat.get("name")
                how = f'"{base_flat.get("name")}" (implicit' + (", legacy copy)" if legacy else ", rates zeroed)")

        if parent is None:
            new = copy.deepcopy(cd)
        else:
            parent = copy.deepcopy(parent)
            strip_comments(parent)  # don't repeat the parent's comments in every child
            for path in NOT_INHERITED:
                remove_path(parent, path)
            parent.attrib.clear()
            new = merge(parent, cd)
            new.attrib = {k: v for k, v in cd.attrib.items()}
        new.attrib.pop("parent_type", None)

        flat[name] = new
        if is_base(cd) and base_flat is None:
            base_flat = new
        report.append(f'  {name} (ID {cd.get("ID")}): inherits from {how}')

    # replace the cell definitions in place, keeping any comments between them
    for i, child in enumerate(list(cell_defs_node)):
        if child.tag == "cell_definition":
            cell_defs_node.remove(child)
            cell_defs_node.insert(i, flat[child.get("name")])
    return report, problems, cds, flat, parent_of


def parse_args(argv):
    in_file, out_file, check_only = None, None, False
    args = iter(argv)
    for a in args:
        if a in ("-h", "--help"):
            print(__doc__)
            sys.exit(0)
        elif a == "--check":
            check_only = True
        elif a == "-o":
            out_file = next(args, None)
            if out_file is None:
                print("-o needs a file name")
                sys.exit(2)
        elif a.startswith("-"):
            print(f"Unknown option: {a}\n{__doc__}")
            sys.exit(2)
        elif in_file is None:
            in_file = a
        else:
            print(f"Too many arguments: {a}\n{__doc__}")
            sys.exit(2)
    if in_file is None:
        print(__doc__)
        sys.exit(2)
    if out_file is None:
        stem, ext = os.path.splitext(in_file)
        out_file = f"{stem}_flat{ext or '.xml'}"
    return in_file, out_file, check_only


def main():
    in_file, out_file, check_only = parse_args(sys.argv[1:])
    try:
        parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
        tree = ET.parse(in_file, parser)
    except (ET.ParseError, OSError) as e:
        print(f"{in_file}: ERROR reading file: {e}")
        sys.exit(2)

    root = tree.getroot()
    uses_parent_type = any(cd.get("parent_type") is not None
                           for cd in root.findall("cell_definitions/cell_definition"))
    report, problems, cds, flat, parent_of = flatten(root)

    print(f"{in_file}: {'uses' if uses_parent_type else 'does not use'} parent_type")
    print("\n".join(report))
    for p in problems:
        print(f"  WARNING: {p}")

    custom_data_report = check_custom_data(cds, flat, parent_of)
    if custom_data_report:
        print("\ncustom_data: MISMATCH - every <cell_definition> must end up with the same "
              "<custom_data> variables")
        print("  (PhysiCell will refuse to run this model; the flattened file has the same problem).")
        print("\n".join(custom_data_report))
    elif flat:
        ref = next((cd for cd in flat.values() if is_base(cd)), next(iter(flat.values())))
        ref_names = sorted(custom_data_names(ref))
        print(f"\ncustom_data: OK - every cell definition has the same {len(ref_names)} "
              f"variables: {', '.join(ref_names) or 'none'}")

    if check_only:
        sys.exit(1 if problems or custom_data_report else 0)

    cell_defs_node = root.find("cell_definitions")
    if cell_defs_node is not None:
        ET.indent(cell_defs_node, space="    ", level=1)
    tree.write(out_file, encoding="utf-8", xml_declaration=True)
    print(f"\n---> wrote {out_file}")
    print("     Check that it defines your model as intended before using it.")
    sys.exit(1 if problems or custom_data_report else 0)


if __name__ == "__main__":
    main()
