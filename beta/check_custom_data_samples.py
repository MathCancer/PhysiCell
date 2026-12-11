"""
  check_custom_data_samples.py - run the custom_data check (see check_custom_data.py) on
  every sample project's config/PhysiCell_settings.xml and report the results.

  Each project passes if all of its <cell_definition>s end up, after inheritance, with the same
  <custom_data> variables: same names, each a scalar or a vector of the same length, in the same
  order, with no repeated or empty variables (values and units are ignored), as in PhysiCell.
  Projects that use "parent_type" are marked "parent_type".

  Usage (from the PhysiCell root directory, or pass the sample_projects path):
    python beta/check_custom_data_samples.py [sample_projects_dir]

  Exit status: 0 if every project passes, 1 if any mismatch, 2 if any file can't be parsed.
"""
import sys
import os
import glob
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_custom_data import find_mismatches, print_mismatches


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    samples_dir = sys.argv[1] if len(sys.argv) > 1 else "sample_projects"
    xml_files = sorted(glob.glob(os.path.join(samples_dir, "*", "config", "PhysiCell_settings.xml")))
    if not xml_files:
        print(f"No */config/PhysiCell_settings.xml files found under '{samples_dir}'")
        sys.exit(2)

    passed, failed, errors = [], [], []
    for xml_file in xml_files:
        project = os.path.basename(os.path.dirname(os.path.dirname(xml_file)))
        try:
            cell_defs, ref_name, ref, mismatches, parent_type_defs = find_mismatches(xml_file)
        except (ET.ParseError, OSError) as e:
            print(f"ERROR     {project}: {e}")
            errors.append(project)
            continue

        uses_pt = ", parent_type" if parent_type_defs else ""
        if mismatches:
            print(f"MISMATCH  {project}{' (parent_type)' if parent_type_defs else ''}")
            print_mismatches(ref_name, mismatches, indent="          ")
            failed.append(project)
        else:
            print(f"OK        {project} ({len(cell_defs)} cell definitions, "
                  f"{len(ref.names())} custom_data variables{uses_pt})")
            passed.append(project)

    print()
    print(f"Checked {len(xml_files)} sample projects: {len(passed)} OK, "
          f"{len(failed)} mismatched, {len(errors)} unreadable")
    if failed:
        print(f"  Mismatched: {', '.join(failed)}")
    if errors:
        print(f"  Unreadable: {', '.join(errors)}")

    sys.exit(2 if errors else 1 if failed else 0)


if __name__ == "__main__":
    main()
