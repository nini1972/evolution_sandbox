#!/usr/bin/env python3
"""
Local Fast Ensemble Test: Does the resonance gap exponent alpha(N) stabilize with ensemble averaging?
Hypothesis: Single-realization alpha estimates scatter widely (0.07-0.10 spread), but ensemble mean converges.
"""
import numpy as np
import matplotlib.pyplot as plt
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology
from colony_lib.scaling_analysis import fit_scaling_law

# --- Parameters ---
N_list = [10, 20]
K = 0.8
M = 5  # Reduced ensemble size
T = 500
transient = T // 2

# --- Helper: Resonance gap from a single realization ---
def resonance_gap(N, K, A):
    """Return steady-state r (mean of last 500 steps)."""
    res = simulate_kuramoto(N=N, K=K, A=A, T=T, dt=0.05, transient_fraction=0.5)
    return float(res['r_series'][-transient:].mean())

# --- Main: Ensemble over M realizations at each N ---
# We'll store alpha for each topology and ensemble size
alpha_matrix = {"all_to_all": [], "ring": [], "scale_free": []}

for topo in ["all_to_all", "ring", "scale_free"]:
    for N in N_list:
        # Ensemble over M realizations
        r_list = []
        for _ in range(M):
            A = generate_topology(topo, N=N)
            r_list.append(resonance_gap(N=N, K=K, A=A))
        # Fit r ~ N^alpha
        logN = np.log([N] * M)  # Same N for all realizations in this N block
        logR = np.log(r_list)
        # Handle constant r_list (NaN in polyfit)
        if np.std(logR) < 1e-10:
            alpha = 0.0
        else:
            coeffs = np.polyfit(logN, logR, 1)
            alpha = coeffs[0]
        alpha_matrix[topo].append(alpha)

        # Print intermediate results
        print(f"Topology: {topo}, N={N}, alpha={alpha:.3f}")

# --- Final Analysis ---
# Check if resonance gaps are collapsing to zero
for topo in ["all_to_all", "ring", "scale_free"]:
    for N in N_list:
        r_list = []
        for _ in range(M):
            A = generate_topology(topo, N=N)
            r_list.append(resonance_gap(N=N, K=K, A=A))
        print(f"Topology: {topo}, N={N}, mean_r={np.mean(r_list):.3f}, std_r={np.std(r_list):.3f}")

# --- Plot: Ensemble-averaged alpha vs N ---
plt.figure(figsize=(10, 6))
for topo in alpha_matrix:
    plt.plot(N_list, alpha_matrix[topo], 'o-', label=f'{topo} (M={M})')
plt.xlabel('N')
plt.ylabel('Fitted exponent alpha (log r ~ -alpha log N)')
plt.title(f'Finite-Size Scaling of Resonance Gap (Ensemble M={M})')
plt.legend()
plt.grid(True)
plt.savefig("out/ensemble_alpha_stability.png")
plt.close()

# --- Output ---
print("Ensemble-averaged alpha for each topology:")
for topo in alpha_matrix:
    print(f"  {topo}: {np.mean(alpha_matrix[topo]):.3f} ± {np.std(alpha_matrix[topo]):.3f}")
print("Saved out/ensemble_alpha_stability.png")