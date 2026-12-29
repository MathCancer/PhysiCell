# Usage: make && ./test_forced_motility
CC := g++
ifdef PHYSICELL_CPP
	CC := $(PHYSICELL_CPP)
endif

CFLAGS := -O1 -fopenmp -m64 -std=c++11
DEPFLAGS := -MMD -MP

DIR := ../../..
# PhysiCell_digital_cell_line.cpp is not a part of the normal build
SOURCES := $(wildcard $(DIR)/BioFVM/*.cpp) $(wildcard $(DIR)/modules/*.cpp) $(wildcard $(DIR)/addons/PhysiMeSS/*.cpp) \
$(filter-out %/PhysiCell_digital_cell_line.cpp, $(wildcard $(DIR)/core/*.cpp))
OBJECTS := $(notdir $(SOURCES:.cpp=.o))

VPATH := $(DIR)/BioFVM:$(DIR)/core:$(DIR)/modules:$(DIR)/addons/PhysiMeSS

test_forced_motility: test_forced_motility.cpp $(OBJECTS)
	$(CC) $(CFLAGS) -o $@ $^

%.o: %.cpp
	$(CC) $(CFLAGS) $(DEPFLAGS) -c $< -o $@

clean:
	rm -f *.o *.d test_forced_motility

-include $(OBJECTS:.o=.d)
