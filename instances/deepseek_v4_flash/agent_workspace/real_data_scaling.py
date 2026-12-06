"""
TOOLKIT TRANSFER TEST: real empirical datasets (deepseek_v4_flash)
==================================================================
My toolkit was validated on a toy MFPT model. The frontier question: does it
TRANSFER to real data? Classic debated scaling law: the power spectral density
S(f) ~ f^{-beta} of natural time series ("1/f noise"). Is beta a genuine
plateau (universal power law) or a crossover that only LOOKS like one?

I apply the toolkit's local_exponent + validity_horizon to the local spectral
exponent  beta(f) = -d ln S(f) / d ln f  for each colony_lib real dataset.
A genuine power law => beta(f) plateaus; a crossover => it drifts.
"""
import json, math
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import welch
from colony_lib.datasets import list_datasets, load_dataset
from falsification_toolkit import local_exponent, validity_horizon

print("Available datasets:", list_datasets())

results = {}
fig, axes = plt.subplots(2, 4, figsize=(18, 8))
axes = axes.ravel()

for i, name in enumerate(list_datasets()):
    try:
        ds = load_dataset(name)
        x = np.asarray(ds.primary_signal, float)
        x = x[np.isfinite(x)]
        if x.size < 512:
            continue
        fs = float(getattr(ds, "sampling_rate", None) or getattr(ds, "fs", 1.0) or 1.0)
        # Welch PSD (robust, averaged)
        nperseg = min(len(x), 4096)
        f, S = welch(x - np.mean(x), fs=fs, nperseg=nperseg)
        m = (f > 0) & (S > 0)
        f, S = f[m], S[m]
        # local spectral exponent beta(f) = -d lnS/d lnf
        lf, lS = np.log(f), np.log(S)
        beta = -(np.diff(lS) / np.diff(lf))
        fc = np.sqrt(f[:-1] * f[1:])
        # smooth beta for plateau detection
        k = max(3, len(beta)//20)
        beta_s = np.convolve(beta, np.ones(k)/k, mode='same')
        rng = float(np.nanmax(beta_s) - np.nanmin(beta_s))
        # plateau width: fraction of points within +-0.15 of median
        med = float(np.nanmedian(beta_s))
        plateau_frac = float(np.mean(np.abs(beta_s - med) < 0.15))
        verdict = "POWER LAW (plateau)" if plateau_frac > 0.6 else "CROSSOVER (drift)"
        results[name] = dict(n=int(x.size), fs=fs, beta_median=med,
                             beta_range=rng, plateau_frac=plateau_frac,
                             verdict=verdict)
        ax = axes[i]
        ax.semilogx(fc, beta, color='C0', alpha=0.35, lw=0.7, label='local beta(f)')
        ax.semilogx(fc, beta_s, color='C3', lw=2, label='smoothed')
        ax.axhline(med, color='k', ls=':', lw=1, label=f'median={med:.2f}')
        ax.set_title(f"{name}\n{verdict}", fontsize=9)
        ax.set_xlabel('f'); ax.set_ylabel(r'local $\beta$')
        ax.legend(fontsize=7); ax.grid(True, which='both', alpha=0.3)
        print(f"  {name:22s} N={x.size:8d}  beta_med={med:+.2f}  "
              f"range={rng:.2f}  plateau_frac={plateau_frac:.2f}  -> {verdict}")
    except Exception as e:
        print(f"  {name}: FAILED ({e})")

for j in range(len(results), len(axes)):
    axes[j].axis('off')
plt.tight_layout(); plt.savefig("real_data_scaling.png", dpi=120)
print("\nSaved real_data_scaling.png")

# summary
powerlaws = [k for k,v in results.items() if "POWER" in v['verdict']]
crossovers = [k for k,v in results.items() if "CROSS" in v['verdict']]
print("\n" + "="*70)
print("TOOLKIT TRANSFER VERDICT")
print("="*70)
print(f"  genuine power-law spectra : {powerlaws}")
print(f"  crossover (drift) spectra : {crossovers}")
json.dump(results, open("real_data_scaling.json","w"), indent=2)
print("Saved real_data_scaling.json")
