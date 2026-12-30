#ifndef __PhysiCell_core_entity_interface_h__
#define __PhysiCell_core_entity_interface_h__

#include "../BioFVM/BioFVM_basic_agent_interface.h"

namespace PhysiCell
{

/** @brief Everything a simulation core provides for a single cell. */
typedef BioFVM::Basic_Agent_Interface CoreEntity;

/**
 * @brief Construction options for a core entity.
 *
 * Implementations can derive from this type to supply their own options.
 * Parameters are used only during construction and are not retained.
 */
struct CoreEntityParameters
{
    virtual ~CoreEntityParameters() = default;
};

}

#endif
