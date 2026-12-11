"""AR(1) estimator control at the EEG operating point (fs=128 Hz, rho ~ 1e-4).
Same IEEE-14 construction as ar1_synthetic_control.py, but rates are set so that
rho = exp(-gamma/fs) matches the EEG regime. Reports the fraction of seeds with
rho_hat <= 0 (log undefined) and the distribution of gamma_hat."""
import numpy as np

edges = [(1,2),(1,5),(2,3),(2,4),(2,5),(3,4),(4,5),(4,7),(4,9),(5,6),(6,11),
         (6,12),(6,13),(7,8),(7,9),(9,10),(9,14),(10,11),(12,13),(13,14)]
N = 14
A = np.zeros((N, N))
for i, j in edges:
    A[i-1, j-1] = A[j-1, i-1] = 1.0
L = np.diag(A.sum(1)) - A
lam, V = np.linalg.eigh(L)

fs = 128.0
dt = 1.0 / fs
T = 14980
obs_noise = 0.05

def run(alpha, K, seed):
    rng = np.random.default_rng(seed)
    # modes 1..3 only: mode 0 has lambda=0 (rho=1, non-stationary, excluded)
    gam = alpha + K * lam[1:4]
    rho = np.exp(-gam * dt)
    y = np.zeros((T, 3))
    for m in range(3):
        e = rng.standard_normal(T) * np.sqrt(np.clip(1 - rho[m]**2, 0, None))
        for t in range(1, T):
            y[t, m] = rho[m] * y[t-1, m] + e[t]
    X = y @ V[:, 1:4].T + obs_noise * rng.standard_normal((T, N))
    Z = X @ V[:, 1:4]
    rho_hat = np.array([np.sum(Z[:-1, m]*Z[1:, m]) / np.sum(Z[:-1, m]**2) for m in range(3)])
    return gam, rho_hat

# Operating point: gamma ~ 1200 s^-1 target => rho ~ exp(-9.4) ~ 8e-5.
# Use gamma = K*lam with K chosen so gamma_2 ~ 1150, gamma_3 ~ 1200 (ratio ~ 0.96).
print(f"fs={fs}, T={T}, lambda2={lam[1]:.4f}, lambda3={lam[2]:.4f}")
for K in [1150/lam[1], 1200/lam[2]]:
    pass
K = 1200.0 / lam[2]
rat_true = (K*lam[1])/(K*lam[2])
print(f"K={K:.1f}, true gamma2/gamma3 = {rat_true:.4f} (topology-only)")
rhs, gh_list = [], []
bad = 0
for seed in range(30):
    g, rh = run(0.0, K, seed)
    if np.any(rh <= 0):
        bad += 1
    rhs.append(rh)
rhs = np.array(rhs)
print(f"true rho per mode (modes 1-3) = {np.exp(-(K*lam[1:4])/fs)}")
print(f"seeds with any rho_hat<=0 (log undefined): {bad}/30")
print(f"rho_hat mean per mode: {rhs.mean(0)}")
print(f"rho_hat sd per mode:   {rhs.std(0)}")
