/*
#############################################################################
# If you use BioFVM in your project, please cite BioFVM and the version     #
# number, such as below:                                                    #
#                                                                           #
# We solved the diffusion equations using BioFVM (Version 1.1.7) [1]        #
#                                                                           #
# [1] A. Ghaffarizadeh, S.H. Friedman, and P. Macklin, BioFVM: an efficient #
#    parallelized diffusive transport solver for 3-D biological simulations,#
#    Bioinformatics 32(8): 1256-8, 2016. DOI: 10.1093/bioinformatics/btv730 #
#                                                                           #
#############################################################################
#                                                                           #
# BSD 3-Clause License (see https://opensource.org/licenses/BSD-3-Clause)   #
#                                                                           #
# Copyright (c) 2015-2025, Paul Macklin and the BioFVM Project              #
# All rights reserved.                                                      #
#                                                                           #
# Redistribution and use in source and binary forms, with or without        #
# modification, are permitted provided that the following conditions are    #
# met:                                                                      #
#                                                                           #
# 1. Redistributions of source code must retain the above copyright notice, #
# this list of conditions and the following disclaimer.                     #
#                                                                           #
# 2. Redistributions in binary form must reproduce the above copyright      #
# notice, this list of conditions and the following disclaimer in the       #
# documentation and/or other materials provided with the distribution.      #
#                                                                           #
# 3. Neither the name of the copyright holder nor the names of its          #
# contributors may be used to endorse or promote products derived from this #
# software without specific prior written permission.                       #
#                                                                           #
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS       #
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED #
# TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A           #
# PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER #
# OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,  #
# EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,       #
# PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR        #
# PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF    #
# LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING      #
# NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS        #
# SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.              #
#                                                                           #
#############################################################################
*/

#ifndef __BioFVM_microenvironment_interface_h__
#define __BioFVM_microenvironment_interface_h__

#include <string>
#include <vector>
#include "BioFVM_agent_container.h"
#include "BioFVM_mesh.h"
#include "pugixml.hpp"

namespace BioFVM{

/**
 * @brief Abstract interface for microenvironment implementations
 *
 * This interface provides an abstraction layer around the microenvironment,
 * allowing different implementations (e.g., BioFVM) to be plugged in without
 * modifying the rest of the codebase.
 */
class Microenvironment_Interface
{
public:
	virtual ~Microenvironment_Interface() = default;

	// ========================================================================
	// Setup
	// ========================================================================

	/** @brief Setup microenvironment from XML configuration */
	virtual bool setup_microenvironment_from_XML( const std::string& filename ) = 0;

	/** @brief Initialize the microenvironment */
	virtual void initialize() = 0;

	// ========================================================================
	// Configuration queries
	// ========================================================================

	/** @brief Check if simulating in 2D mode */
	virtual bool simulate_2D() const = 0;

	/** @brief Check if gradient calculation is enabled */
	virtual bool calculate_gradients() const = 0;

	// ========================================================================
	// Metadata access
	// ========================================================================

	/** @brief Get microenvironment name */
	virtual const std::string& get_name() const = 0;

	/** @brief Get time units */
	virtual const std::string& get_time_units() const = 0;

	/** @brief Get spatial units */
	virtual const std::string& get_spatial_units() const = 0;

	// ========================================================================
	// Mesh access
	// ========================================================================

	/** @brief Get the mesh */
	virtual const Cartesian_Mesh& get_mesh() const = 0;

	/** @brief Get the number of voxels in the mesh */
	virtual unsigned int number_of_voxels() const = 0;

	// ========================================================================
	// Substrates
	// ========================================================================

	/** @brief Get the number of density substrates */
	virtual unsigned int number_of_densities() const = 0;

	/** @brief Find the index of a substrate by name */
	virtual int find_density_index(const std::string& name) const = 0;

	/** @brief Get substrate names */
	virtual const std::vector<std::string>& get_density_names() const = 0;

	/** @brief Get substrate units */
	virtual const std::vector<std::string>& get_density_units() const = 0;

	/** @brief Get diffusion coefficients, one per substrate */
	virtual const double* get_diffusion_coefficients() const = 0;

	/** @brief Get decay rates, one per substrate */
	virtual const double* get_decay_rates() const = 0;

	/** @brief Get density vector at voxel index */
	virtual double* density_vector(int n) = 0;

	// ========================================================================
	// Dirichlet conditions
	// ========================================================================

	/** @brief Activate or deactivate a substrate in all Dirichlet nodes */
	virtual void set_substrate_dirichlet_activation(int substrate_index, bool new_value) = 0;

	/** @brief Check if a substrate is activated in all Dirichlet nodes */
	virtual bool get_substrate_dirichlet_activation(int substrate_index) const = 0;

	// ========================================================================
	// Simulation
	// ========================================================================

	/** @brief Simulate diffusion and decay of substrates for a time step of duration dt */
	virtual void simulate_diffusion_decay(double dt) = 0;

	/** @brief Simulate secretion, uptake and net export of all agents for a time step of duration dt */
	virtual void simulate_secretion_and_uptake(double dt) = 0;

	/** @brief Compute all gradient vectors */
	virtual void compute_all_gradient_vectors() = 0;

	// ========================================================================
	// Agents
	// ========================================================================

	/** @brief Get pointer to the agent container */
	virtual Agent_Container* get_agent_container() = 0;

	/** @brief Set the agent container */
	virtual void set_agent_container(Agent_Container* container) = 0;

	/** @brief Update voxel indices for all agents in parallel */
	virtual void update_container() = 0;

	// ========================================================================
	// I/O
	// ========================================================================

	/** @brief Write microenvironment data to MATLAB file */
	virtual void write_to_matlab(std::string filename) = 0;
};

// Global accessors for the microenvironment interface
// Implemented in BioFVM_microenvironment.cpp
Microenvironment_Interface* microenvironment_i();

} // namespace BioFVM

#endif // __BioFVM_microenvironment_interface_h__
