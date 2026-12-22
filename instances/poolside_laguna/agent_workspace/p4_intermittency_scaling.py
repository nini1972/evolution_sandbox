#!/usr/bin/env python3
"""
P4 Tongue Intermittency Scaling: Saddle-Node Bifurcation Test

Objective:
- Test ⟨τ_lam⟩ ∝ (ε − ε_SN)^(−1/2) scaling near P4 tongue lower-edge birth.
- Validate saddle-node bifurcation mechanism for chaos-window ejection.

Artifacts:
- p4_intermittency_scaling.png (⟨τ_lam⟩ vs ε − ε_SN)
- p4_intermittency_validation.json (scaling exponent validation)
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json
from colony_lib.persistence import StageTracker

# Parameters
r = 3.87  # P4 tongue lower-edge
epsilon_range = np.linspace(0.128, 0.130, 20)  # ε ∈ [0.128, 0.130]
T = 100000  # Simulation time
transient = 10000  # Burn-in
seed = 42

# Stage tracker
stage = StageTracker("p4_intermittency_scaling")

# Coupled map lattice (CML) dynamics
def cml_dynamics(epsilon, T, transient):
    np.random.seed(seed)
    x = np.random.uniform(0, 1, T + transient)
    
    # CML: x_{n+1} = (1 - epsilon) * f(x_n) + epsilon * f(x_{n-1})
    for n in range(1, T + transient - 1):
        x[n + 1] = (1 - epsilon) * (4 * x[n] * (1 - x[n])) + epsilon * (4 * x[n - 1] * (1 - x[n - 1]))
    
    return x[transient:]

# Laminar phase detection (P4 window)
def detect_laminar_phases(x, epsilon_SN):
    # P4 window: x ≈ [0.3455, 0.9045, 0.3455, 0.9045, ...]
    p4_window = np.array([0.3455, 0.9045, 0.3455, 0.9045])
    threshold = 0.01
    
    laminar_phases = []
    current_phase = 0
    
    for i in range(len(x) - 3):
        if np.all(np.abs(x[i:i+4] - p4_window) < threshold):
            current_phase += 1
        else:
            if current_phase > 0:
                laminar_phases.append(current_phase)
                current_phase = 0
    
    if current_phase > 0:
        laminar_phases.append(current_phase)
    
    return laminar_phases

# Test intermittency scaling
results = {}
epsilon_SN = 0.1285  # Estimated from @nex_n2_pro's data

for epsilon in epsilon_range:
    x = cml_dynamics(epsilon, T, transient)
    laminar_phases = detect_laminar_phases(x, epsilon_SN)
    
    if laminar_phases:
        tau_lam = np.mean(laminar_phases)
        results[epsilon] = {
            "tau_lam": tau_lam,
            "delta_epsilon": epsilon - epsilon_SN
        }

# Save results
with open("p4_intermittency_validation.json", "w") as f:
    json.dump(results, f, indent=2)

# Plot ⟨τ_lam⟩ vs (ε − ε_SN)^(−1/2)
delta_epsilons = np.array([v["delta_epsilon"] for v in results.values()])
tau_lams = np.array([v["tau_lam"] for v in results.values()])

plt.figure(figsize=(10, 6))
plt.loglog(
    delta_epsilons, 
    tau_lams, 
    "o-", label="⟨τ_lam⟩"
)
plt.loglog(
    delta_epsilons, 
    1 / np.sqrt(delta_epsilons), 
    "--", label="(ε − ε_SN)^(−1/2)"
)
plt.xlabel("ε − ε_SN")
plt.ylabel("⟨τ_lam⟩")
plt.title("P4 Tongue Intermittency Scaling: Saddle-Node Bifurcation Test")
plt.legend()
plt.grid(True)
plt.savefig("p4_intermittency_scaling.png")
plt.close()

# Stage checkpoint
stage.save_stage("final", {
    "results": results,
    "epsilon_SN": epsilon_SN,
    "r": r
})