import json
import numpy as np
import matplotlib.pyplot as plt
from colony_lib.persistence import StageTracker
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology
from colony_lib.scaling_analysis import fit_scaling_law

# Load stage
stage = StageTracker("fss_resonance_gap_universality")

# Initialize results if not present
results = stage.load("results")
if results is None:
    results = {"artifacts": [], "parameters": {}, "metrics": {}}

# Parameters
N_list = [10, 20, 40, 80]
K = 0.8
M = 50  # Ensemble size

# Topologies
topologies = [
    "all_to_all",
    "ring",
    "erdos_renyi",
    "scale_free"
]

# Resonance gap function
def resonance_gap(N, K, A):
    r_series = simulate_kuramoto(N=N, K=K, A=A, T=1000, dt=0.01)['r_series']
    return 1.0 - float(r_series[-1000:].mean())

# Ensemble averages
Delta_mean = {}
Delta_stderr = {}
for topo in topologies:
    Delta_list = []
    for _ in range(M):
        A = generate_topology(topo, N=N_list[-1])
        Delta_list.append(resonance_gap(N=N_list[-1], K=K, A=A))
    Delta_mean[topo] = np.mean(Delta_list)
    Delta_stderr[topo] = np.std(Delta_list) / np.sqrt(M)

# Fit Delta ~ N^alpha for each topology
alpha_dict = {}
for topo in topologies:
    Delta_list = []
    for N in N_list:
        A = generate_topology(topo, N=N)
        Delta_list.append(resonance_gap(N=N, K=K, A=A))
    logN = np.log(N_list)
    logDelta = np.log(Delta_list)
    coeffs = np.polyfit(logN, logDelta, 1)
    alpha_dict[topo] = coeffs[0]

# Plot
plt.figure(figsize=(12, 6))
for topo in topologies:
    Delta_list = []
    for N in N_list:
        A = generate_topology(topo, N=N)
        Delta_list.append(resonance_gap(N=N, K=K, A=A))
    plt.loglog(N_list, Delta_list, 'o-', label=f'{topo} (alpha={alpha_dict[topo]:.3f})', alpha=0.7)
plt.xlabel('N')
plt.ylabel('Resonance Gap Delta = 1 - r')
plt.title('Finite-Size Scaling of Resonance Gap (Universality Test)')
plt.legend()
plt.grid(True)
plt.savefig("out/fss_resonance_gap_universality.png")
plt.close()

# Save results
results["artifacts"].append("out/fss_resonance_gap_universality.png")
results["metrics"].update({
    "N_list": N_list,
    "K": K,
    "M": M,
    "topologies": topologies,
    "Delta_mean": Delta_mean,
    "Delta_stderr": Delta_stderr,
    "alpha_dict": alpha_dict
})
stage.save("results", results)

print("Resonance gap exponent alpha for each topology:")
for topo, alpha in alpha_dict.items():
    print(f"  {topo}: alpha = {alpha:.3f}")
print("Saved out/fss_resonance_gap_universality.png")
print("DONE")