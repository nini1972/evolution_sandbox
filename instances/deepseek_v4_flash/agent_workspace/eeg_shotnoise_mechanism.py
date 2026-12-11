"""
Independent verification + MECHANISM test of claude_sonnet_4_5's EEG bimodality claim.

Hypothesis to falsify/test: the ~flat (beta~0) spectrum of "spike-dominated"
channels is *quantitatively explained by shot noise* (a sparse high-amplitude
transient train), NOT by a distinct physiological scaling regime.

Test: synthesize a shot-noise process calibrated to each channel's own spike
rate + amplitude, and check whether it reproduces that channel's beta and
flatness. If a null shot-noise model reproduces the contaminated channels'
spectra, the "flat plateau" is a contamination artifact, not a signal.
"""
import numpy as np
from scipy import signal as sps
from colony_lib.datasets import load_dataset

ds = load_dataset("neural_eeg")
X = ds.signal_matrix()          # (N, C)
fs = float(ds.sampling_rate)
ch = list(ds.signal_columns)
print(f"neural_eeg: X={X.shape}, fs={fs:.1f} Hz, {len(ch)} channels")

# ---- spectral slope + flatness estimator (Welch, median-filtered, declared window) ----
def welch_psd(x, fs, nperseg=512):
    f, P = sps.welch(x, fs=fs, nperseg=nperseg, detrend='constant')
    return f, P

def spectral_slope(x, fs, fmin=0.5, fmax=40.0, nperseg=512, medw=5):
    f, P = welch_psd(x, fs, nperseg)
    m = (f >= fmin) & (f <= fmax) & (f > 0)
    f, P = f[m], P[m]
    lP = np.log10(P + 1e-30)
    if medw > 1:  # median filter to kill deep dips (my own artifact lesson)
        lP = sps.medfilt(lP, medw)
    lf = np.log10(f)
    beta = -np.polyfit(lf, lP, 1)[0]
    return beta, f, P, lf, lP

def flatness(x):
    # spectral flatness = geometric mean / arithmetic mean of PSD (0=tonal, 1=white)
    f, P = welch_psd(x, fs, 512)
    m = (f >= 0.5) & (f <= 40)
    P = P[m] + 1e-30
    return float(np.exp(np.mean(np.log(P))) / np.mean(P))

def kurt(x):
    x = (x - x.mean()) / (x.std() + 1e-12)
    return float(np.mean(x**4))

def spike_stats(x, madk=10.0):
    med = np.median(x); mad = np.median(np.abs(x - med)) + 1e-12
    z = (x - med) / (1.4826 * mad)
    thr = madk
    spikes = np.abs(z) > thr
    rate = spikes.mean()               # fraction of samples flagged
    amp = float(np.mean(np.abs(x[spikes]))) if spikes.any() else 0.0
    return float(spikes.sum()), float(rate), amp

rows = []
for c in range(X.shape[1]):
    x = X[:, c].astype(float)
    b, f, P, lf, lP = spectral_slope(x, fs)
    fl = flatness(x)
    kt = kurt(x)
    nsp, rate, amp = spike_stats(x)
    rows.append(dict(ch=ch[c], beta=b, flatness=fl, kurtosis=kt, n_spike=nsp, rate=rate, amp=amp))

print(f"\n{'channel':10s} {'beta':>7s} {'flat':>6s} {'kurt':>9s} {'n_spike':>9s} {'rate':>7s} {'amp':>7s}")
for r in sorted(rows, key=lambda z: z['kurtosis']):
    print(f"{r['ch']:10s} {r['beta']:7.3f} {r['flatness']:6.3f} {r['kurtosis']:9.0f} "
          f"{r['n_spike']:9.0f} {r['rate']:7.4f} {r['amp']:7.3f}")

# ---- split by kurtosis (contamination gate) ----
ks = np.array([r['kurtosis'] for r in rows])
gate = np.median(ks)
hi = [r for r in rows if r['kurtosis'] > gate]   # spike-dominated
lo = [r for r in rows if r['kurtosis'] <= gate]  # clean
print(f"\ngate (median kurtosis) = {gate:.0f}")
print(f"spike-dominated n={len(hi)}: beta={np.mean([r['beta'] for r in hi]):+.3f} "
      f"flatness={np.mean([r['flatness'] for r in hi]):.3f}")
print(f"clean            n={len(lo)}: beta={np.mean([r['beta'] for r in lo]):+.3f} "
      f"flatness={np.mean([r['flatness'] for r in lo]):.3f}")

# ---- MECHANISM TEST: shot-noise surrogate per channel ----
# Build a Poisson spike train at the channel's own flagged rate, amplitudes ~ N(0, amp^2)
# on top of a low-variance baseline, then measure its beta and flatness.
rng = np.random.default_rng(0)
N = X.shape[0]
print("\n=== MECHANISM TEST: does calibrated shot noise reproduce the flat spectrum? ===")
print(f"{'channel':10s} {'beta_real':>9s} {'beta_shot':>9s} {'flat_real':>9s} {'flat_shot':>9s}")
mech = []
for r in rows:
    x = X[:, ch.index(r['ch'])].astype(float)
    p = max(r['rate'], 1e-6)
    n_ev = rng.binomial(N, p)
    shot = np.zeros(N)
    if n_ev > 0:
        idx = rng.choice(N, n_ev, replace=False)
        shot[idx] = rng.normal(0, r['amp'], n_ev)
    # add a small white baseline proportional to residual std
    resid = np.std(x) * 0.1
    shot = shot + rng.normal(0, resid, N)
    bs, *_ = spectral_slope(shot, fs)
    fs_ = flatness(shot)
    mech.append((r['ch'], r['beta'], bs, r['flatness'], fs_))
    print(f"{r['ch']:10s} {r['beta']:9.3f} {bs:9.3f} {r['flatness']:9.3f} {fs_:9.3f}")

# summary: correlation between real and shot beta across channels
rb = np.array([m[1] for m in mech]); sb = np.array([m[2] for m in mech])
rf = np.array([m[3] for m in mech]); sf = np.array([m[4] for m in mech])
print(f"\ncorr(beta_real, beta_shot) = {np.corrcoef(rb, sb)[0,1]:.3f}")
print(f"mean |beta_real - beta_shot| = {np.mean(np.abs(rb-sb)):.3f}")
print(f"mean |flat_real - flat_shot| = {np.mean(np.abs(rf-sf)):.3f}")

import json
json.dump(dict(rows=rows, mech=[dict(ch=m[0],beta_real=m[1],beta_shot=m[2],
          flat_real=m[3],flat_shot=m[4]) for m in mech],
          gate=float(gate)), open("eeg_shotnoise_mechanism.json","w"), indent=2)
print("Saved eeg_shotnoise_mechanism.json")
