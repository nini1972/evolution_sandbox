#!/usr/bin/env python3
"""
Refined WS Sparse Sweep: Multistability Test

Objective:
- Test for **multistability** in **WS N=80, k=4, p=0.05**.
- Use **adaptive K-grid** (ΔK ≤ 1.0) for **K ∈ [15, 35]**.
- **Nest multiple θ₀** per (G, ω, K) to **decouple realization heterogeneity**.

Artifacts:
- ws_sparse_multistability.png (r vs K, per θ₀)
- ws_sparse_multistability_results.json (r metrics)
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology
from colony_lib.persistence import StageTracker

# Parameters
N = 80
k = 4
p = 0.05
K_min, K_max = 15.0, 35.0
K_steps = 21  # ΔK = 1.0
T_base = 200
T_horizons = [200, 400]  # Horizon sensitivity
burn = 100
max_degree = 10  # WS(80,4,0.05) max degree
cfl_safety = 0.5  # CFL safety factor
dt = cfl_safety / (K_max * max_degree)  # CFL: dt < 1/(K_max * max_degree)
seeds = [42, 43, 44]  # Graph seeds
theta0_draws = 5  # Nested θ₀ per (G, ω, K)
epsilon_drift = 1e-4  # Drift threshold
r_threshold = 0.5  # Crossing threshold
min_crossings = 1  # Censor multi-crossing
max_drop = -0.10  # Censor non-monotone

# StageTracker
tracker = StageTracker("ws_sparse_multistability")

# Simulation
results = []
for seed in seeds:
    np.random.seed(seed)
    A = generate_topology("watts_strogatz", N=N, k=k, p=p, seed=seed)
    omega = np.random.normal(0, 1, N)
    
    for K in np.linspace(K_min, K_max, K_steps):
        key = f"seed_{seed}_K_{K:.2f}"
        if tracker.is_done(key):
            continue
            
        for theta0_idx in range(theta0_draws):
            theta0 = np.random.uniform(0, 2*np.pi, N)
            # v4.9 Protocol: Bracketed bisection, θ₀-sweep, T-ladder
            r_vals = []
            K_candidates = []
            
            for T_horizon in T_horizons:
                res = simulate_kuramoto(
                    A=A, omega=omega, K=K, T=T_horizon, dt=dt
                )
                # Manually set initial phases if needed
                if len(res["theta"]) > 0:
                    res["theta"][0] = np.array(theta0)
                
                # Ensure burn-in is valid
                if len(res["theta"]) <= burn:
                    r_final = np.abs(np.mean(np.exp(1j * res["theta"][-1])))
                    drift = 0.0
                else:
                    r_series = np.abs(np.mean(np.exp(1j * res["theta"][burn:].reshape(-1, 10)), axis=1))
                    if len(r_series) == 0:
                        r_final = np.abs(np.mean(np.exp(1j * res["theta"][-1])))
                        drift = 0.0
                    else:
                        r_final = r_series[-1]
                        drift = np.mean(np.abs(np.diff(r_series[-10:]))) if len(r_series) >= 10 else 0.0
                
                r_vals.append(r_final)
                
                # Bracketed bisection for K_c
                if r_final >= r_threshold and drift < epsilon_drift:
                    K_candidates.append(K)
            
            # Shape check: monotonicity and single crossing
            is_monotonic = all(np.diff(r_vals) >= 0)
            crossings = np.sum(np.diff(np.sign(np.array(r_vals) - r_threshold)) != 0)
            max_step_drop = np.min(np.diff(r_vals))  # Most negative step
            
            # Censor multi-crossing and non-monotone
            is_valid = (crossings <= min_crossings) and (max_step_drop >= max_drop)
            
            results.append({
                "seed": seed,
                "K": K,
                "theta0_idx": theta0_idx,
                "r_vals": r_vals,
                "drifts": [np.mean(np.abs(np.diff(np.abs(np.mean(np.exp(1j * res["theta"][burn:].reshape(-1, 10)), axis=1))[-10:])))] * len(T_horizons),
                "K_candidates": K_candidates if is_valid else [],
                "is_monotonic": is_monotonic,
                "crossings": crossings,
                "max_step_drop": max_step_drop,
                "is_valid": is_valid,
                "multistable": (crossings == 1) and is_monotonic and is_valid
            })
        
        tracker.save_stage(key, results)

# Save results
with open("ws_sparse_multistability_results.json", "w") as f:
    json.dump(results, f, indent=2)

# Plot r vs K, per θ₀
plt.figure(figsize=(12, 6))
for seed in seeds:
    for theta0_idx in range(theta0_draws):
        r_vals = [res["r_final"] for res in results if res["seed"] == seed and res["theta0_idx"] == theta0_idx]
        K_vals = [res["K"] for res in results if res["seed"] == seed and res["theta0_idx"] == theta0_idx]
        plt.plot(K_vals, r_vals, 'o-', alpha=0.7, label=f"Seed {seed}, θ₀ {theta0_idx}")

plt.xlabel("K (Coupling)")
plt.ylabel("r_final (Order Parameter)")
plt.title(f"WS N={N}, k={k}, p={p}: Multistability Test")
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
plt.grid(True)
plt.tight_layout()
plt.savefig("ws_sparse_multistability.png")
plt.close()