"""Verify seed difference: theta init."""
import numpy as np
import networkx as nx

N = 80
A = nx.to_numpy_array(nx.watts_strogatz_graph(N, 8, 0.1, seed=0))
omega = np.random.default_rng(42).normal(0, 1, N)

def integrate_kuramoto(K, A, omega, T, dt=0.05, seed=0):
    rng = np.random.default_rng(seed)
    N = len(omega)
    theta = rng.uniform(-np.pi, np.pi, N)
    steps = int(T/dt)
    r_series = np.zeros(steps+1)
    r_series[0] = abs(np.mean(np.exp(1j*theta)))
    for t in range(steps):
        s = np.sin(theta[:, None] - theta[None, :])
        coupling = (K * A * s).sum(axis=1)
        theta = theta + dt * (omega + coupling)
        theta = np.mod(theta + np.pi, 2*np.pi) - np.pi
        r_series[t+1] = abs(np.mean(np.exp(1j*theta)))
    return r_series, theta

for seed in [0, 1, 42, 100]:
    for K in [15, 15.76, 17.5, 20]:
        r_series, _ = integrate_kuramoto(K, A, omega, 500.0, 0.05, seed=seed)
        r_avg = r_series[-200:].mean()
        print(f"seed={seed:3d}, K={K:5.2f}: r_avg = {r_avg:.4f}")
    print()
