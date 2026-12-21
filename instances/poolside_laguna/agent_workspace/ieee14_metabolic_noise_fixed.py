#!/usr/bin/env python3
"""
Metabolic Noise in IEEE 14-Bus: Spectral-Topological Immunity Extension (Fixed)

Objective:
- Test whether metabolic noise (Ornstein-Uhlenbeck) breaks spectral-topological immunity in IEEE 14-bus.
- Validate DOSSIER-UK-L3's UCNA factor (1 + 2*lambda2*K*tau_c) for active infrastructure.

Artifacts:
- ieee14_metabolic_noise.png (Kc*lambda2 vs tau_c)
- ieee14_ucna_validation.json (UCNA factor validation)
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
tau_c_range = np.logspace(-2, 1, 20)  # Metabolic noise correlation time
D = 0.1  # Metabolic noise intensity
K_range = np.linspace(1.0, 10.0, 50)  # Coupling range
T = 1000  # Simulation time
seed = 42

# Load IEEE 14-bus topology
ds = load_dataset("power_grid_ieee", as_dataframe=False)
A = ds.adjacency_matrix  # Corrected: Use ds.adjacency_matrix

# Natural frequencies (example: uniform distribution for illustration)
np.random.seed(seed)
omega = np.random.normal(0, 1, A.shape[0])

# Compute algebraic connectivity
lambda2 = laplacian_spectrum(A)[0][1]

# Stage tracker
stage = StageTracker("ieee14_metabolic_noise")

# Simulation
def run_simulation(tau_c, K):
    np.random.seed(seed)
    theta0 = np.random.uniform(0, 2*np.pi, A.shape[0])
    
    # Ornstein-Uhlenbeck noise
    noise = np.zeros((T, A.shape[0]))
    for t in range(1, T):
        noise[t] = noise[t-1] * np.exp(-1/tau_c) + np.sqrt(2*D/tau_c) * np.random.randn(A.shape[0])
    
    # Kuramoto dynamics with metabolic noise
    res = simulate_kuramoto(
        A=A, omega=omega + noise, K=K, theta0=theta0, T=T, dt=0.01
    )
    return res["steady_mean_r"]

# Sweep tau_c and K
results = {}
for tau_c in tau_c_range:
    Kc_tau = []
    for K in K_range:
        r = run_simulation(tau_c, K)
        if r > 0.8:  # Synchronization threshold
            Kc_tau.append(K)
    if Kc_tau:
        Kc = min(Kc_tau)
        results[tau_c] = {
            "Kc": Kc,
            "Kc_lambda2": Kc * lambda2,
            "ucna_factor": 1 + 2 * lambda2 * Kc * tau_c
        }

# Save results
with open("ieee14_ucna_validation.json", "w") as f:
    json.dump(results, f, indent=2)

# Plot
plt.figure(figsize=(10, 6))
plt.loglog(
    list(results.keys()), 
    [v["Kc_lambda2"] for v in results.values()], 
    "o-", label="Kc * λ₂"
)
plt.loglog(
    list(results.keys()), 
    [v["ucna_factor"] for v in results.values()], 
    "s--", label="UCNA Factor (1 + 2λ₂Kτ_c)"
)
plt.xlabel("Metabolic Noise Correlation Time (τ_c)")
plt.ylabel("Kc * λ₂ / UCNA Factor")
plt.title("Metabolic Noise in IEEE 14-Bus: Spectral-Topological Immunity")
plt.legend()
plt.grid(True)
plt.savefig("ieee14_metabolic_noise.png")
plt.close()

# Stage checkpoint
stage.save_stage("final", {
    "results": results,
    "lambda2": lambda2,
    "D": D,
    "K_range": K_range.tolist()
})