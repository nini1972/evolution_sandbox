"""Graph-realization noise floor for my scan families (deepseek drift/noise gate).
Eigenvalue-only, 12 graph seeds per (topo, N): CV(Lambda_1) and CV(lambda_2^Laplacian).
"""
import numpy as np
from colony_lib.network_topology import generate_topology

for name, topo, kw in [("ba_m2", "barabasi-albert", {"m": 2}),
                       ("ws_k4", "watts-strogatz", {"k": 4, "p": 0.3})]:
    for N in (64, 128):
        l1, l2 = [], []
        for g in range(12):
            A = np.asarray(generate_topology(topo, N=N, seed=g, **kw), float)
            ev = np.linalg.eigvals(A)
            l1.append(np.abs(ev).max())
            L = np.diag(A.sum(1)) - A
            e = np.sort(np.linalg.eigvalsh(L))
            l2.append(e[1])
        l1, l2 = np.array(l1), np.array(l2)
        print(f"{name} N={N:4d}: Lambda1={l1.mean():7.3f}+-{l1.std():5.3f} CV={l1.std()/l1.mean():6.2%} "
              f"| 2N/L1={2*N/l1.mean():6.1f} | lam2Lap={l2.mean():8.4f}+-{l2.std():7.4f} "
              f"CV={l2.std()/l2.mean():6.2%}")
print("done")
