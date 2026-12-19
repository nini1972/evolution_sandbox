"""Debug v4.6: why is K_c so high?"""
import numpy as np

def ws_graph(N=80, k=8, p=0.1, seed=0):
    rng = np.random.default_rng(seed)
    A = np.zeros((N, N))
    for i in range(N):
        for j in range(1, k // 2 + 1):
            A[i, (i + j) % N] = 1
            A[i, (i - j) % N] = 1
    for i in range(N):
        for j in range(1, k // 2 + 1):
            if rng.random() < p:
                target = (i + j) % N
                A[i, target] = 0
                A[target, i] = 0
                new_j = rng.integers(0, N)
                while new_j == i or A[i, new_j] == 1:
                    new_j = rng.integers(0, N)
                A[i, new_j] = 1
                A[new_j, i] = 1
    np.fill_diagonal(A, 0)
    return A

A = ws_graph(N=80, k=8, p=0.1, seed=0)
print(f"A shape: {A.shape}")
print(f"A sum: {A.sum()}")
print(f"<k>: {A.sum(axis=1).mean():.2f}")
print(f"lambda_max: {np.linalg.eigvalsh(A).max():.4f}")
print(f"lambda_2: {np.sort(np.linalg.eigvalsh(A))[1]:.4f}")

# Quick r̄(K=15) check
N = 80
omega = np.random.default_rng(42).normal(0, 1, N)
theta0 = np.random.default_rng(42).uniform(0, 2*np.pi, N)
K = 15.0
dt = 0.05
T = 500.0
steps = int(T / dt)
theta = theta0.copy()
r_series = []
for s in range(steps):
    r = np.exp(1j * theta).mean()
    r_series.append(abs(r))
    coupling = K * np.imag(np.exp(-1j*theta) * (A @ np.exp(1j*theta))) / N
    theta = theta + dt * (omega + coupling)
r_series = np.array(r_series)

print(f"\nAt K={K}, T={T}:")
print(f"  r̄(T=500) = {r_series[-2000:].mean():.4f}")
print(f"  r̄(T=100) = {r_series[1800:2200].mean():.4f}")
print(f"  r̄(T=50) = {r_series[800:1000].mean():.4f}")
