"""
  check_custom_data.py - verify that every <cell_definition> in a PhysiCell .xml model ends up
  with the same <custom_data> variables, as PhysiCell checks at startup.

  As in PhysiCell, each cell definition's variables are compared after inheritance: every cell
  definition is first copied from its parent (its parent_type, or else the default cell
  definition), so a <custom_data> block may leave out variables it inherits. Compared with the
  first cell definition, every cell definition must have
    - the same variable names (no missing or extra variables),
    - each one the same kind: a scalar (one value) or a vector (comma-separated values) of the
      same length,
    - in the same order (the .mat output writes every cell's values in the first cell's order).
  Also errors, as in PhysiCell:
    - a name used for both a scalar and a vector variable in one cell definition,
    - a variable listed more than once in one <custom_data> block,
    - a variable with no value (e.g. <v></v>).
  Values and units are not compared.

  Usage:
    python check_custom_data.py config/PhysiCell_settings.xml [more.xml ...]

  Exit status: 0 if all files are valid, 1 if any problem, 2 if any file can't be parsed.
"""
import re
import sys
import xml.etree.ElementTree as ET

# a number, as found by PhysiCell's csv_to_vector (strtod)
NUMBER = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")


def is_base(cd):
    return cd.get("name") == "default" or cd.get("ID") == "0"


def custom_data_entries(cell_def):
    """Return [(name, length)] for the variables in a <cell_definition>'s own <custom_data>
    block, in order; length is None for a scalar (exactly one value), else the number of values.
    A missing block counts as having no variables."""
    custom_data = cell_def.find("custom_data")
    if custom_data is None:
        return []
    entries = []
    for child in custom_data:
        if not isinstance(child.tag, str):  # comment
            continue
        n = len(NUMBER.findall(child.text or "")) if re.search(r"\d", child.text or "") else 0
        entries.append((child.tag, None if n == 1 else n))
    return entries


def custom_data_names(cell_def):
    """Return the set of variable names in a <cell_definition>'s own <custom_data> block."""
    return {name for name, _ in custom_data_entries(cell_def)}


def block_problems(cell_def):
    """Problems PhysiCell stops on while reading one <custom_data> block."""
    problems, seen = [], set()
    for name, length in custom_data_entries(cell_def):
        if name in seen:
            problems.append(("duplicate", name, f"listed more than once: {name}"))
        seen.add(name)
        if length == 0:
            problems.append(("empty", name, f"no value: {name}"))
    return problems


class Layout:
    """A cell definition's custom_data after inheritance: scalar names, and vector names with
    their lengths, each in order (as in PhysiCell's Custom_Cell_Data)."""

    def __init__(self, scalars=None, vectors=None):
        self.scalars = list(scalars or [])
        self.vectors = list(vectors or [])  # [(name, length)]

    def copy(self):
        return Layout(self.scalars, self.vectors)

    def add(self, name, length):
        """Apply one <custom_data> entry the way PhysiCell's parser does: overwrite a variable
        of the same name and kind, otherwise append a new one."""
        if length is None:
            if name not in self.scalars:
                self.scalars.append(name)
        else:
            for k, (vname, _) in enumerate(self.vectors):
                if vname == name:
                    self.vectors[k] = (name, length)
                    return
            self.vectors.append((name, length))

    def names(self):
        return set(self.scalars) | {name for name, _ in self.vectors}

    def describe(self, name):
        for vname, length in self.vectors:
            if vname == name:
                return f"{name} (vector of length {length})"
        return name


def inherited_layouts(cell_defs):
    """Return [(cell_def_name, Layout)] in file order after inheritance, as PhysiCell's parser does:
    the cell definition named "default" (or with ID 0) is the base; every other one starts from
    its parent_type (if it names an earlier cell definition) or else the base, then adds its own."""
    base = Layout()  # PhysiCell's cell_defaults has no custom_data until the base is read
    resolved = {}    # cell definitions seen so far (parent_type can only name an earlier one)
    result = []
    for cd in cell_defs:
        if is_base(cd):
            layout = base.copy()
        else:
            layout = resolved.get(cd.get("parent_type"), base).copy()
        for name, length in custom_data_entries(cd):
            if length != 0:  # PhysiCell stops on an empty value (reported by block_problems)
                layout.add(name, length)
        if is_base(cd):
            base = layout
        resolved[cd.get("name")] = layout
        result.append((cd.get("name"), layout))
    return result


