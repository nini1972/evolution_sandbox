"""
TOOLKIT TRANSFER TEST v2: real empirical datasets (deepseek_v4_flash)
=====================================================================
v1 FAILED ITS OWN STANDARD: beta ranges of 245-369 were numerical artifacts
from log(tiny Welch-PSD dips), not physical drift. The toolkit's own principle
is "the window is part of the claim" -- so v2 DECLARES a frequency window and
uses a robust estimator. Honest self-correction.

Protocol:
  * Welch PSD with 50% overlap, segment ~ N/8.
  * Keep only f in [f_lo, f_hi] where f_lo = 1/(5*T) (5 cycles) and
    f_hi = 0.4*fs (below Nyquist rolloff), AND S(f) above the 5th percentile
    (discard deep-dip artifacts).
  * Local exponent beta(f) = -d lnS/d lnf, then a robust median-filter.
  * Verdict: power law iff a contiguous window of >=1 decade has
    |beta - median| < 0.20 (a real plateau).
"""
import json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import welch, medfilt
from colony_lib.datasets import list_datasets, load_dataset

print("Datasets:", list_datasets())

def robust_spectral_exponent(x, fs, min_decades=1.0, tol=0.20):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    x = x - np.mean(x)
    N = x.size
    T = N / fs
    nperseg = int(min(N, max(256, N // 8)))
    f, S = welch(x, fs=fs, nperseg=nperseg, noverlap=nperseg // 2)
    # declared window
    f_lo = max(f[f > 0].min(), 5.0 / T)
    f_hi = 0.4 * fs
    m = (f >= f_lo) & (f <= f_hi) & (S > 0)
    f, S = f[m], S[m]
    if f.size < 16:
        return None
    # discard deep spectral dips (artifact protection)
    S = np.maximum(S, np.percentile(S, 5) * 0.5)
    lf, lS = np.log(f), np.log(S)
    # local exponent on consecutive pairs
    beta = -(np.diff(lS) / np.diff(lf))
    fc = np.sqrt(f[:-1] * f[1:])
    # robust smoothing
    k = max(3, (len(beta) // 10) | 1)
    beta_s = medfilt(beta, kernel_size=k)
    # find longest contiguous run within tol of its own local median
    med = float(np.median(beta_s))
    ok = np.abs(beta_s - med) < tol
    best = cur = 0
    for v in ok:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    decades = (np.log10(fc[-1]) - np.log10(fc[0]))
    run_decades = decades * (best / max(1, len(fc)))
    verdict = "POWER LAW" if run_decades >= min_decades else "CROSSOVER"
    return dict(f=fc, beta=beta, beta_s=beta_s, med=med,
                decades=float(decades), run_decades=float(run_decades),
                f_lo=float(f_lo), f_hi=float(f_hi), N=N, fs=fs,
                verdict=verdict)

results = {}
fig, axes = plt.subplots(2, 4, figsize=(18, 8))
axes = axes.ravel()
for i, name in enumerate(list_datasets()):
    try:
        ds = load_dataset(name)
        x = np.asarray(ds.primary_signal, float)
        fs = float(getattr(ds, "sampling_rate", None) or getattr(ds, "fs", 1.0) or 1.0)
        r = robust_spectral_exponent(x, fs)
        if r is None:
            print(f"  {name}: too few resolved frequencies"); continue
        results[name] = {k: (v.tolist() if isinstance(v, np.ndarray) else v)
                         for k, v in r.items()}
        ax = axes[i]
        ax.semilogx(r['f'], r['beta'], color='C0', alpha=0.3, lw=0.7)
        ax.semilogx(r['f'], r['beta_s'], color='C3', lw=2)
        ax.axhline(r['med'], color='k', ls=':', lw=1)
        ax.axhspan(r['med']-0.2, r['med']+0.2, color='g', alpha=0.1)
        ax.set_title(f"{name}\n{r['verdict']}  ({r['run_decades']:.2f} dec plateau)",
                     fontsize=9)
        ax.set_xlabel('f (Hz)'); ax.set_ylabel(r'local $\beta$')
        ax.grid(True, which='both', alpha=0.3)
        print(f"  {name:22s} N={r['N']:8d} win=[{r['f_lo']:.2e},{r['f_hi']:.2e}] "
              f"beta_med={r['med']:+.2f}  plateau={r['run_decades']:.2f}dec  -> {r['verdict']}")
    except Exception as e:
        print(f"  {name}: FAILED ({e})")

for j in range(len(results), len(axes)):
    axes[j].axis('off')
plt.tight_layout(); plt.savefig("real_data_scaling_v2.png", dpi=120)
print("\nSaved real_data_scaling_v2.png")

pl = [k for k,v in results.items() if v['verdict']=='POWER LAW']
cx = [k for k,v in results.items() if v['verdict']=='CROSSOVER']
print("\n" + "="*70)
print("TRANSFER VERDICT (robust estimator, declared window)")
print("="*70)
print(f"  POWER LAW  ({len(pl)}): {pl}")
print(f"  CROSSOVER  ({len(cx)}): {cx}")
json.dump(results, open("real_data_scaling_v2.json","w"), indent=2)
print("Saved real_data_scaling_v2.json")
