"""
Checks the full save options set as attributes of <save><full_data><enable>:

    <enable microenvironment="false" cell_data="true" neighbor_data="false"
            attachments="true" string_attachments="true"
            intracellular_data="true">true</enable>

Each case is a config file in config/, run from this folder by one of the two
drivers built with `make`: full_save_options, or full_save_options_physiboss
for the cases using the MaBoSS model of the PhysiBoSS tutorial (simple_tnf).
The driver writes two full saves into the save folder of the config
(output/<case>), and we check that exactly the enabled parts are written, both
as files and as entries in the output XML.

If pcdl is installed, each output is also loaded with pcdl.TimeSeries, with
its load options matching what was saved:
    microenv  <- microenvironment
    graph     <- neighbor_data and attachments and string_attachments
    physiboss <- intracellular_data

Usage: python3 test.py
   or: python3 -m pytest test.py
"""

import collections
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

try:
    import pcdl
except ImportError:
    pcdl = None

try:
    import pytest
except ImportError:
    pytest = None

HERE = os.path.dirname(os.path.abspath(__file__))

CUSTOM = "cellular_information/cell_populations/cell_population/custom"

# option name -> (file suffix, path of the <filename> node in the output XML)
PARTS = {
    "microenvironment": ("_microenvironment0.mat", "microenvironment/domain/data/filename"),
    "cell_data": ("_cells.mat", CUSTOM + "/simplified_data/filename"),
    "neighbor_data": ("_cell_neighbor_graph.txt", CUSTOM + "/neighbor_graph/filename"),
    "attachments": ("_attached_cells_graph.txt", CUSTOM + "/attached_cells_graph/filename"),
    "string_attachments": ("_spring_attached_cells_graph.txt", CUSTOM + "/spring_attached_cells_graph/filename"),
    "intracellular_data": ("_boolean_intracellular.csv", CUSTOM + "/boolean_intracellular_data/filename"),
}
CORE = {"microenvironment", "cell_data", "neighbor_data", "attachments", "string_attachments"}
INTRACELLULAR = "intracellular_data"
GRAPH_PARTS = {"neighbor_data", "attachments", "string_attachments"}

N_SAVES = 2
N_CELLS = 4

STANDARD = "full_save_options"
PHYSIBOSS = "full_save_options_physiboss"

# config/<name>.xml is run with <driver>, and exactly the parts in <expected> must be saved.
# The standard driver never writes intracellular data, whatever the option says.
Case = collections.namedtuple("Case", ["name", "driver", "expected"])
CASES = (
    [Case("defaults", STANDARD, CORE),
     Case("all_true", STANDARD, CORE),
     Case("all_false", STANDARD, set())]
    + [Case("no_" + option, STANDARD, CORE - {option}) for option in PARTS if option in CORE]
    + [Case("only_" + option, STANDARD, {option}) for option in PARTS if option in CORE]
    + [Case("physiboss_defaults", PHYSIBOSS, CORE | {INTRACELLULAR}),
       Case("physiboss_no_intracellular_data", PHYSIBOSS, CORE),
       Case("physiboss_only_intracellular_data", PHYSIBOSS, {INTRACELLULAR}),
       Case("physiboss_all_false", PHYSIBOSS, set())]
)


def check_configs():
    """Every case has its config file, and every config file is a case."""
    files = {f[:-len(".xml")] for f in os.listdir(os.path.join(HERE, "config")) if f.endswith(".xml")}
    names = {case.name for case in CASES}
    return (["config/%s.xml is missing" % name for name in sorted(names - files)]
            + ["config/%s.xml is not used by any case" % name for name in sorted(files - names)])


def driver_path(driver):
    path = os.path.join(HERE, driver)
    if not os.path.exists(path) and os.path.exists(path + ".exe"):
        path += ".exe"
    return path


def read_ids(path, has_header=False):
    """IDs of the cells listed in a graph file (with at least one neighbor) or in the boolean states file."""
    ids = set()
    with open(path) as f:
        lines = f.read().splitlines()
    if has_header:
        lines = lines[1:]
    for line in lines:
        if has_header:
            ids.add(line.split(",", 1)[0].strip())
        elif ":" in line:
            cell, others = line.split(":", 1)
            if others.strip():
                ids.add(cell.strip())
    return ids


