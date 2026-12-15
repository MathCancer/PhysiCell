# Builds two small drivers that write full saves with the options set in a
# config file: a plain PhysiCell one, and a PhysiBoSS one (downloads libMaBoSS
# if needed) for the intracellular data. Run the checks with: python3 test.py

PROGRAM_NAME := full_save_options
PHYSIBOSS_PROGRAM_NAME := full_save_options_physiboss

CC := g++
ifdef PHYSICELL_CPP
	CC := $(PHYSICELL_CPP)
endif

CFLAGS := -O2 -fopenmp -m64 -std=c++11
DEPFLAGS := -MMD -MP

DIR := ../..
# same object list as the main Makefile
BioFVM_OBJECTS := BioFVM_vector.o BioFVM_mesh.o BioFVM_microenvironment.o BioFVM_solvers.o BioFVM_matlab.o \
BioFVM_utilities.o BioFVM_basic_agent.o BioFVM_MultiCellDS.o BioFVM_agent_container.o pugixml.o
PhysiCell_core_OBJECTS := PhysiCell_phenotype.o PhysiCell_cell_container.o PhysiCell_standard_models.o \
PhysiCell_cell.o PhysiCell_custom.o PhysiCell_utilities.o PhysiCell_constants.o PhysiCell_basic_signaling.o \
PhysiCell_signal_behavior.o PhysiCell_rules.o
PhysiCell_module_OBJECTS := PhysiCell_SVG.o PhysiCell_pathology.o PhysiCell_MultiCellDS.o PhysiCell_various_outputs.o \
PhysiCell_pugixml.o PhysiCell_settings.o PhysiCell_geometry.o
OBJECTS := $(addprefix obj/,$(BioFVM_OBJECTS) $(PhysiCell_core_OBJECTS) $(PhysiCell_module_OBJECTS))

# PhysiBoSS: as in the PhysiBoSS sample projects, only these sources are built with ADDON_PHYSIBOSS
MABOSS_DIR := $(DIR)/addons/PhysiBoSS/MaBoSS/engine
MABOSS_LIBRARY := $(MABOSS_DIR)/lib/libMaBoSS-static.a
ifneq ($(OS), Windows_NT)
	LDL_FLAG := -ldl
endif
PHYSIBOSS_FLAGS := -DADDON_PHYSIBOSS -I$(MABOSS_DIR)/include -DMAXNODES=64
PHYSIBOSS_LIB := -L$(MABOSS_DIR)/lib -lMaBoSS-static $(LDL_FLAG)
PHYSIBOSS_SPECIFIC_OBJECTS := PhysiCell_cell.o PhysiCell_MultiCellDS.o maboss_network.o maboss_intracellular.o
PHYSIBOSS_OBJECTS := $(filter-out $(addprefix obj/,$(PHYSIBOSS_SPECIFIC_OBJECTS)),$(OBJECTS)) \
$(addprefix obj_physiboss/,$(PHYSIBOSS_SPECIFIC_OBJECTS))

vpath %.cpp $(DIR)/BioFVM $(DIR)/core $(DIR)/modules $(DIR)/addons/PhysiBoSS/src

all: $(PROGRAM_NAME) $(PHYSIBOSS_PROGRAM_NAME)

$(PROGRAM_NAME): main.cpp $(OBJECTS)
	$(CC) $(CFLAGS) $(DEPFLAGS) -o $@ $(OBJECTS) main.cpp

$(PHYSIBOSS_PROGRAM_NAME): main.cpp $(PHYSIBOSS_OBJECTS) $(MABOSS_LIBRARY)
	$(CC) $(CFLAGS) $(PHYSIBOSS_FLAGS) $(DEPFLAGS) -o $@ $(PHYSIBOSS_OBJECTS) main.cpp $(PHYSIBOSS_LIB)

obj/%.o: %.cpp | obj
	$(CC) $(CFLAGS) $(DEPFLAGS) -c $< -o $@

obj_physiboss/%.o: %.cpp $(MABOSS_LIBRARY) | obj_physiboss
	$(CC) $(CFLAGS) $(PHYSIBOSS_FLAGS) $(DEPFLAGS) -c $< -o $@

$(MABOSS_LIBRARY):
ifeq ($(OS), Windows_NT)
	python $(DIR)/addons/PhysiBoSS/setup_libmaboss.py
else
	python3 $(DIR)/addons/PhysiBoSS/setup_libmaboss.py
endif

obj obj_physiboss:
	mkdir -p $@

clean:
	rm -rf obj obj_physiboss output $(PROGRAM_NAME) $(PROGRAM_NAME).exe $(PHYSIBOSS_PROGRAM_NAME) $(PHYSIBOSS_PROGRAM_NAME).exe *.d

-include $(OBJECTS:.o=.d) $(addprefix obj_physiboss/,$(PHYSIBOSS_SPECIFIC_OBJECTS:.o=.d))
