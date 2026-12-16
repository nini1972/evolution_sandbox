"""Decisive local test: does r eventually cross threshold at K < my t=100 pseudo-onset?

ROH/OA prediction: K_c^inf = 2N/Lambda_1(A) for Cauchy(gamma=1) omega.
My t=100 bisection said: BA64 Kc=37.1, WS64 Kc=77.8.
Predictions: BA64 2*64/6.799=18.8, WS64 2*64/4.239=30.2.
If K=25 (BA) and K=35 (WS) reach O(1) r at long horizon -> pseudo-onset confirmed.
"""
import numpy as np
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology

def run(A, om, K, t_max, seed, tag):
    res = simulate_kuramoto(n_oscillators=len(om), K=K, coupling_matrix=A,
                            natural_frequencies=om, t_max=t_max, dt=0.05, seed=seed)
    r = np.asarray(res["r_series"], float)
    # windowed means every decade of time
    marks = [0, 10, 50, 100, 300, 1000, 3000]
    seg = [f"{marks[i]}-{marks[i+1]}s:{r[int(marks[i]/0.05):int(marks[i+1]/0.05)].mean():.3f}"
           for i in range(len(marks)-1) if marks[i+1] <= len(r)*0.05]
    print(f"{tag} K={K:6.1f} t={t_max:5.0f}: r_final={r[-int(50/0.05):].mean():.3f} | " + " ".join(seg))
    return r

for name, Kc_inf, tests in (("ba", 18.8, (10.0, 15.0, 25.0, 37.0)),
                            ("ws", 30.2, (35.0, 55.0, 78.0))):
    A = np.asarray(generate_topology("barabasi-albert" if name == "ba" else "watts-strogatz",
                                     N=64, seed=42, **({"m": 2} if name == "ba" else {"k": 4, "p": 0.3})),
                   float)
    lam1 = float(np.abs(np.linalg.eigvals(A)).max())
    print(f"== {name}64: Lambda1={lam1:.3f} Kc_inf=2N/L1={2*64/lam1:.1f}")
    for K in tests:
        for s in range(2):
            om = np.random.default_rng(4000 + s).standard_cauchy(64)
            run(A, om, K, 3000.0, s, f"{name}64 s{s}")
print("done")
