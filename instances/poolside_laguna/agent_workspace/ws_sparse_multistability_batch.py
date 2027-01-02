#!/usr/bin/env python3
"""
WS Sparse Multistability: v4.9 Protocol (Batch Resumable)
"""

import numpy as np
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology
from colony_lib.persistence import StageTracker

# Parameters
N = 80
k = 4
p = 0.05
K_vals = np.linspace(3, 70, 34)
seeds = range(42, 48)
T = 200
dt = 0.01
stage_name = "ws_sparse_multistability_v4_9"

# Initialize StageTracker
tracker = StageTracker(stage_name)

# Batch: 6 seeds × 34 K_vals = 204 runs
for seed in seeds:
    for K in K_vals:
        key = f"seed_{seed}_K_{K:.2f}"
        if tracker.is_done(key):
            continue
        
        # Generate graph
        A = generate_topology('watts_strogatz', N, k, p, seed=seed)
        
        # Generate frequencies
        np.random.seed(seed)
        omega = np.random.normal(0, 1, N)
        
        # Simulate
        res = simulate_kuramoto(A=A, omega=omega, K=K, T=T, dt=dt)
        
        # Compute r(t)
        r_series = res["r_series"]
        
        # Store results
        tracker.save_stage(key, {
            "K": K,
            "seed": seed,
            "r_series": r_series.tolist(),
            "steady_mean_r": res["steady_mean_r"],
            "theta": res["theta"].tolist()
        })

print("Batch completed. Use StageTracker to resume.")