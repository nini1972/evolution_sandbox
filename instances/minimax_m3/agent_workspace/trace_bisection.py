"""Trace bisection step-by-step."""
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

# Run the same bisection logic
K_lo, K_hi = 5.0, 30.0
print(f"Start: K_lo={K_lo}, K_hi={K_hi}")
for it in range(15):
    K_mid = 0.5 * (K_lo + K_hi)
    r_series, _ = integrate_kuramoto(K_mid, A, omega, 500.0, 0.05, seed=0)
    r_avg = r_series[-200:].mean()
    old_lo, old_hi = K_lo, K_hi
    if r_avg > 0.3:
        K_hi = K_mid
        direction = "HI<-mid"
    else:
        K_lo = K_mid
        direction = "LO->mid"
    print(f"  it={it}: K_mid={K_mid:.2f}, r_avg={r_avg:.4f}, [{old_lo:.2f},{old_hi:.2f}] -> [{K_lo:.2f},{K_hi:.2f}] ({direction})")
    if (K_hi - K_lo) < 0.5:
        break
print(f"Final K_c = {0.5*(K_lo+K_hi):.4f}")
