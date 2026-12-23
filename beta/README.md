# beta/

Experimental and developer scripts for PhysiCell. Unless noted, run them 
from the PhysiCell root directory. See a script's header for usage.

## Visualization of output (but consider PhysiCell Studio)

| Script | Summary |
|---|---|
| `anim_svg.py` | Displays a folder's snapshot .svg files one at a time, stepping with the arrow keys. |
| `anim_svg_cycle.py` | Animates a folder's snapshot .svg files in a continuous loop. |
| `anim_substrate2D.py` | Animates contour plots of a 2D substrate from an output folder (run from inside the output folder). |
| `cell_tracks.py` | Plots 2D cell tracks from a sequence of snapshot .svg files. |
| `plot_cells.py` | PyQt5 app that plots cells from output files (uses `vis_tab_cells_only.py`). |
| `plot_data.py` | PyQt5 app that plots cells and substrates from output files (uses `vis_tab.py`). |
| `vis_tab.py` | Plotting tab, for cells and substrates, used by `plot_data.py`. |
| `vis_tab_cells_only.py` | Cells-only plotting tab used by `plot_cells.py`. |
| `pyMCDS.py` | Python class that loads one time step of PhysiCell output (.xml and .mat) into Python dictionaries and arrays. |

## Running and parameter exploration (but consider UQ-PhysiCell)

| Script | Summary |
|---|---|
| `params_run.py` | Runs a parameter sweep: creates a folder for each parameter set in a .txt file (e.g. `params_run.txt`, `params_biorobots.txt`), edits the config .xml, and runs the simulation there. |

## Downloading and installing dependencies

| Script | Summary |
|---|---|
| `get_physicell.py` | Downloads the latest PhysiCell release as `PhysiCell.zip`. |
| `get_studio.py` | Downloads the latest PhysiCell Studio release into a `studio/` folder. |
| `setup_windows_dep.py` | Downloads the MinGW64 runtime libraries needed on Windows into the PhysiCell root. |

### the following are primarily for intracellular models and are called from their Makefiles

| Script | Summary |
|---|---|
| `download_binary.py` | Downloads the MaBoSS libraries and headers for your OS (PhysiBoSS addon). |
| `setup_libroadrunner.py` | Downloads the libRoadRunner libraries and headers for your OS (SBML/ODE addon). |
| `setup_fba.py` | Downloads the coin-or or libsbml packages for the dFBA addon (uses `fba_packages.json`). |
| `setup_coin_clp.py` | Downloads the coin-or or libsbml packages for a chosen architecture (uses `fba_packages.json`). |

## Model (.xml) checking and conversion

| Script | Summary |
|---|---|
| `check_custom_data.py` | Checks that every `<cell_definition>` in a model .xml ends up with the same set of `<custom_data>` variable names; uses the same rule as PhysiCell's startup check. |
| `check_custom_data_samples.py` | Runs the `check_custom_data.py` check on every `sample_projects/*/config/PhysiCell_settings.xml` and summarizes the results. |
| `check_schema_samples.py` | Validates the sample projects' config .xml files against `schema.xsd` using `xmllint` and summarizes the errors. |
| `add_missing_custom_data.py` | Adds to the first cell definition's `<custom_data>` every variable that only other cell definitions define (dry run unless `--apply`; edits in place). |
| `compare_user_parameters.py` | Compares the `<user_parameters>` of two .xml files: parameters in only one file, and differing values, types or units. |
| `xml_hier2flat.py` | Converts a model whose cell definitions inherit (`parent_type`) into one where every cell definition is complete and explicit; also checks the `<custom_data>` variables after inheritance. |
| `schema.xsd` | XML Schema for `PhysiCell_settings.xml` files; use with `xmllint --noout --schema beta/schema.xsd <file>.xml`. |


## Release testing (primarily for core developers)

| Script | Summary |
|---|---|
| `test_build_samples.py` | Step 1, compile all (non-intracellular) sample projects |
| `test_run_samples.py` | Step 2: loads, compiles and runs each project in `user_projects/`, writing to `output_<proj>/`, with the `max_time` values set in the script. Skips cancer_immune unless `--cancer-immune`; `--help` for usage. |
| `test_run_sample.py` | Runs one sample executable after making its .xml deterministic (fixed cycle and death durations, one thread). |
| `test_plot_svgs_montage.py` | Step 3: converts each sample project's final .svg into a `p<NN>.jpg` labeled with the project name, and prints the ImageMagick `montage` command to combine them. Skips cancer_immune unless `--cancer-immune`; `--help` for usage. |
| `test_diff_svg.py` | Diffs the matching snapshot .svg files in two output directories. |
| `test_diffs_svg.py` | Diffs the snapshot .svg files of each sample project's `output_*` folder between two test runs. |
| `update_Makefiles.py` | Adds a command to the `reset` target of every sample project's Makefile (needs `gsed`). |
