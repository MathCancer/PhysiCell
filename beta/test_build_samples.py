#
#  Build all of the (non-intracellular) sample projects and save them to user_projects.
#
#  $ python beta/test_build_samples.py
#    or, save the terminal output to a file:
#  $ python beta/test_build_samples.py > test_build.out 2>&1
#    for usage:
#  $ python beta/test_build_samples.py --help
#
#  WARNING: this is primarily intended to be used by core developers when testing a new release.
#            It will create new directories in /user_projects
#
#  For each sample project it does: make reset; make <sample>; make; make save PROJ=<proj>
#  Samples whose executable is named "project" have it renamed to <proj>_sample.
#
#  After running it, you can run beta/test_run_samples.py (see its header for instructions).
#
#  To clean up from a previous run before running this again (from the root dir):
#    1) delete the executables it created:
#  $ rm -f template_sample biorobots cancer_biorobots cancer_immune_3D celltypes3 heterogeneity pred_prey virus-sample worm interaction_demo mechano_sample rules_sample physimess_sample custom_division_sample
#    2) delete the saved projects it created in user_projects:
#  $ cd user_projects
#  $ rm -rf template biorobots cancer_biorobots cancer_immune celltypes3 hetero pred_prey virus_mac worm interaction mechano rules physimess custom_division
#  $ cd ..
#    3) (optional) delete the build log, if you saved one:
#  $ rm -f test_build.out
#

import argparse
import subprocess
import os

parser = argparse.ArgumentParser(
    description="Build the PhysiCell sample projects and save each one to user_projects. "
                "For each sample: make reset; make <sample>; make; make save PROJ=<proj>. "
                "Run it from the PhysiCell root directory.")
args = parser.parse_args()

make_samples = ["template", "biorobots-sample", "cancer-biorobots-sample", "cancer-immune-sample",
                "celltypes3-sample", "heterogeneity-sample", "pred-prey-farmer", "virus-macrophage-sample",
                "worm-sample", "interaction-sample", "mechano-sample", "rules-sample",
                "physimess-sample", "custom-division-sample"]

proj_names = ["template", "biorobots", "cancer_biorobots", "cancer_immune",
              "celltypes3", "hetero", "pred_prey", "virus_mac",
              "worm", "interaction", "mechano", "rules",
              "physimess", "custom_division"]


def run(cmd):
    print(" ".join(cmd), flush=True)
    subprocess.run(cmd)


for (sample, proj) in zip(make_samples, proj_names):
    print("\n-----------------------------------------", flush=True)
    run(["make", "reset"])

    # Force the custom code to be recompiled. Apple's make 3.81 compares file times only
    # to the whole second, so a custom.o left from the previous sample can look up to date.
    run(["rm", "-f", "custom.o", "cancer_immune_3D.o"])

    # Remove any old generic executable, so we only rename one this sample just built.
    if os.path.exists("project"):
        os.remove("project")

    run(["make", sample])
    run(["make"])

    if os.path.exists("project"):
        new_name = proj + "_sample"
        print(f"mv project {new_name}", flush=True)
        os.replace("project", new_name)

    run(["make", "save", "PROJ=" + proj])
