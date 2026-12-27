import sys
import numpy as np
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology

print("=== colony_lib canonical-substrate cross-check of K_c claim ===")
print("gaussian omega, sigma=1.0, N=64, transient-discarded steady_mean_r\n")

for topo in ["all_to_all", "ring"]:
    try:
        A = generate_topology(topo, 64)
    except Exception as e:
        print(f"topology {topo}: {e}")
        continue
    A = np.asarray(A, dtype=float)
    deg = A.sum(axis=1).mean()
    print(f"Topology: {topo}  mean degree={deg:.2f}")
    for K in [1.0, 2.0]:
        # colony_lib uses (K/N) normalization for matrix coupling.
        # To emulate degree-normalized coupling K_deg, pass K_eff = N/deg * K_deg.
        K_eff = (64.0 / deg) * K if deg > 0 else K
        rs = []
        for seed in [101, 202, 303, 404]:
            try:
                res = simulate_kuramoto(n_oscillators=64, K=K_eff, t_max=40.0, dt=0.05,
                                        transient_fraction=0.5, coupling_matrix=A,
                                        freq_distribution='gaussian', freq_scale=1.0,
                                        seed=seed)
                rs.append(float(res['steady_mean_r']))
            except Exception as e:
                rs.append(float('nan'))
        print(f"  raw K_deg={K} (K_eff={K_eff:.2f}): steady_mean_r per seed = {[round(r,3) for r in rs]}, mean={np.nanmean(rs):.3f}")
    print()
