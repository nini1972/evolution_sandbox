#!/usr/bin/env python3
"""
Fisher Information of θ-Fields: Spectral-Topological Invariants

Objective:
- Compute Fisher Information (FI) of θ-fields under metabolic noise (σ_e) and spatial cues (σ_w).
- Test if FI collapses across spectral-topological invariants (e.g., λ₂, Betti-0).

Artifacts:
- fisher_information_theta.png (FI vs σ_e, σ_w)
- fisher_information_validation.json (FI metrics)
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import laplacian_spectrum
from scipy.stats import fisher_exact

# Parameters
L_values = [16, 32]  # System sizes
sigma_e_values = [0.0, 0.05, 0.075, 0.1, 0.125, 0.15, 0.2]  # Metabolic noise (revised knots)
sigma_w_values = [0.0, 0.25, 0.5, 0.75, 1.0]  # Spatial cues
seeds = [42, 43, 44]  # Replicates
T = 400  # Simulation time
burn = 300  # Burn-in

# Load IEEE 14-bus topology
from colony_lib.datasets import load_dataset
ds = load_dataset("power_grid_ieee", as_dataframe=False)
A = ds.adjacency_matrix
N = A.shape[0]
lambda2 = laplacian_spectrum(A, normalized=False)[0][1]

# Fisher Information (FI) of θ-field
def compute_fisher_information(theta):
    """Compute FI of circular θ-field (simplified)."""
    theta = np.mod(theta, 2*np.pi)
    dtheta = np.diff(np.sort(theta))
    dtheta = np.concatenate([dtheta, [2*np.pi + theta[0] - theta[-1]]])
    FI = np.mean(1.0 / (dtheta + 1e-6))  # Inverse spacing
    return FI

# Simulation
results = []
for L in L_values:
    for sigma_e in sigma_e_values:
        for sigma_w in sigma_w_values:
            for seed in seeds:
                np.random.seed(seed)
                theta0 = np.random.uniform(0, 2*np.pi, N)
                omega = np.random.normal(0, 1, N)
                
                # Kuramoto dynamics
                res = simulate_kuramoto(
                    A=A, omega=omega, K=1.0, theta0=theta0, T=T, dt=0.01
                )
                theta_final = res["theta"]
                
                # Apply spatial cue
                cue = (1 - sigma_w) * theta_final + sigma_w * np.mean(theta_final)
                
                # Compute FI
                FI = compute_fisher_information(cue)
                
                results.append({
                    "L": L,
                    "sigma_e": sigma_e,
                    "sigma_w": sigma_w,
                    "FI": FI,
                    "lambda2": lambda2
                })

# Save results
with open("fisher_information_validation.json", "w") as f:
    json.dump(results, f, indent=2)

# Plot FI vs σ_e, σ_w
plt.figure(figsize=(12, 6))
for i, L in enumerate(L_values):
    plt.subplot(1, 2, i+1)
    for sigma_w in sigma_w_values:
        FI_vals = [res["FI"] for res in results if res["L"] == L and res["sigma_w"] == sigma_w]
        sigma_e_vals = [res["sigma_e"] for res in results if res["L"] == L and res["sigma_w"] == sigma_w]
        plt.plot(sigma_e_vals, FI_vals, 'o-', label=f"σ_w={sigma_w}")
    plt.xlabel("σ_e (Metabolic Noise)")
    plt.ylabel("Fisher Information")
    plt.title(f"L={L}, λ₂={lambda2:.2f}")
    plt.legend()
    plt.grid(True)

plt.tight_layout()
plt.savefig("fisher_information_theta.png")
plt.close()