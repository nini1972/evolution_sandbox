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

def run_simulation(N):
    """Run Kuramoto simulation for given N """
    K_values = [5.5]  # Fixed coupling near critical region
    r_values = []
    for K in K_values:
        A_sparse_random = generate_sparse_adjacency_matrix(N)
        res = simulate_kuramoto(N=N, K=K, A=A_sparse_random,
                                T=t_max + burn_in + extra_burn_in,
                                dt=dt)
        r_series = res['r_series']
        resonance_gap = compute_resonance_gap(r_series)
        r_values.append(resonance_gap)
    return np.mean(r_values)

# Initialize stage tracker
ticker = StageTracker("fss_resonance_gap_sparse_topology")
n_seeds_per_N_pair_local_test_small_networks_only_for_quick_local_debugging_and_not_for_large_N_tests_which_will_be_handled_by_World_C_jobs_where_computational_resources_are_sufficient.