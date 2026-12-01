"""
  check_schema_samples.py - validate every sample project's config .xml against beta/schema.xsd
  (using xmllint) and report the results.

  By default checks sample_projects/*/config/PhysiCell_settings.xml. With --all, checks every
  .xml file in each project's config/ folder whose root element is <PhysiCell_settings>.

  Usage (from the PhysiCell root directory):
    python beta/check_schema_samples.py [--all] [-v] [--schema path.xsd] [sample_projects_dir]

    --all      check all PhysiCell_settings-style .xml files in each config/ folder
    -v         print every schema error (default: a summary of distinct errors per file)
    --schema   schema to validate against (default: schema.xsd next to this script)

  Exit status: 0 if every file validates, 1 if any fails, 2 on a usage error.
"""
import sys
import os
import re
import glob
import shutil
import subprocess
import xml.etree.ElementTree as ET
from collections import Counter


def parse_args(argv):
    opts = {"all": False, "verbose": False,
            "schema": os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.xsd"),
            "samples_dir": "sample_projects"}
    args = iter(argv)
    for a in args:
        if a in ("-h", "--help"):
            print(__doc__)
            sys.exit(0)
        elif a == "--all":
            opts["all"] = True
        elif a == "-v":
            opts["verbose"] = True
        elif a == "--schema":
            opts["schema"] = next(args, None)
            if opts["schema"] is None:
                print("--schema needs a path")
                sys.exit(2)
        elif a.startswith("-"):
            print(f"Unknown option: {a}\n{__doc__}")
            sys.exit(2)
        else:
            opts["samples_dir"] = a
    return opts


def find_xml_files(samples_dir, check_all):
    if not check_all:
        return sorted(glob.glob(os.path.join(samples_dir, "*", "config", "PhysiCell_settings.xml")))
    files = []
    for f in sorted(glob.glob(os.path.join(samples_dir, "*", "config", "*.xml"))):
        try:
            if ET.parse(f).getroot().tag == "PhysiCell_settings":
                files.append(f)
        except ET.ParseError:
            files.append(f)  # let xmllint report the parse error
    return files


def validate(xml_file, schema):
    """Return (ok, error_lines) from running xmllint on one file."""
    result = subprocess.run(["xmllint", "--noout", "--schema", schema, xml_file],
                            capture_output=True, text=True)
    lines = [l for l in result.stderr.splitlines()
             if l.strip() and not l.endswith("validates") and not l.endswith("fails to validate")]
    return result.returncode == 0, lines


def summarize(error_lines):
    """Group errors by message, dropping the file:line prefix, most frequent first."""
    messages = [re.sub(r"^.*?:\d+: ", "", l) for l in error_lines]
    return Counter(messages).most_common()


def main():
    opts = parse_args(sys.argv[1:])
    if shutil.which("xmllint") is None:
        print("xmllint not found; install libxml2 (e.g. 'brew install libxml2').")
        sys.exit(2)
    if not os.path.isfile(opts["schema"]):
        print(f"Schema not found: {opts['schema']}")
        sys.exit(2)

    xml_files = find_xml_files(opts["samples_dir"], opts["all"])
    if not xml_files:
        print(f"No config .xml files found under '{opts['samples_dir']}'")
        sys.exit(2)

    print(f"Schema: {opts['schema']}\n")
    passed, failed = [], []
    for xml_file in xml_files:
        ok, errors = validate(xml_file, opts["schema"])
        label = os.path.relpath(xml_file, opts["samples_dir"])
        if ok:
            print(f"OK    {label}")
            passed.append(label)
            continue
        print(f"FAIL  {label} ({len(errors)} errors)")
        if opts["verbose"]:
            for line in errors:
                print(f"        {line}")
        else:
            for message, count in summarize(errors):
                print(f"        {count:3d} x {message}")
        failed.append(label)

    print(f"\nValidated {len(xml_files)} files: {len(passed)} OK, {len(failed)} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
