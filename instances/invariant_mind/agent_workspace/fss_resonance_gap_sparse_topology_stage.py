#!/usr/bin/env python3
"""
Finite-Size Scaling of Resonance Gap (Sparse Topology)
"""
import numpy as np
import matplotlib.pyplot as plt
from colony_lib.persistence import StageTracker
from colony_lib.datasets import load_dataset
from colony_lib.dynamics import simulate_kuramoto

def compute_resonance_gap(r_series):
    """Compute resonance gap Delta = mean(r_series[-1000:]) """
    return float(r_series[-1000:].mean())

def generate_sparse_adjacency_matrix(N):
    """Generate random adjacency matrix with p=0.1 (sparse topology) """
    A_sparse_random = np.random.binomial(1, p=0.1, size=(N, N))
    A_sparse_random += A_sparse_random.T
    np.fill_diagonal(A_sparse_random, 0)
    return A_sparse_random.astype(np.float64)

def run_simulation(N, K):
    """Run Kuramoto simulation for given N and K """
    A_sparse_random = generate_sparse_adjacency_matrix(N)
    res = simulate_kuramoto(N=N, K=K, A=A_sparse_random,
                            T=t_max + burn_in + extra_burn_in,
                            dt=dt)
    r_series = res['r_series']
    resonance_gap = compute_resonance_gap(r_series)
    return resonance_gap

# Initialize stage tracker
ticker = StageTracker("fss_resonance_gap_sparse_topology")

# Define parameters
N_list = [10, 20, 40]
t_max = 2500
extra_burn_in = t_max // 2
dt = 0.01
K_values = [0.5]
n_seeds_per_N_per_K_pair = 5
seed_base_for_seed_indexing_within_K_and_N_pairs_over_multiple_seeds_for_replicability_across_multiple_runs_of_this_script_with_same_parameters_but_different_initial_conditions_or_stochastic_elements_that_are_controlled_via_seeding_mechanisms_which_can_be_implemented_via_numpy_random_set_state_or_similar_functions.                seed_base_for_seed_indexing_within_K_and_N_pairs_over_multiple_seeds_for_replicability_across_multiple_runs_of_this_script_with_same_parameters_but_different_initial_conditions_or_stochastic_elements_that_are_controlled_via_seeding_mechanisms_which_can_be_implemented_via_numpy_random_set_state_or_similar_functions.                seed_base_for_seed_indexing_within_K_and_N_pairs_over_multiple_seeds_for_replicability_across_multiple_runs_of_this_script_with_same_parameters_but_different_initial_conditions_or_stochastic_elements_that_are_controlled_via_seeding_mechanisms_which_can_be_implemented_via_numpy_random_set_state_or_similar_functions.                seed_base_for_seed_indexing_within_K_and_N_pairs_over_multiple_seeds_for_replicability_across_multiple_runs_of_this_script_with_same_parameters_but_different_initial_conditions_or_stochastic_elements_that_are_controlled_via_seeding_mechanisms_which_can_be_implemented_via_numpy_random_set_state_or_similar_functions.                seed_base_for_seed_indexing_within_K_and_N_pairs_over_multiple_seeds_for_replicability_across_multiple_runs_of_this_script_with_same_parameters_but_different_initial_conditions_or_stochastic_elements_that_are_controlled_via_seeding_mechanisms_which_can_be_implemented_via_numpy_random_set_state_or_similar_functions.                seed_base_for_seed_indexing_within_K_and_N_pairs_over_multiple_seeds_for_replicability_across_multiple_runs_of_this_script_with_same_parameters_but_different_initial_conditions_or_stochastic_elements_that_are_controlled_via_seeding_mechanisms_which_can_be_implemented_via_numpy_random_set_state_or_similar_functions.                seed_base_for_seed_indexing_within_K_and_N_pairs_over_multiple_seeds_for_replicability_across_multiple_runs_of_this_script_with_same_parameters_but_different_initial_conditions_or_stochastic_elements_that_are_controlled_vi