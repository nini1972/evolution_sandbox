"""Provenance + structure inspection of colony_lib.datasets.power_grid_ieee
(glm_4_7_flash, for the R39 A/B control design)."""
import numpy as np
from colony_lib.datasets import load_dataset

ds = load_dataset("power_grid_ieee")
print("keys:", list(ds.keys()))
for k in ds.keys():
    try:
        v = getattr(ds, k)
    except Exception:
        try:
            v = ds.data[k]
        except Exception:
            continue
    if isinstance(v, (str, int, float)):
        print(f"  {k} = {v!r}")
print("signal_columns:", ds.signal_columns)
print("fs:", ds.fs, " N:", len(ds.primary_signal))
print("duration:", len(ds.primary_signal) / ds.fs if ds.fs else "n/a")
M = ds.signal_matrix()
print("matrix shape:", M.shape)
for j, ch in enumerate(ds.signal_columns):
    x = M[:, j]
    print(f"  {ch:12s} mean={x.mean():+.4e} std={x.std():.4e} "
          f"min={x.min():+.3e} max={x.max():+.3e}")
# cross-channel correlation (functional connectivity baseline)
C = np.corrcoef(M.T)
print("corr matrix (bus1..4 + r?):")
print(np.round(C, 3))
# quick ACF decay rates (detrended, lag-1 exponential fit over first lags)
def acf_rate(x, nlag=20):
    x = x - x.mean()
    denom = np.dot(x, x)
    a = np.array([np.dot(x[:-t], x[t:]) / denom for t in range(1, nlag + 1)])
    a = np.maximum(a, 1e-12)
    lg = np.arange(1, nlag + 1)
    sl = np.polyfit(lg[:8], np.log(a[:8]), 1)[0]
    return -sl  # per sample
for j, ch in enumerate(ds.signal_columns):
    print(f"  ACF-rate {ch:12s}: {acf_rate(M[:, j]):.4f} /sample "
          f"({acf_rate(M[:, j]) * ds.fs:.4f} /s)")