def compare_layouts(ref, layout):
    """Return [(kind, variable_name, text)] problems of layout compared with ref (same checks and
    wording as PhysiCell's compare_custom_data_layouts). Pass ref as both to check it alone."""
    problems = [("both", name, f"both a scalar and a vector: {name}")
                for name, _ in layout.vectors if name in layout.scalars]
    if layout is ref:
        return problems
    ref_names, names = ref.names(), layout.names()
    for name in sorted(ref_names):
        if name not in names:
            problems.append(("missing", name, f"missing: {ref.describe(name)}"))
        elif ref.describe(name) != layout.describe(name):
            problems.append(("differs", name, f"differs: {layout.describe(name)} here, but "
                             f"{ref.describe(name)} in the first cell definition"))
    for name in sorted(names - ref_names):
        problems.append(("extra", name, f"extra:   {layout.describe(name)}"))
    if not problems and layout.scalars != ref.scalars:
        problems.append(("order", None, f"different order: {', '.join(layout.scalars)} "
                         f"(first cell definition: {', '.join(ref.scalars)})"))
    vnames, ref_vnames = [n for n, _ in layout.vectors], [n for n, _ in ref.vectors]
    if not problems and vnames != ref_vnames:
        problems.append(("order", None, f"different vector order: {', '.join(vnames)} "
                         f"(first cell definition: {', '.join(ref_vnames)})"))
    return problems


def analyze(root):
    """Check the custom_data of root's cell definitions.

    Returns (cell_defs, ref_name, ref_layout, results, parent_type_defs), where results is a
    list of (cell_def_name, problems) for the cell definitions with problems; each problem is
    (kind, variable_name, text). ref is the first cell definition, as in PhysiCell."""
    cell_defs = root.findall("cell_definitions/cell_definition")
    parent_type_defs = [cd.get("name") for cd in cell_defs if cd.get("parent_type") is not None]
    if not cell_defs:
        return cell_defs, None, Layout(), [], parent_type_defs

    layouts = inherited_layouts(cell_defs)
    ref_name, ref = layouts[0]
    results = []
    for cd, (name, layout) in zip(cell_defs, layouts):
        problems = block_problems(cd) + compare_layouts(ref, layout)
        if problems:
            results.append((name, problems))
    return cell_defs, ref_name, ref, results, parent_type_defs


def find_mismatches(xml_file):
    """analyze() for a file. Raises ET.ParseError or OSError if the file can't be read."""
    return analyze(ET.parse(xml_file).getroot())


def print_mismatches(ref_name, results, indent="  "):
    print(f'{indent}Comparing each cell definition\'s variables after inheritance against the '
          f'first cell definition ("{ref_name}"):')
    for name, problems in results:
        print(f'{indent}cell definition "{name}":')
        for _, _, text in problems:
            print(f"{indent}  {text}")


def describe_layout(layout):
    return ", ".join(layout.describe(n) for n in layout.scalars + [v for v, _ in layout.vectors]) or "none"


def check_file(xml_file):
    """Print a report for one file. Return 0 (valid), 1 (problem), or 2 (parse error)."""
    try:
        cell_defs, ref_name, ref, results, parent_type_defs = find_mismatches(xml_file)
    except (ET.ParseError, OSError) as e:
        print(f"{xml_file}: ERROR reading file: {e}")
        return 2

    if not cell_defs:
        print(f"{xml_file}: no <cell_definition> elements found")
        return 0

    note = (f"parent_type used by: {', '.join(parent_type_defs)}" if parent_type_defs
            else "does not use parent_type")
    if not results:
        print(f"{xml_file}: OK ({len(cell_defs)} cell definitions, "
              f"{len(ref.names())} custom_data variables: {describe_layout(ref)}; {note})")
        return 0

    print(f"{xml_file}: MISMATCH ({note}) - every <cell_definition> must end up with the same "
          f"<custom_data> variables (same names, scalar or same-length vector, same order).")
    print_mismatches(ref_name, results)
    return 1


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    status = max(check_file(f) for f in sys.argv[1:])
    sys.exit(status)


if __name__ == "__main__":
    main()
