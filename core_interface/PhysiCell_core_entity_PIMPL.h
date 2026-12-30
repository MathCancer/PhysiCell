#ifndef __PhysiCell_core_entity_PIMPL_h__
#define __PhysiCell_core_entity_PIMPL_h__

#include <vector>

#include "PhysiCell_core_entity_interface.h"

namespace PhysiCell {

/**
 * @brief PIMPL base for classes (i.e. Cell) backed by a CoreEntity.
 *
 * Implements the CoreEntity interface by delegating every call to the wrapped
 * CoreEntity, which is chosen at runtime by the installed CoreImplementation.
 * The wrapped entity is owned and deleted by this class.
 */
class CoreEntityPIMPL : public CoreEntity
{
protected:
	CoreEntity* pImpl = nullptr;

public:
	CoreEntityPIMPL() = default;
	explicit CoreEntityPIMPL(CoreEntity* core_entity)
		: pImpl(core_entity)
	{}

	virtual ~CoreEntityPIMPL()
	{
		delete pImpl;
	}

	CoreEntityPIMPL(const CoreEntityPIMPL&) = delete;
	CoreEntityPIMPL& operator=(const CoreEntityPIMPL&) = delete;

	CoreEntity* get_core_entity()
	{ return pImpl; }

	const CoreEntity* get_core_entity() const
	{ return pImpl; }

	BioFVM::Vector_View position() override
	{ return pImpl->position(); }

	// ---- BioFVM::Basic_Agent_Interface ---------------------------------------

	void set_total_volume(double a0) override
	{ pImpl->set_total_volume(a0); }

	void update_voxel_index() override
	{ pImpl->update_voxel_index(); }

	void release_internalized_substrates() override
	{ pImpl->release_internalized_substrates(); }

	void set_internal_uptake_constants(double dt) override
	{ pImpl->set_internal_uptake_constants(dt); }

	void register_microenvironment(BioFVM::Microenvironment_Interface* a0) override
	{ pImpl->register_microenvironment(a0); }

	BioFVM::Microenvironment_Interface* get_microenvironment_interface() override
	{ return pImpl->get_microenvironment_interface(); }

	int& ID() override
	{ return pImpl->ID(); }

	int& index() override
	{ return pImpl->index(); }

	bool is_active() override
	{ return pImpl->is_active(); }

	void set_is_active(bool value) override
	{ pImpl->set_is_active(value); }

	double* secretion_rates() override
	{ return pImpl->secretion_rates(); }

	double* saturation_densities() override
	{ return pImpl->saturation_densities(); }

	double* uptake_rates() override
	{ return pImpl->uptake_rates(); }

	double* net_export_rates() override
	{ return pImpl->net_export_rates(); }

	double* internalized_total_substrates() override
	{ return pImpl->internalized_total_substrates(); }

	double* fraction_released_at_death() override
	{ return pImpl->fraction_released_at_death(); }

	double* fraction_transferred_when_ingested() override
	{ return pImpl->fraction_transferred_when_ingested(); }

	void simulate_secretion_and_uptake(double dt) override
	{ pImpl->simulate_secretion_and_uptake(dt); }

	int get_current_voxel_index() override
	{ return pImpl->get_current_voxel_index(); }

	double* nearest_density_vector() override
	{ return pImpl->nearest_density_vector(); }

	std::vector<double>& nearest_gradient(int substrate_index) override
	{ return pImpl->nearest_gradient(substrate_index); }
};

} // namespace PhysiCell

#endif // __PhysiCell_core_entity_PIMPL_h__
