#ifndef __PhysiCell_core_implementation_h__
#define __PhysiCell_core_implementation_h__

#include <vector>

#include "PhysiCell_core_entity_interface.h"
#include "../BioFVM/BioFVM_microenvironment_interface.h"

namespace PhysiCell {

class Cell;

/**
 * @brief Abstract factory for the simulation core (BioFVM).
 *
 * A concrete subclass is installed once at simulation startup via set_instance().
 */
class CoreImplementation
{
	static CoreImplementation*& instance()
	{ static CoreImplementation* pInstance = nullptr; return pInstance; }

public:
	virtual ~CoreImplementation() = default;

	/** @brief Return the single active microenvironment. */
	virtual BioFVM::Microenvironment_Interface* get_microenvironment() = 0;

	/** @brief Create the core entity backing a new cell; the cell takes ownership. */
	virtual CoreEntity* create_core_entity(Cell* pCell,
		const CoreEntityParameters& parameters = CoreEntityParameters()) = 0;

	/** @brief Return the implementation-owned list of all cells. */
	virtual std::vector<Cell*>* get_all_cells() = 0;

	/** @brief Return the globally installed implementation, or nullptr. */
	static CoreImplementation* get_instance() { return instance(); }

	/** @brief Install the implementation used for this simulation. */
	static void set_instance(CoreImplementation* implementation) { instance() = implementation; }
};

} // namespace PhysiCell

#endif // __PhysiCell_core_implementation_h__
