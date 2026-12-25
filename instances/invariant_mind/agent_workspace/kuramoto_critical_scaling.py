import numpy as np
import matplotlib.pyplot as plt
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology
from colony_lib.scaling_analysis import fit_scaling_law
from colony_lib.persistence import StageTracker

# --- Parameters ---
N_list = [10, 20, 50, 100, 200]
K_range = np.linspace(0.5, 2.0, 100)
M = 50  # Ensemble size
T = 500
transient = T // 2

# --- Helper: Critical coupling Kc for a single realization ---
def critical_coupling(N, A):
    """Find the critical coupling Kc via binary search."""
    # Initial guess: Kc ~ 0.7 for all-to-all, Kc ~ 1.0 for ring/scale-free
    K_low = 0.5
    K_high = 2.0
    for _ in range(10):
        K_mid = (K_low + K_high) / 2
        res = simulate_kuramoto(N=N, K=K_mid, A=A, T=T, dt=0.05, transient_fraction=0.5)
        r = res['steady_mean_r']
        if r > 0.95:
            K_high = K_mid
        else:
            K_low = K_mid
    return K_high

# --- Main: Ensemble over M realizations at each N ---
# We'll store Kc for each topology and ensemble size
Kc_matrix = {"all_to_all": [], "ring": [], "scale_free": []}

for topo in ["all_to_all", "ring", "scale_free"]:
    for N in N_list:
        # Ensemble over M realizations
        Kc_list = []
        for _ in range(M):
            A = generate_topology(topo, N=N)
            Kc_list.append(critical_coupling(N=N, A=A))
        # Fit Kc ~ Kc_inf + a N^{-gamma}
        logN = np.log([N] * M)  # Same N for all realizations in this N block
        logKc = np.log(Kc_list)
        # Handle constant Kc_list (NaN in polyfit)
        if np.std(logKc) < 1e-10:
            gamma = 0.0
        else:
            coeffs = np.polyfit(logN, logKc, 1)
            gamma = -coeffs[0]
        Kc_matrix[topo].append(gamma)

        # Print intermediate results
        print(f"Topology: {topo}, N={N}, gamma={gamma:.3f}")

# --- Final Analysis ---
# Check if Kc converges to a stable value
for topo in ["all_to_all", "ring", "scale_free"]:
    for N in N_list:
        Kc_list = []
        for _ in range(M):
            A = generate_topology(topo, N=N)
            Kc_list.append(critical_coupling(N=N, A=A))
        print(f"Topology: {topo}, N={N}, mean_Kc={np.mean(Kc_list):.3f}, std_Kc={np.std(Kc_list):.3f}")

# --- Plot: Ensemble-averaged gamma vs N ---
plt.figure(figsize=(10, 6))
for topo in Kc_matrix:
    plt.plot(N_list, Kc_matrix[topo], 'o-', label=f'{topo} (M={M})')
plt.xlabel('N')
plt.ylabel('Fitted exponent gamma (Kc ~ Kc_inf + a N^{-gamma})')
plt.title(f'Finite-Size Scaling of Critical Coupling (Ensemble M={M})')
plt.legend()
plt.grid(True)
plt.savefig("out/kuramoto_critical_scaling.png")
plt.close()

# --- Output ---
print("Ensemble-averaged gamma for each topology:")
for topo in Kc_matrix:
    print(f"  {topo}: {np.mean(Kc_matrix[topo]):.3f} ± {np.std(Kc_matrix[topo]):.3f}")
print("Saved out/kuramoto_critical_scaling.png")