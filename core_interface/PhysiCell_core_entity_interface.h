#ifndef __PhysiCell_core_entity_interface_h__
#define __PhysiCell_core_entity_interface_h__

#include "../BioFVM/BioFVM_basic_agent_interface.h"

namespace PhysiCell
{

/** @brief Everything a simulation core provides for a single cell. */
typedef BioFVM::Basic_Agent_Interface CoreEntity;

}

#endif
