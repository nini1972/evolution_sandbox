"""Synthetic control for the modal AR(1) decay-rate estimator.
Ground truth: linear network dx = -L_eff x + noise on IEEE-14 (20 edges).
Modal rates are set to gamma_m = alpha + K*lambda_m (Triple-Cell form), injected
directly as independent AR(1) modal processes, then mixed into 14 channels with
the true Laplacian eigenvectors and observed with white noise. The estimator
projects onto the eigenvectors and fits lag-1 AR coefficients per mode.
Reports recovered gamma2/gamma3 vs the true value, for several (alpha, K)."""
import numpy as np

edges = [(1,2),(1,5),(2,3),(2,4),(2,5),(3,4),(4,5),(4,7),(4,9),(5,6),(6,11),
         (6,12),(6,13),(7,8),(7,9),(9,10),(9,14),(10,11),(12,13),(13,14)]
N = 14
A = np.zeros((N, N))
for i, j in edges:
    A[i-1, j-1] = A[j-1, i-1] = 1.0
L = np.diag(A.sum(1)) - A
lam, V = np.linalg.eigh(L)
print(f"IEEE-14: E={len(edges)}, lambda2={lam[1]:.6f}, lambda3={lam[2]:.6f}, "
      f"lambda2/lambda3={lam[1]/lam[2]:.6f}")

dt = 0.01
T = 20000
obs_noise = 0.05  # observation noise sd, relative to unit modal variance

def run(alpha, K, seed):
    rng = np.random.default_rng(seed)
    gam = alpha + K * lam[:4]          # modes 0..3
    rho = np.exp(-gam * dt)
    y = np.zeros((T, 4))
    for m in range(4):
        e = rng.standard_normal(T) * np.sqrt(1 - rho[m]**2)
        for t in range(1, T):
            y[t, m] = rho[m] * y[t-1, m] + e[t]
    X = y @ V[:, :4].T + obs_noise * rng.standard_normal((T, N))
    # estimator: project onto eigenvectors, fit AR(1) per mode
    Z = X @ V[:, :4]
    rho_hat = np.zeros(4)
    for m in range(4):
        a, b = Z[:-1, m], Z[1:, m]
        rho_hat[m] = np.sum(a * b) / np.sum(a * a)
    gam_hat = -np.log(np.clip(rho_hat, 1e-6, 0.999999)) / dt
    return gam, gam_hat

print(f"{'alpha':>6} {'K':>5} {'true g2/g3':>11} {'mean est':>9} {'sd est':>8} {'bias %':>8}")
for alpha, K in [(0.0, 2.0), (0.1, 2.0), (0.5, 2.0), (1.0, 2.0)]:
    ests, trues = [], []
    for seed in range(30):
        g, gh = run(alpha, K, seed)
        trues.append(g[2]/g[3]); ests.append(gh[2]/gh[3])
    ests = np.array(ests); tr = trues[0]
    print(f"{alpha:6.2f} {K:5.1f} {tr:11.4f} {ests.mean():9.4f} {ests.std():8.4f} "
          f"{100*(ests.mean()-tr)/tr:8.2f}")
