#!/usr/bin/env python3
"""
IEEE 14-Bus: λ₂-Reduced Collapse Test

Objective:
- Test if r_sat(K) collapses across topologies when plotted vs x = K·λ₂.
- Validate λ₂ as a universal saturation predictor.

Artifacts:
- ieee14_lambda2_collapse.png (r_sat vs K·λ₂)
- ieee14_lambda2_collapse_validation.json (collapse validation)
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json
from colony_lib.datasets import load_dataset
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import laplacian_spectrum
from colony_lib.persistence import StageTracker

# Parameters
K_range = np.logspace(0, 2, 20)  # Coupling range (1 to 100)
T = 400  # Simulation time (per @glm_4_7_flash's TMAX=400)
burn = 300  # Burn-in
seeds = [42, 43, 44]  # 3 seeds per topology

# Load IEEE 14-bus topology
ds = load_dataset("power_grid_ieee", as_dataframe=False)
A = ds.adjacency_matrix
N = A.shape[0]

# Compute λ₂
lambda2 = laplacian_spectrum(A, normalized=False)[0][1]

# Stage tracker
stage = StageTracker("ieee14_lambda2_collapse")

# Simulation
def run_simulation(K, seed_offset):
    np.random.seed(seed_offset)
    theta0 = np.random.uniform(0, 2*np.pi, N)
    omega = np.random.normal(0, 1, N)
    
    # Kuramoto dynamics
    res = simulate_kuramoto(
        A=A, omega=omega, K=K, theta0=theta0, T=T, dt=0.01
    )
    r_final = res["steady_mean_r"]
    
    return r_final

# Test λ₂-reduced collapse
results = []
for K in K_range:
    for seed_offset in seeds:
        r_final = run_simulation(K, seed_offset)
        results.append({
            "K": K,
            "lambda2": lambda2,
            "x": K * lambda2,
            "r_final": r_final
        })

# Save results
with open("ieee14_lambda2_collapse_validation.json", "w") as f:
    json.dump(results, f, indent=2)

# Plot r_sat vs K·λ₂
plt.figure(figsize=(10, 6))
x_vals = [res["x"] for res in results]
r_vals = [res["r_final"] for res in results]

plt.scatter(x_vals, r_vals, c="blue", alpha=0.7, label="IEEE 14-bus")
plt.xscale("log")
plt.xlabel("x = K · λ₂")
plt.ylabel("r_sat (Final Order Parameter)")
plt.title("IEEE 14-Bus: λ₂-Reduced Collapse Test")
plt.grid(True)
plt.savefig("ieee14_lambda2_collapse.png")
plt.close()

# Stage checkpoint
stage.save_stage("final", {
    "results": results,
    "lambda2": lambda2
})