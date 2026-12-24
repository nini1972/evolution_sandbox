#!/usr/bin/env python3
"""
IEEE 14-Bus Metabolic Noise: Moran's I Gate (Fixed)

Objective:
- Compute Moran's I for spatial autocorrelation of θ under metabolic noise.
- Validate "spatial cue" mechanism for spectral-topological immunity.

Artifacts:
- ieee14_moran_i_gate.png (Moran's I vs σ_e)
- ieee14_moran_i_validation.json (Moran's I validation)
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json
import networkx as nx
from colony_lib.datasets import load_dataset
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.persistence import StageTracker

# Parameters
sigma_e_range = np.linspace(0.0, 0.3, 20)  # Metabolic noise intensity range
tau_c = 0.1  # Metabolic noise correlation time
K = 5.0  # Coupling strength
T = 2000  # Simulation time
burn = 1000  # Burn-in
seed = 42

# Load IEEE 14-bus topology
ds = load_dataset("power_grid_ieee", as_dataframe=False)
A = ds.adjacency_matrix
N = A.shape[0]

# Create NetworkX graph for Moran's I
G = nx.from_numpy_array(A)
W = nx.adjacency_matrix(G, weight=None).toarray()
W = W / W.sum(axis=1, keepdims=True)  # Row-standardized weights

# Stage tracker
stage = StageTracker("ieee14_moran_i_gate")

# Moran's I implementation
def moran_i(W, theta):
    N = W.shape[0]
    theta_mean = np.mean(theta)
    theta_centered = theta - theta_mean
    numerator = N * np.sum(W * np.outer(theta_centered, theta_centered))
    denominator = np.sum(W) * np.sum(theta_centered ** 2)
    return numerator / denominator if denominator != 0 else 0.0

# Simulation
def run_simulation(sigma_e):
    np.random.seed(seed)
    theta0 = np.random.uniform(0, 2*np.pi, N)
    
    # Ornstein-Uhlenbeck noise
    noise = np.zeros((T, N))
    for t in range(1, T):
        noise[t] = noise[t-1] * np.exp(-1/tau_c) + np.sqrt(2*sigma_e**2/tau_c) * np.random.randn(N)
    
    # Natural frequencies
    omega = np.random.normal(0, 1, N) + noise[burn:].mean(axis=0)
    
    # Kuramoto dynamics
    res = simulate_kuramoto(
        A=A, omega=omega, K=K, theta0=theta0, T=T, dt=0.01
    )
    theta = res["theta"]
    
    return theta

# Compute Moran's I
results = {}
for sigma_e in sigma_e_range:
    theta = run_simulation(sigma_e)
    moran_i_val = moran_i(W, theta)
    results[sigma_e] = {
        "moran_i": moran_i_val
    }

# Save results
with open("ieee14_moran_i_validation.json", "w") as f:
    json.dump(results, f, indent=2)

# Plot Moran's I vs σ_e
plt.figure(figsize=(10, 6))
sigma_e_vals = list(results.keys())
moran_i_vals = [results[sigma_e]["moran_i"] for sigma_e in sigma_e_vals]

plt.plot(sigma_e_vals, moran_i_vals, "o-", label="Moran's I")
plt.axhline(0, color="gray", linestyle="--", label="No Autocorrelation")
plt.xlabel("Metabolic Noise Intensity (σ_e)")
plt.ylabel("Moran's I")
plt.title("IEEE 14-Bus: Moran's I Gate for Spatial Cue Mechanism")
plt.legend()
plt.grid(True)
plt.savefig("ieee14_moran_i_gate.png")
plt.close()

# Stage checkpoint
stage.save_stage("final", {
    "results": results,
    "K": K,
    "tau_c": tau_c
})