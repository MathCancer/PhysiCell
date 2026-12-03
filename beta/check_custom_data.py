"""
  check_custom_data.py - verify that every <cell_definition> in a PhysiCell .xml model
  has the same set of <custom_data> variable names (values, units, and order are ignored).

  As in PhysiCell: if no <cell_definition> has a "parent_type" attribute, every <custom_data>
  block must list the same names. If "parent_type" is used, a block may leave out variables
  it inherits, so each cell definition's variables are compared after inheritance instead
  (its parent's variables plus its own) - an extra variable in one cell type is still an error.

  This is the same check PhysiCell performs at startup; mismatched custom_data
  variables across cell definitions lead to corrupted output and rules indexing.

  Usage:
    python check_custom_data.py config/PhysiCell_settings.xml [more.xml ...]

  Exit status: 0 if all files are valid, 1 if any mismatch, 2 if any file can't be parsed.
"""
import sys
import xml.etree.ElementTree as ET


def custom_data_names(cell_def):
    """Return the set of variable names in a <cell_definition>'s <custom_data> block.
    A missing block counts as having no variables."""
    custom_data = cell_def.find("custom_data")
    if custom_data is None:
        return set()
    return {child.tag for child in custom_data}


def inherited_custom_data_names(cell_defs):
    """Return [(name, set_of_names)] after inheritance, mimicking PhysiCell's parser: the cell
    definition named "default" (or with ID 0) is the base; every other one starts from its
    parent_type (if it names an earlier cell definition) or else the base, then adds its own."""
    def is_base(cd):
        return cd.get("name") == "default" or cd.get("ID") == "0"

    base_names = set()
    resolved = {}  # cell definitions seen so far (parent_type can only name an earlier one)
    result = []
    for cd in cell_defs:
        own = custom_data_names(cd)
        if is_base(cd):
            names = own
            base_names = names
        else:
            names = resolved.get(cd.get("parent_type"), base_names) | own
        resolved[cd.get("name")] = names
        result.append((is_base(cd), cd.get("name"), names))
    # PhysiCell compares against the base cell definition, so list it first (stable sort)
    result.sort(key=lambda item: not item[0])
    return [(name, names) for _, name, names in result]


def find_mismatches(xml_file):
    """Compare every <cell_definition>'s custom_data names against the first one.

    Returns (cell_defs, ref_name, ref_names, mismatches, parent_type_defs), where mismatches
    is a list of (cell_def_name, missing_names, extra_names) and parent_type_defs lists the
    names of cell definitions with a "parent_type" attribute. If parent_type_defs is empty,
    the names listed in each <custom_data> block are compared; otherwise the names each
    cell definition ends up with after inheritance are compared (as PhysiCell does).
    Raises ET.ParseError or OSError if the file can't be read.
    """
    root = ET.parse(xml_file).getroot()
    cell_defs = root.findall("cell_definitions/cell_definition")
    parent_type_defs = [cd.get("name") for cd in cell_defs if cd.get("parent_type") is not None]
    if not cell_defs:
        return cell_defs, None, set(), [], parent_type_defs

    if parent_type_defs:
        defs = inherited_custom_data_names(cell_defs)
    else:
        defs = [(cd.get("name"), custom_data_names(cd)) for cd in cell_defs]

    ref_name, ref_names = defs[0]
    mismatches = []
    for name, names in defs[1:]:
        if names != ref_names:
            mismatches.append((name, sorted(ref_names - names), sorted(names - ref_names)))
    return cell_defs, ref_name, ref_names, mismatches, parent_type_defs


def print_mismatches(ref_name, mismatches, indent="  ", inherited=False):
    what = "the variables after parent_type inheritance" if inherited else "the variables listed in the XML"
    print(f'{indent}Comparing {what} against the first cell definition ("{ref_name}"):')
    for name, missing, extra in mismatches:
        print(f'{indent}cell definition "{name}":')
        for var in missing:
            print(f"{indent}  missing: {var}")
        for var in extra:
            print(f"{indent}  extra:   {var}")


def check_file(xml_file):
    """Print a report for one file. Return 0 (valid), 1 (mismatch), or 2 (parse error)."""
    try:
        cell_defs, ref_name, ref_names, mismatches, parent_type_defs = find_mismatches(xml_file)
    except (ET.ParseError, OSError) as e:
        print(f"{xml_file}: ERROR reading file: {e}")
        return 2

    if not cell_defs:
        print(f"{xml_file}: no <cell_definition> elements found")
        return 0

    note = (f"parent_type used by: {', '.join(parent_type_defs)}" if parent_type_defs
            else "does not use parent_type")
    if not mismatches:
        print(f"{xml_file}: OK ({len(cell_defs)} cell definitions, "
              f"{len(ref_names)} custom_data variables: {', '.join(sorted(ref_names)) or 'none'}; {note})")
        return 0

    print(f"{xml_file}: MISMATCH ({note}) - every <cell_definition> must define the same <custom_data> variables.")
    print_mismatches(ref_name, mismatches, inherited=bool(parent_type_defs))
    return 1


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    status = max(check_file(f) for f in sys.argv[1:])
    sys.exit(status)


if __name__ == "__main__":
    main()