def run_case(case):
    """Runs the driver on config/<case.name>.xml, and returns the list of errors."""
    driver = driver_path(case.driver)
    if not os.path.exists(driver):
        return ["driver %s not found, run `make` first" % driver]

    config = "config/%s.xml" % case.name
    folder = ET.parse(os.path.join(HERE, config)).getroot().find("save/folder").text.strip()
    folder = os.path.join(HERE, folder)
    shutil.rmtree(folder, ignore_errors=True)

    result = subprocess.run([driver, config], cwd=HERE, capture_output=True, text=True)
    if result.returncode != 0:
        return ["driver exited with code %d:\n%s%s" % (result.returncode, result.stdout[-2000:], result.stderr[-2000:])]

    errors = []
    for n in range(N_SAVES):
        base = "output%08d" % n
        xml_path = os.path.join(folder, base + ".xml")
        if not os.path.exists(xml_path):
            errors.append("%s.xml was not written" % base)
            continue
        try:
            xml_root = ET.parse(xml_path).getroot()
        except ET.ParseError as e:
            errors.append("%s.xml does not parse: %s" % (base, e))
            continue

        for option, (suffix, xml_node) in PARTS.items():
            filename = base + suffix
            file_exists = os.path.exists(os.path.join(folder, filename))
            node = xml_root.find(xml_node)
            if option in case.expected:
                if not file_exists:
                    errors.append("%s: missing %s" % (option, filename))
                if node is None:
                    errors.append("%s: missing <%s> in %s.xml" % (option, xml_node, base))
                elif (node.text or "").strip() != filename:
                    errors.append("%s: <%s> is '%s' in %s.xml, expected '%s'"
                                  % (option, xml_node, node.text, base, filename))
            else:
                if file_exists:
                    errors.append("%s: %s was written but should not be" % (option, filename))
                if node is not None:
                    errors.append("%s: <%s> is in %s.xml but should not be" % (option, xml_node, base))

        # the cell legend is part of the XML regardless of cell_data
        if xml_root.find(CUSTOM + "/simplified_data/labels") is None:
            errors.append("cell labels missing from %s.xml" % base)

        # the mesh is always saved, pcdl needs it even without the microenvironment
        if xml_root.find("microenvironment/domain/mesh/voxels/filename") is None:
            errors.append("mesh missing from %s.xml" % base)

        # the contents are only checked when the file is there, a missing file is reported above
        # the driver attaches cells 0-1, and spring-attaches cells 2-3
        for option, pair in (("attachments", {"0", "1"}), ("string_attachments", {"2", "3"})):
            path = os.path.join(folder, base + PARTS[option][0])
            if option in case.expected and os.path.exists(path):
                ids = read_ids(path)
                if ids != pair:
                    errors.append("%s: expected cells %s to have attachments in %s, got %s"
                                  % (option, sorted(pair), base, sorted(ids)))

        # every cell has the MaBoSS model of the tutorial, so every cell has a boolean state
        path = os.path.join(folder, base + PARTS[INTRACELLULAR][0])
        if INTRACELLULAR in case.expected and os.path.exists(path):
            with open(path) as f:
                header = f.readline().strip()
            ids = read_ids(path, has_header=True)
            if header != "ID,state":
                errors.append("%s: header is '%s' in %s, expected 'ID,state'" % (INTRACELLULAR, header, path))
            if ids != {str(i) for i in range(N_CELLS)}:
                errors.append("%s: boolean states for cells %s in %s, expected 0-%d"
                              % (INTRACELLULAR, sorted(ids), base, N_CELLS - 1))

    if pcdl is not None and "cell_data" in case.expected:
        errors += check_pcdl(folder, case)
    return errors


def check_pcdl(folder, case):
    """Load the output with pcdl, skipping the parts that were not saved."""
    microenv = "microenvironment" in case.expected
    graph = GRAPH_PARTS <= case.expected
    physiboss = INTRACELLULAR in case.expected
    try:
        mcdsts = pcdl.TimeSeries(folder, microenv=microenv, graph=graph, physiboss=physiboss,
                                 settingxml=case.name + ".xml", verbose=False)
        mcds_list = mcdsts.get_mcds_list()
    except Exception as e:
        return ["pcdl (microenv=%s, graph=%s, physiboss=%s) failed to load: %s: %s"
                % (microenv, graph, physiboss, type(e).__name__, e)]

    errors = []
    if len(mcds_list) != N_SAVES:
        errors.append("pcdl: loaded %d time steps, expected %d" % (len(mcds_list), N_SAVES))
    for mcds in mcds_list:
        cell_df = mcds.get_cell_df()
        if cell_df.shape[0] != N_CELLS:
            errors.append("pcdl: %d cells at t=%s, expected %d" % (cell_df.shape[0], mcds.get_time(), N_CELLS))
        if microenv and mcds.get_conc_df().shape[0] == 0:
            errors.append("pcdl: substrate concentrations missing at t=%s" % mcds.get_time())
        if physiboss and not any(column.startswith("node_") for column in cell_df.columns):
            errors.append("pcdl: boolean states missing from the cell data at t=%s" % mcds.get_time())
        if graph:
            attached = {k: set(v) for k, v in mcds.get_attached_graph_dict().items() if len(v)}
            spring = {k: set(v) for k, v in mcds.get_spring_graph_dict().items() if len(v)}
            if attached != {0: {1}, 1: {0}}:
                errors.append("pcdl: attached graph is %s at t=%s" % (attached, mcds.get_time()))
            if spring != {2: {3}, 3: {2}}:
                errors.append("pcdl: spring graph is %s at t=%s" % (spring, mcds.get_time()))
    return errors


if pytest is not None:
    def test_configs():
        errors = check_configs()
        assert not errors, "\n".join(errors)

    @pytest.mark.parametrize("case", CASES, ids=[case.name for case in CASES])
    def test_full_save_options(case):
        errors = run_case(case)
        assert not errors, "\n".join(errors)


def main():
    errors = check_configs()
    if errors:
        print("\n".join(errors))
        return 1

    if pcdl is None:
        print("pcdl is not installed, skipping the pcdl loading checks.\n")
    else:
        print("Also loading the outputs with pcdl %s.\n" % pcdl.__version__)

    failed = 0
    for case in CASES:
        errors = run_case(case)
        print("[%s] %s" % ("FAIL" if errors else " OK ", case.name))
        for e in errors:
            print("       " + e)
        failed += bool(errors)

    print("\n%d/%d cases passed" % (len(CASES) - failed, len(CASES)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
