#ifndef __PhysiCell_main_core_implementation_h__
#define __PhysiCell_main_core_implementation_h__

#include <vector>

#include "../core_interface/PhysiCell_core_implementation.h"
#include "../BioFVM/BioFVM_basic_agent.h"
#include "../BioFVM/BioFVM_microenvironment.h"

namespace PhysiCell {

/** @brief The original (legacy) BioFVM implementation. */
class MainCoreImplementation : public CoreImplementation
{
	std::vector<Cell*> cells_;

public:
	BioFVM::Microenvironment_Interface* get_microenvironment() override
	{ return &BioFVM::microenvironment; }

	CoreEntity* create_core_entity() override
	{ return new BioFVM::Basic_Agent(); }

	std::vector<Cell*>* get_all_cells() override
	{ return &cells_; }
};

} // namespace PhysiCell

#endif // __PhysiCell_main_core_implementation_h__
