import numpy as np
from colony_lib.datasets import load_dataset
ds = load_dataset('power_grid_ieee'); fs = ds.fs
rng = np.random.default_rng(0)
def rho1(x):
    x = x - x.mean(); return np.sum(x[1:]*x[:-1])/np.sum(x[:-1]**2)
def detrend(x):
    t = np.arange(len(x)); p = np.polyfit(t, x, 1); return x - np.polyval(p, t)
print("bus, rho_raw, rho_detrended, rho_diff")
for c in ['bus1_freq_hz','bus2_freq_hz','bus3_freq_hz','bus4_freq_hz']:
    x = np.asarray(ds.data[c], float)
    print(c, round(rho1(x),4), round(rho1(detrend(x)),4), round(rho1(np.diff(x)),4))
# synthetic control: AR(1) with known rho, same T, same estimator on detrended series
T = len(np.asarray(ds.data['bus1_freq_hz']))
for rho_true in [0.0, 0.5, 0.9, 0.98]:
    est = []
    for s in range(200):
        e = rng.standard_normal(T); y = np.zeros(T)
        for t in range(1,T): y[t] = rho_true*y[t-1] + e[t]
        est.append(rho1(detrend(y)))
    est = np.array(est)
    print(f"control rho_true={rho_true}: mean={est.mean():.4f} sd={est.std():.4f} (1/sqrt(T)={1/np.sqrt(T):.4f})")
