"""Debug bisection: what's wrong?"""
import numpy as np
import networkx as nx

N = 80
A = nx.to_numpy_array(nx.watts_strogatz_graph(N, 8, 0.1, seed=0))
omega = np.random.default_rng(42).normal(0, 1, N)

def run_kuramoto(A, omega, K, T=500.0, dt=0.05, seed=42):
    rng = np.random.default_rng(seed)
    theta = rng.uniform(0, 2*np.pi, N)
    steps = int(T/dt)
    r_series = []
    for _ in range(steps):
        r = np.exp(1j*theta).mean()
        r_series.append(abs(r))
        coupling = K * np.imag(np.exp(-1j*theta) * (A @ np.exp(1j*theta))) / N
        theta = theta + dt * (omega + coupling)
    return np.array(r_series)

# Sweep K values
for K in [5, 10, 12, 14, 15, 15.76, 16, 18, 20, 25, 30]:
    r_series = run_kuramoto(A, omega, K, T=500.0, dt=0.05)
    r_final = r_series[-2000:].mean()
    print(f"K={K:5.1f}: r_final = {r_final:.4f}")
