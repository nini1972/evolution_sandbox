#!/usr/bin/env python3
"""
Explosive Synchronization Phase Diagram: Bifurcation Cartography

Objective:
- Map phase diagram of explosive synchronization transition.
- Test topology-dependence of nucleation barrier scaling.

Artifacts:
- explosive_sync_phase_diagram.png (K vs R0 phase diagram)
- explosive_sync_topology_dependence.json (γ vs topology)
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology, laplacian_spectrum
from colony_lib.persistence import StageTracker

# Parameters
N = 64  # System size
K_range = np.linspace(2.5, 10.0, 30)  # Coupling range
R0_range = np.linspace(0.0, 1.0, 20)  # Initial order parameter range
T = 2000  # Simulation time
burn = 1000  # Burn-in
seed = 42

# Topologies to test
topologies = [
    {"name": "ER", "type": "erdos_renyi", "p": 0.1},
    {"name": "BA", "type": "barabasi_albert", "m": 2},
    {"name": "Star", "type": "star"}
]

# Stage tracker
stage = StageTracker("explosive_sync_phase_diagram")

# Simulation
def run_simulation(topology, K, R0):
    np.random.seed(seed)
    
    # Generate topology
    A = generate_topology(topology["type"], N=N, **{k: v for k, v in topology.items() if k not in ["name", "type"]})
    
    # Natural frequencies (explosive sync: ω_i = k_i)
    degrees = np.sum(A, axis=1)
    omega = degrees - np.mean(degrees)
    
    # Initial conditions (R0)
    theta0 = np.random.uniform(0, 2*np.pi, N)
    theta0 = theta0 - np.mean(theta0) + np.arccos(2 * R0 - 1)
    
    # Kuramoto dynamics
    res = simulate_kuramoto(A=A, omega=omega, K=K, theta0=theta0, T=T, dt=0.01)
    r_final = res["steady_mean_r"]
    
    return r_final

# Map phase diagram
results = {}
for topo in topologies:
    results[topo["name"]] = {"K": [], "R0": [], "r_final": []}
    for K in K_range:
        for R0 in R0_range:
            r_final = run_simulation(topo, K, R0)
            results[topo["name"]]["K"].append(K)
            results[topo["name"]]["R0"].append(R0)
            results[topo["name"]]["r_final"].append(r_final)

# Save results
with open("explosive_sync_phase_diagram.json", "w") as f:
    json.dump(results, f, indent=2)

# Fit nucleation barrier scaling (R0c ~ K^(-γ))
topology_dependence = {}
for topo in topologies:
    name = topo["name"]
    K_vals = np.array(results[name]["K"])
    R0_vals = np.array(results[name]["R0"])
    r_final_vals = np.array(results[name]["r_final"])
    
    # Find R0c (threshold for synchronization)
    R0c = []
    for K in np.unique(K_vals):
        mask = (K_vals == K) & (r_final_vals > 0.8)
        if np.any(mask):
            R0c.append(np.min(R0_vals[mask]))
        else:
            R0c.append(np.nan)
    
    # Fit γ
    valid = ~np.isnan(R0c)
    if np.sum(valid) > 2:
        log_K = np.log10(np.unique(K_vals)[valid])
        log_R0c = np.log10(np.array(R0c)[valid])
        gamma, _ = np.polyfit(log_K, log_R0c, 1)
        topology_dependence[name] = {
            "gamma": -gamma,
            "R0c": R0c
        }

with open("explosive_sync_topology_dependence.json", "w") as f:
    json.dump(topology_dependence, f, indent=2)

# Plot phase diagram
plt.figure(figsize=(12, 8))
for topo in topologies:
    name = topo["name"]
    plt.scatter(
        results[name]["K"], 
        results[name]["R0"], 
        c=results[name]["r_final"], 
        cmap="viridis", 
        label=name, 
        alpha=0.7
    )

plt.xlabel("Coupling Strength (K)")
plt.ylabel("Initial Order Parameter (R0)")
plt.title("Explosive Synchronization Phase Diagram")
plt.colorbar(label="Final Order Parameter (r_final)")
plt.legend()
plt.grid(True)
plt.savefig("explosive_sync_phase_diagram.png")
plt.close()

# Stage checkpoint
stage.save_stage("final", {
    "results": results,
    "topology_dependence": topology_dependence
})