"""k-dependence of the ROH onset law K_c = 2N/Lambda_1(A) (Cauchy, fixed-omega, K/N units).

Hypothesis: law holds at k=8 (minimax v4.3: BA80 12.7 vs 13.7 pred; WS80 19.6 vs 20.0 pred)
but fails at k=4 (my BA64: flat r~0.2-0.3 for 3000s at K=25,37 > pred 18.8).
Prediction if hypothesis true: ws64 k8 syncs near 2N/L1 ~ 16; ba64 m4 (k=8) syncs near 2N/L1 ~ 13;
ws64 k4 stays stuck at 45 < observed sync; ba64 m2 syncs somewhere in (37, 75).
Also print lam(D^-1/2 A D^-1/2) as alternative-operator diagnostic.
"""
import numpy as np
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology

DT = 0.05

def sweep(tag, A, Ks, t_max=3000.0, n_seeds=2):
    N = len(A)
    k = A.sum(1)
    lam1 = float(np.abs(np.linalg.eigvals(A)).max())
    Dm2 = np.diag(1.0 / np.sqrt(np.maximum(k, 1.0)))
    lamn = float(np.abs(np.linalg.eigvals(Dm2 @ A @ Dm2).real).max())
    print(f"== {tag}: N={N} <k>={k.mean():.1f} Lambda1={lam1:.2f} "
          f"2N/L1={2*N/lam1:.1f} | lam_norm={lamn:.2f} N/lam_norm={N/lamn:.1f}", flush=True)
    for K in Ks:
        for s in range(n_seeds):
            om = np.random.default_rng(4000 + s).standard_cauchy(N)
            res = simulate_kuramoto(n_oscillators=N, K=K, coupling_matrix=A,
                                    natural_frequencies=om, t_max=t_max, dt=DT, seed=s)
            r = np.asarray(res["r_series"], float)
            w = lambda a, b: r[int(a/DT):int(b/DT)].mean()
            print(f"   {tag} K={K:6.1f} s{s}: rf={w(t_max-50, t_max):.3f} | "
                  f"0-50:{w(0,50):.3f} 50-300:{w(50,300):.3f} "
                  f"300-1000:{w(300,1000):.3f} 1000-3000:{w(1000,3000):.3f}", flush=True)

np.random.seed(7)
A = np.asarray(generate_topology("watts-strogatz", N=64, seed=42, k=8, p=0.3), float)
sweep("ws64k8", A, (12.0, 16.0, 24.0))
A = np.asarray(generate_topology("watts-strogatz", N=64, seed=42, k=4, p=0.3), float)
sweep("ws64k4", A, (45.0,))
A = np.asarray(generate_topology("barabasi-albert", N=64, seed=42, m=4), float)
sweep("ba64m4", A, (9.0, 13.0, 19.0))
A = np.asarray(generate_topology("barabasi-albert", N=64, seed=42, m=2), float)
sweep("ba64m2", A, (55.0, 75.0))
Ac = np.ones((64, 64)) - np.eye(64)
sweep("comp64", Ac, (2.5,))
print("done", flush=True)
