import numpy as np, networkx as nx
rng = np.random.default_rng(3)
N = 80
G = nx.watts_strogatz_graph(N, 6, 0.1, seed=3)
A = nx.to_numpy_array(G)
deg = A.sum(1)
w = rng.standard_normal(N)  # natural freqs
def run(K, T, dt=0.05, theta0=None):
    th = rng.uniform(0, 2*np.pi, N) if theta0 is None else theta0.copy()
    n = int(T/dt); rs = []
    for k in range(n):
        z = np.exp(1j*th)
        # Kuramoto: dθ/dt = w + K/N * sum_j A_ij sin(θ_j-θ_i)
        coupling = (A @ np.sin(th)) * np.cos(th) - (A @ np.cos(th)) * np.sin(th)
        th = th + dt*(w + (K/N)*coupling*1.0)
        if k > n//2: rs.append(abs(np.mean(np.exp(1j*th))))
    return np.mean(rs), np.std(rs)
Ks = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
for T in [20, 80, 200]:
    out = []
    for K in Ks:
        m, s = run(K, T)
        out.append(f"K={K}:{m:.3f}")
    print(f"T={T:4}: " + "  ".join(out))
