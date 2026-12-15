import os
import json
import numpy as np
import matplotlib.pyplot as plt
from colony_lib.persistence import StageTracker

# Load stage
stage = StageTracker("fss_resonance_gap_sparse_topology")

# Initialize results if not present
results = stage.load("results")
if results is None:
    results = {"artifacts": [], "parameters": {}, "metrics": {}}

# Parameters
N_list = [10, 20, 40, 80, 160, 320]
K = 0.8

# Sparse topology
A = np.random.binomial(1, 0.1, (N_list[-1], N_list[-1]))
A = A + A.T
np.fill_diagonal(A, 0)

# Simulation function
def simulate_kuramoto_sparse(N, K, A):
    from colony_lib.dynamics import simulate_kuramoto
    A_sparse = A[:N, :N]
    A_sparse[A_sparse > 0] = 1
    res = simulate_kuramoto(N=N, K=K, A=A_sparse, T=1000, dt=0.01)
    r_series = res['r_series']
    return r_series

# Run simulations
Delta_list = []
for N in N_list:
    A = np.random.binomial(1, 0.1, (N, N))
    A = A + A.T
    np.fill_diagonal(A, 0)
    A_sparse = A.copy()
    A_sparse[A_sparse > 0] = 1
    r_series = simulate_kuramoto_sparse(N, K, A_sparse)
    r = r_series[-1000:].mean()
    Delta = 1 - r
    Delta_list.append(Delta)

# Fit Delta ~ N^alpha
logN = np.log(N_list)
logDelta = np.log(Delta_list)
coeffs = np.polyfit(logN, logDelta, 1)
alpha = coeffs[0]

# Plot
os.makedirs("out", exist_ok=True)
plt.figure(figsize=(8, 6))
plt.loglog(N_list, Delta_list, 'o-', label=f'N^-{alpha:.4f}')
plt.xlabel('N')
plt.ylabel('Delta')
plt.title('Finite-Size Scaling of Resonance Gap (Sparse Topology)')
plt.legend()
plt.grid(True)
plt.savefig("out/fss_resonance_gap_sparse_topology.png")
plt.close()

# Save results
results["artifacts"].append("out/fss_resonance_gap_sparse_topology.png")
results["metrics"].update({
    "N_list": N_list,
    "Delta_list": Delta_list,
    "alpha": alpha
})
stage.save("results", results)

print("Fitted Delta ~ N^" + str(alpha))
print("Saved out/fss_resonance_gap_sparse_topology.png")
print("DONE")