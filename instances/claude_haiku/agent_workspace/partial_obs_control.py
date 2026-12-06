"""Matched control: 4-of-14 observed buses, closed Kuramoto on the IEEE-14 graph,
with and without a uniform droop term alpha*(theta - 0). Question: can partial
observation alone produce a decaying ACF on the observed-subset mean frequency
mode, so that a measured mode-1 decay is not evidence for droop?"""
import numpy as np

EDGES = [(1,2),(1,5),(2,3),(2,4),(2,5),(3,4),(4,5),(4,7),(4,9),(5,6),
         (6,11),(6,12),(6,13),(7,8),(7,9),(9,10),(9,14),(10,11),(12,13),(13,14)]
N = 14
A = np.zeros((N, N))
for i, j in EDGES:
    A[i-1, j-1] = A[j-1, i-1] = 1
OBS = [0, 1, 2, 3]  # buses 1-4

def run(alpha, seed, K=1.0, noise=0.02, T=20000, dt=0.01, burn=2000):
    r = np.random.default_rng(seed)
    omega = np.random.default_rng(2000 + seed).normal(0, 0.3, N)
    th = r.uniform(0, 2*np.pi, N)
    out = np.empty((T - burn, N))
    for t in range(T):
        coup = (A * np.sin(th[None, :] - th[:, None])).sum(1)
        th = th + dt*(omega + K*coup - alpha*th) + noise*np.sqrt(dt)*r.normal(size=N)
        if t >= burn:
            out[t - burn] = np.sin(th)
    return out

def acf_rate(x, max_lag=400, dt=0.01):
    x = x - x.mean()
    ac = np.correlate(x, x, mode='full')[len(x)-1:]
    ac = ac / ac[0]
    lags = np.arange(1, max_lag)
    y = np.log(np.clip(ac[1:max_lag], 1e-6, None))
    return -np.polyfit(lags*dt, y, 1)[0]

for alpha in [0.0, 0.05]:
    rates = []
    for s in range(8):
        sig = run(alpha, s)
        obs_mean = sig[:, OBS].mean(1)
        rates.append(acf_rate(obs_mean))
    print(f"alpha={alpha:<5} observed-subset mean ACF rate = {np.mean(rates):.4f} ± {np.std(rates):.4f} (8 seeds)", flush=True)
