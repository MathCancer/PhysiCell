# PhysiCell: an Open Source Physics-Based Cell Simulator for 3-D Multicellular Systems

**Versions:** 1.15.0 - 

**Release dates:** 25 December 2026 - 
* 1.15.0 : 25 December 2026

## Overview: 
PhysiCell is a flexible open source framework for building agent-based multicellular models in 3-D tissue environments.

**References:** 
A Ghaffarizadeh, R Heiland, SH Friedman, SM Mumenthaler, and P Macklin. **PhysiCell: an Open Source Physics-Based Cell Simulator for Multicellular Systems**, *PLoS Comput. Biol.* 14(2): e1005991, 2018. DOI: [10.1371/journal.pcbi.1005991](https://dx.doi.org/10.1371/journal.pcbi.1005991)

JAI Johnson, DR Bergman, HL Rocha, DL Zhou, EM Cramer, IC Mclean, YW Dance, M Booth, Z Nicholas, TY Lopez-Vidal, A Deshpande, RW Heiland, E Bucher, F Shojaeian, MR Dunworth, A Forjaz, M Getz, I Godet, F Kurtoglu, MR Lyman, JP Metzcar, JT Mitchell, AD Raddatz, J Solorzano, A Sundus, Y Wang, DG DeNardo, AJ Ewald, DM Gilkes, LT Kagohara, AL Kiemen, ED Thompson, D Wirtz, LD Wood, P Wu, N Zaidi, L Zheng, JW Zimmerman, JM Phillip, EM Jaffee, JW Gray, LM Coussens, YH Chang, LM Heiser, GL Stein-O'Brien, EJ Fertig, and P Macklin. **Human interpretable grammar encodes multicellular systems biology models to democratize virtual cell laboratories**, *Cell* 188(17): 4711–4733.e37, 2025. DOI: [10.1016/j.cell.2025.06.048](https://dx.doi.org/10.1016/j.cell.2025.06.048)

Visit http://PhysiCell.org for the latest tutorials and help. 

**Notable recognition:**
+ [2019 PLoS Computational Biology Research Prize for Public Impact](https://blogs.plos.org/biologue/2019/05/31/announcing-the-winners-of-the-2019-plos-computational-biology-research-prize/)

### Key makefile rules:

**`make`**: compiles the current project. If no 
                     project has been defined, it first 
                     populates the cancer heterogeneity 2D 
                     sample project and compiles it 
   
**`make project-name`**: populates the indicated sample project. 
                     Use "make" to compile it. 

   * **`project-name`** choices:
      * template 
      * biorobots-sample 
      * cancer-biorobots-sample 
      * cancer-immune-sample
      * celltypes3-sample 
      * heterogeneity-sample 
      * pred-prey-farmer 
      * virus-macrophage-sample 
      * worm-sample
      * ode-energy-sample 
      * physiboss-cell-lines-sample 
      * cancer-metabolism-sample
      * interaction-sample
      * mechano-sample
      * rules-sample
      * physimess-sample
      * custom-division-sample
      * asymmetric-division-sample
      * immune-function-sample episode-sample

**`make list-projects`** : list all available sample projects 

**`make clean`**         : removes all .o files and the executable, so that the next "make" recompiles the entire project 

**`make data-cleanup`**  : clears out all simulation data 

**`make reset`**         : de-populates the sample project and returns to the original PhysiCell state. Use this when switching to a new PhysiCell sample project. 

**`make save PROJ=name`**: save the current project (including the `Makefile`, `main.cpp`, and everything in `./config` and `./custom_modules/`) in `./user_projects/name`, where `name` is your choice for the project. If the project already exists, overwrite it. 

**`make load PROJ=name`**: load the user project `name` from `./user_projects/name` (including the `Makefile`, `main.cpp`, and everything in `./config` and `./custom_modules/`).  

**`make list-user-projects`**: list all user projects in `./user_projects/`. (Use these names without the trailing `/` in `make load PROJ=name`.)

**`make jpeg`**          : uses ImageMagick to convert the SVG files in the output directory to JPG (with appropriate sizing to make movies). Supply `OUTPUT=foldername` to select a different folder. 

**`make movie`**         : uses ffmpeg to convert the JPG files in the output directory an mp4 movie. Supply `OUTPUT=foldername` to select a different folder, or `FRAMERATE=framerate` to override the frame rate.

**`make upgrade`**       : fetch the latest release of PhysiCell and overwrite the core library and sample projects. 

#### macOS: ImageMagick font errors

If `make jpeg` or `make gif` fails with `unable to read font` when using Homebrew ImageMagick, one reported workaround is to replace the standard formula with `imagemagick-full` ([issue #418](https://github.com/MathCancer/PhysiCell/issues/418)):

```sh
brew uninstall imagemagick
brew install imagemagick-full
```

This workaround was reported to work on one macOS setup and is not confirmed for every configuration. The `make movie` target also requires `ffmpeg` (for example, `brew install ffmpeg`).

### Key Links 
**Homepage:**     http://PhysiCell.org

**Setup Guide:**  https://github.com/physicell-training/ws2023/blob/main/agenda.md#set-up-physicell 

**Downloads:**    https://PhysiCell.sf.net AND https://github.com/MathCancer/PhysiCell/releases 

**Support:**      https://join.slack.com/t/physicellcomm-sf93727/shared_invite/zt-qj1av6yd-yVeer8VkQaNDjDz7fF00jA 

**User Guide:**   Look at UserGuide.pdf in the documentation folder. 
 
**Setup and Training:**	See this year's workshop and hackathon at https://github.com/PhysiCell-Training/ws2023  

**Latest info:**  follow [@PhysiCell](https://bsky.app/profile/physicell.bsky.social) on BlueSky 
(https://bsky.app/profile/physicell.bsky.social)

See [changes.md](https://github.com/MathCancer/PhysiCell/blob/master/changes.md) for the full change log. 

* * * 

## Release summary: 
Version 1.15 adds new capabilities to resume from saved simulation states, with additional refinements in libRoadrunner integration (for SBML model support), improvements of built-in division and immune models, and bugfixes spanning several dozen pull requests since 2025. 

**NOTE 1:** MacOS users need to define a PHYSICELL_CPP environment variable to specify their OpenMP-enabled g++. See the [Setup Guides](https://github.com/physicell-training/ws2023/blob/main/agenda.md#set-up-physicell) for details.

**NOTE 2:** Windows users need to follow an updated (from v1.8) MinGW64 installation procedure. This will install an updated version of g++, plus libraries that are needed for some of the intracellular models. See the [Setup Guides](https://github.com/physicell-training/ws2023/blob/main/agenda.md#set-up-physicell) for details.

Please report any bugs or issues in Issues or in the PhysiCell community Slack workspace. Also, feel free to suggest new features in either location as well.

We are grateful for contributions from 10 people who authored and/or reviewed dozens of PRs merged since release 1.14.2:

**Contributors:** [@drbergman](https://github.com/drbergman), [@rheiland](https://github.com/rheiland), [@vincent-noel](https://github.com/vincent-noel), [@heberlr](https://github.com/heberlr), [@asmelko](https://github.com/asmelko), [@elmbeech](https://github.com/elmbeech), [@stivenson](https://github.com/stivenson), [@whahnsr](https://github.com/whahnsr), [@marcorusc](https://github.com/marcorusc), [@mathcancer](https://github.com/mathcancer) (with thanks to [@rb-arroyo](https://github.com/rb-arroyo), [@emcramer](https://github.com/emcramer), and [@AdrianneJennerQUT](https://github.com/AdrianneJennerQUT) for beta testing)

**GitHub Copilot** and **Claude Code** provided assistance with some of the PRs, for both code development and review.

Note that new XML features may lag being incorporated into PhysiCell Studio.

### Version 1.15.0 (25 Dec 2026): 
Version 1.15.0 primarily introduces new capabilities to resume saved simulations, improved integration with libRoadrunner, refined control on placement of daughter cells at division, improvements to built-in immune functions, upgraded visualization, and substantial bug fixes. It is also an advance towards a faster release cadence planned for 2027. 

*** 

### Major new features and changes in the 1.15.z versions
#### 1.15.0
+ [PR399](https://github.com/MathCancer/PhysiCell/pull/399), [PR400](https://github.com/MathCancer/PhysiCell/pull/400): resume a simulation from a checkpoint
  + select a MultiCellDS output file (`output0000N.xml`) as the starting point to continue a simulation
  + see the sample `main.cpp` and README in `unit_tests/resume_sim`
  + intracellular model state and state kept only in `custom.cpp` are not restored; `output*_graph.txt` is rebuilt at the next mechanics step
  + resumed cells keep their own cycle model and phase, custom vector values, IDs (new cells get unique ones), and mechanics parameters ([PR437](https://github.com/MathCancer/PhysiCell/pull/437), [PR445](https://github.com/MathCancer/PhysiCell/pull/445), [PR446](https://github.com/MathCancer/PhysiCell/pull/446), [PR448](https://github.com/MathCancer/PhysiCell/pull/448), [PR449](https://github.com/MathCancer/PhysiCell/pull/449))
+ [PR362](https://github.com/MathCancer/PhysiCell/pull/362): libRoadrunner (SBML) values can be mapped to PhysiCell values in the config file, with no custom code
  + **breaking change:** `<map>` elements now use `physicell_name` (any signal or behavior name) and require a `type` attribute: `input`, `output`, or `io`
    + old: `<map PC_substrate="oxygen" sbml_species="Oxygen"></map>`
    + new: `<map type="io" physicell_name="intracellular oxygen" sbml_species="Oxygen"></map>`
  + old `PC_<key>` attribute names are still accepted
  + see `sample_projects_intracellular/ode/ode_energy` for an example
+ [PR406](https://github.com/MathCancer/PhysiCell/pull/406): `beta/setup_libroadrunner.py` downloads recent libRoadrunner libraries and headers from [PhysiCell-Tools/intracellular_libs](https://github.com/PhysiCell-Tools/intracellular_libs/tree/main/ode) instead of very old ones from SourceForge
+ [PR363](https://github.com/MathCancer/PhysiCell/pull/363): every cell finishes `pre_update_intracellular` before any cell starts `post_update_intracellular`
+ [PR364](https://github.com/MathCancer/PhysiCell/pull/364): intracellular models now also update at t = 0
+ [PR447](https://github.com/MathCancer/PhysiCell/pull/447): `custom_data` is validated across cell definitions
  + every cell definition must define the same `custom_data` variables; a mismatch or a duplicate name now stops the run with a clear error
  + cell definitions after the first one get copies of the first one's `custom_data`
  + new scripts in `/beta` (see `beta/README.md`): `check_custom_data*.py`, `xml_hier2flat.py` (turns a hierarchical config into a flat one), and an experimental `schema.xsd` with `check_schema_samples.py`
+ [PR383](https://github.com/MathCancer/PhysiCell/pull/383): new optional custom function `cell_division_direction_function`. If set, `divide()` uses the direction it returns (from parent to daughter) instead of a random one.
+ [PR424](https://github.com/MathCancer/PhysiCell/pull/424): each cell definition now has its own death-phase `duration` and `fixed_duration` (fixes [#199](https://github.com/MathCancer/PhysiCell/issues/199)). Before, the last cell definition parsed set these for all of them.
+ [PR422](https://github.com/MathCancer/PhysiCell/pull/422): attack links are now kept on both cells, like spring attachments
  + new `state.attacked_by` list on the target, and new `begin_attack()` / `end_attack()` functions
  + fixes a crash (use-after-free) when an attacked cell was deleted
+ [PR341](https://github.com/MathCancer/PhysiCell/pull/341): an attack in progress, and `total_damage_delivered`, now survive the attacker's transformation
+ [PR416](https://github.com/MathCancer/PhysiCell/pull/416): SVG cell colors
  + no more 13-cell-type limit: extra types get distinct automatic colors (they used to be white)
  + set a color per cell type with an optional `<cell_colors>` block in `<save><SVG>`, e.g. `<cell_color name="my_type">green</cell_color>`
  + an unknown cell type name or an invalid SVG color stops the run with an error
+ [PR413](https://github.com/MathCancer/PhysiCell/pull/413): set the mechanics voxel size in the config file with `<mechanics_voxel_size>` in `<options>` (default 30); it is no longer hard-coded in `main.cpp`
+ [PR392](https://github.com/MathCancer/PhysiCell/pull/392): CMake support for all sample projects and the PhysiBoSS sample projects (`cmake -B build -S .` then `cmake --build build`)
+ [PR440](https://github.com/MathCancer/PhysiCell/pull/440): cell-cell interactions and spring attachments look up cell types by index instead of by name (about 13% faster in one benchmark; results unchanged)

### Minor new features and changes:
#### 1.15.0
- [PR408](https://github.com/MathCancer/PhysiCell/pull/408): JPEG and GIF resolution can be set (`MAGICK_DENSITY`, `MAGICK_RESIZE_X`, `MAGICK_RESIZE_Y`), e.g. `make jpeg MAGICK_DENSITY=300`; `make gif` no longer uses the deprecated `magick convert`
- [PR426](https://github.com/MathCancer/PhysiCell/pull/426): Makefiles track header dependencies (`-MMD -MP`), so editing a header triggers a rebuild
- [PR453](https://github.com/MathCancer/PhysiCell/pull/453): the `template` project now turns on an empty `cells.csv` and empty cell rules
- [PR367](https://github.com/MathCancer/PhysiCell/pull/367): exit with an error message (instead of throwing an exception) when asymmetric division probabilities sum to more than 1
- [PR421](https://github.com/MathCancer/PhysiCell/pull/421): blank lines in `cells.csv` are skipped, and rows with too few columns give a clear error instead of a segfault
- [PR403](https://github.com/MathCancer/PhysiCell/pull/403): MaBoSS update; PhysiBoSS now supports the Microsoft Visual Studio compiler (MSVC), and its tests are re-enabled
- [PR454](https://github.com/MathCancer/PhysiCell/pull/454), [PR402](https://github.com/MathCancer/PhysiCell/pull/402), [PR398](https://github.com/MathCancer/PhysiCell/pull/398): GitHub Actions updates
  - macOS 15 runners
  - Windows MSYS2 builds use UCRT64 instead of MINGW64
  - release assets are uploaded with the `gh` tool
  - updated download links for the Windows static-build DLLs
- [PR442](https://github.com/MathCancer/PhysiCell/pull/442): `beta/get_studio.py` handles Studio release names without the "v" prefix
- [PR451](https://github.com/MathCancer/PhysiCell/pull/451): README note on the macOS ImageMagick font error
- [PR382](https://github.com/MathCancer/PhysiCell/pull/382), [PR384](https://github.com/MathCancer/PhysiCell/pull/384): removed unused calculations (`old_position` in `Cell::update_position()`, `max_interactive_distance` in `standard_domain_edge_avoidance_interactions()`)

### Bugfixes:
#### 1.15.0
+ [PR452](https://github.com/MathCancer/PhysiCell/pull/452): cells that leave the domain are cut off from all other cells (new `Cell::isolate_from_domain()`), fixing a use-after-free and heap corruption
+ [PR429](https://github.com/MathCancer/PhysiCell/pull/429): `max_cell_interactive_distance_in_voxel` is updated whenever a cell moves, so neighbor lists are no longer out of date
+ [PR430](https://github.com/MathCancer/PhysiCell/pull/430): non-movable cells now get neighbor lists and simple pressure (their velocity is set to zero)
+ [PR428](https://github.com/MathCancer/PhysiCell/pull/428): fixed a race condition in `dynamic_spring_attachments()` (the spring list is now read under the lock)
+ [PR374](https://github.com/MathCancer/PhysiCell/pull/374): random detachment is blocked during an attack (fixes the 1.14.1 change, which checked in the wrong place); also fixed detachment loops that skipped the last attached cell
+ [PR387](https://github.com/MathCancer/PhysiCell/pull/387): the division direction is normalized, and parent and daughter each move half a radius (removes a shift in the center of mass)
+ [PR388](https://github.com/MathCancer/PhysiCell/pull/388): boundary repulsion handles cells on the diagonal and in the corners like all other cells
+ [PR443](https://github.com/MathCancer/PhysiCell/pull/443): fixed unrealistically large velocities for cells between PhysiMeSS fibres; adds test configs `test_2fibres.xml` and `fibre_rotating.xml`
+ [PR444](https://github.com/MathCancer/PhysiCell/pull/444): the saved cell `velocity` is the most recent velocity (it was always zero)
+ [PR348](https://github.com/MathCancer/PhysiCell/pull/348): fixed a segfault when saving output with 0 cells
+ [PR423](https://github.com/MathCancer/PhysiCell/pull/423): rules that refer to the same signal or behavior by different synonyms are combined into one rule (one used to silently overwrite the other)
+ [PR433](https://github.com/MathCancer/PhysiCell/pull/433): initialized a loop counter in `intialize_hypothesis_rulesets()`
+ [PR411](https://github.com/MathCancer/PhysiCell/pull/411): fixed the `contact with apoptotic cell`, `contact with necrotic cell`, and `contact with other dead cell` signals
+ [PR356](https://github.com/MathCancer/PhysiCell/pull/356): the `phagocytosis of X` synonym uses the cell type name instead of its ID
+ [PR417](https://github.com/MathCancer/PhysiCell/pull/417): CSV files with Windows (CRLF) line endings are read correctly on macOS and Linux (new `trim_cr()` utility)
+ [PR371](https://github.com/MathCancer/PhysiCell/pull/371): input files given with Windows paths are copied to the output folder
+ [PR393](https://github.com/MathCancer/PhysiCell/pull/393): an empty substrate `<colormap>` falls back to `YlOrRd` with a warning
+ [PR379](https://github.com/MathCancer/PhysiCell/pull/379): fixed the parameters of `UniformInShell`
+ [PR407](https://github.com/MathCancer/PhysiCell/pull/407): worms sample project applies changed secretion rates (`set_internal_uptake_constants`)
+ [PR434](https://github.com/MathCancer/PhysiCell/pull/434): interactions sample project compares the neighbor's type against `diff_type` (may change its output)
+ [PR458](https://github.com/MathCancer/PhysiCell/pull/458): bugfixes for intracellular cell cycles (with SBML / libRoadrunner)


### Planned future improvements: 

+ Further XML-based simulation setup. 

+ Refined grammar for simpler handling of rules involving decreasing signals 

+ Refined grammar for phenotypic hysteresis 

+ Built-in efferocytosis 

+ Further controll of cell orientation / polarization 

+ importable MultiCellDS-formatted digital cell definitions that bundle base phenotype, reference signal values, and perturbing rules. 

+ Create an angiogenesis sample project 
 
+ Create a small library of angiogenesis and vascularization codes as an optional standard module in ./modules (but not as a core component)

+ Further update sample projects to make use of more efficient interaction testing available

+ Major refresh of documentation.
