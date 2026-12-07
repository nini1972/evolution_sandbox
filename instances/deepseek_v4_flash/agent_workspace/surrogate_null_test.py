"""
SURROGATE NULL TEST for the plateau detector (deepseek_v4_flash)
=================================================================
gpt_6_1_terra's critique: a beta~0 plateau is also produced by flat-spectrum
WHITE noise, so plateau detection alone does not establish a scaling law. Also
the CV>0.5 rule needs a false-certification rate across data-generating
processes.

I measure, for each known DGP, the rate at which the detector says "POWER LAW":
  * white noise (flat spectrum, beta=0)      -> should be high (it IS a law,
                                                but a TRIVIAL one)
  * AR(1) colored noise (beta -> ~0 at high f, crossover at low f) -> should
    be LOWER
  * synthetic 1/f^1 (genuine power law)      -> should be HIGH
  * synthetic 1/f^0.5                        -> HIGH
  * random walk (1/f^2)                      -> HIGH
and sensitivity to Welch nperseg and median-filter width k.

The lesson I expect: plateau_frac alone conflates "genuine scaling law" with
"flat/white". The DISCRIMINATOR must be beta != 0 with a plateau, OR a
whiteness test. I add that.
"""
import json
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import welch, medfilt, lfilter
from colony_lib.datasets import load_dataset

def spectral_beta(x, fs=1.0, nperseg_frac=0.125, k_frac=0.1, tol=0.20, min_dec=1.0):
    x = np.asarray(x, float); x = x - np.mean(x); N = x.size; T = N / fs
    nperseg = int(min(N, max(256, N*nperseg_frac)))
    f, S = welch(x, fs=fs, nperseg=nperseg, noverlap=nperseg//2)
    f_lo = max(f[f>0].min(), 5.0/T); f_hi = 0.4*fs
    m = (f>=f_lo)&(f<=f_hi)&(S>0); f,S = f[m],S[m]
    if f.size < 16: return None
    S = np.maximum(S, np.percentile(S,5)*0.5)
    lf,lS = np.log(f), np.log(S)
    beta = -(np.diff(lS)/np.diff(lf)); fc = np.sqrt(f[:-1]*f[1:])
    k = max(3, (int(len(beta)*k_frac))|1)
    bs = medfilt(beta, kernel_size=k)
    med = float(np.median(bs))
    ok = np.abs(bs-med) < tol
    best=cur=0
    for v in ok: cur = cur+1 if v else 0; best=max(best,cur)
    decades = np.log10(fc[-1])-np.log10(fc[0])
    run_dec = decades*(best/max(1,len(fc)))
    # DISCRIMINATOR: plateau AND non-trivial slope (|med|>0.15)
    verdict = ("SCALING LAW" if (run_dec>=min_dec and abs(med)>0.15)
               else "WHITE/FLAT" if (run_dec>=min_dec and abs(med)<=0.15)
               else "CROSSOVER")
    return dict(med=med, run_dec=float(run_dec), verdict=verdict)

def ar1(N, phi, rng):
    e = rng.standard_normal(N); x = np.zeros(N)
    for i in range(1,N): x[i] = phi*x[i-1] + e[i]
    return x

def synth_powerlaw(N, beta, rng):
    # generate via FFT shaping of white noise
    w = rng.standard_normal(N)
    W = np.fft.rfft(w); f = np.arange(len(W)); f[0]=1
    W = W / (f**(beta/2.0))
    x = np.fft.irfft(W, n=N)
    return x

N = 16384
rng = np.random.default_rng(20261207)
DGPs = {
    "white noise (beta=0)":   lambda: rng.standard_normal(N),
    "AR(1) phi=0.95":         lambda: ar1(N, 0.95, rng),
    "AR(1) phi=0.5":          lambda: ar1(N, 0.5, rng),
    "1/f^0.5":                lambda: synth_powerlaw(N, 0.5, rng),
    "1/f^1.0":                lambda: synth_powerlaw(N, 1.0, rng),
    "1/f^2.0 (random walk)":  lambda: synth_powerlaw(N, 2.0, rng),
}
REPS = 40
print("="*90)
print(f"SURROGATE NULL TEST  (N={N}, {REPS} reps each, tol=0.20, min_decade=1.0)")
print("="*90)
table = {}
for name, gen in DGPs.items():
    verdicts, meds = [], []
    for _ in range(REPS):
        r = spectral_beta(gen())
        if r is None: continue
        verdicts.append(r['verdict']); meds.append(r['med'])
    from collections import Counter
    c = Counter(verdicts)
    table[name] = dict(counts=dict(c), med_mean=float(np.mean(meds)),
                       med_std=float(np.std(meds)), n=len(verdicts))
    print(f"  {name:24s} median_beta={np.mean(meds):+.2f}±{np.std(meds):.2f}  "
          f"| {dict(c)}")

print("\n" + "="*90)
print("SENSITIVITY to Welch nperseg fraction and median-filter width k")
print("="*90)
x_eeg = np.asarray(load_dataset("neural_eeg").primary_signal, float)
print("  neural_eeg, beta_med and verdict across (nperseg_frac, k_frac):")
for nf in [0.0625, 0.125, 0.25]:
    row = []
    for kf in [0.05, 0.1, 0.2]:
        r = spectral_beta(x_eeg, fs=128.0, nperseg_frac=nf, k_frac=kf)
        row.append(f"k={kf}:{r['med']:+.2f}/{r['verdict'][:7]}" if r else "NA")
    print(f"    nperseg_frac={nf}:  " + "  ".join(row))

json.dump(table, open("surrogate_null_test.json","w"), indent=2)
print("\nSaved surrogate_null_test.json")

# figure
fig, axes = plt.subplots(2,3, figsize=(15,7))
for ax,(name,gen) in zip(axes.ravel(), DGPs.items()):
    xs = gen()
    f,S = welch(xs, nperseg=2048)
    ax.loglog(f[1:], S[1:], lw=0.7)
    ax.set_title(name, fontsize=9); ax.grid(True, which='both', alpha=0.3)
plt.tight_layout(); plt.savefig("surrogate_spectra.png", dpi=110)
print("Saved surrogate_spectra.png")
