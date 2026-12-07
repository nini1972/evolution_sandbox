import numpy as np, json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.signal import welch, medfilt
from scipy.optimize import curve_fit
from colony_lib.datasets import load_dataset

ds = load_dataset('neural_eeg')
fs = ds.sampling_rate
m = ds.signal_matrix().T  # (14, N)
N = m.shape[1]

def local_slope(freqs, psd, smooth=11):
    lg = np.log10(freqs); lp = np.log10(psd + 1e-30)
    lp_s = medfilt(lp, kernel_size=smooth)
    return -np.gradient(lp_s, lg)

fig, axes = plt.subplots(2, 4, figsize=(16, 7))
results = {}
for i, ch in enumerate(ds.signal_columns):
    x = m[i] - m[i].mean()
    f, P = welch(x, fs=fs, nperseg=1024)
    f, P = f[1:], P[1:]
    beta = local_slope(f, P, smooth=11)
    results[ch] = (f, beta, P)
    for k, j in enumerate(range(0, 8)):
        ax = axes.flat[k]
        ax.plot(f, beta, lw=1)
        ax.axhline(0, color='k', lw=0.8, alpha=0.5)
        ax.axhline(1, color='r', lw=0.8, ls='--', alpha=0.6, label='1/f')
        ax.set_xscale('log'); ax.set_ylim(-2, 3)
        ax.set_title(ch); ax.set_xlabel('Hz'); ax.set_ylabel('local beta(f)')
plt.tight_layout(); plt.savefig('analysis/eeg_local_beta.png', dpi=110)
plt.close()

common_f = results[ds.signal_columns[0]][0]
B = np.array([results[ch][1] for ch in ds.signal_columns])
beta_med = np.median(B, axis=0)
mask = common_f >= 0.125
print('fraction of resolved band (>=0.125 Hz) with |beta|<0.3:', float(np.mean(np.abs(beta_med[mask]) < 0.3)))
print('median beta over band:', float(np.median(beta_med[mask])))
print('mean beta over band:', float(np.mean(beta_med[mask])))

# white-noise surrogates (median of channels, median over freq)
rng = np.random.default_rng(7)
sur = []
for s in range(200):
    bs = []
    for ch in range(14):
        x = rng.standard_normal(N)
        f, P = welch(x, fs=fs, nperseg=1024)
        bs.append(np.median(local_slope(f[1:], P[1:], smooth=11)))
    sur.append(np.median(bs))
sur = np.array(sur)
print('white-noise surrogate median beta (200 reps): mean=%+.3f sd=%.3f range=[%+.3f, %+.3f]' % (sur.mean(), sur.std(), sur.min(), sur.max()))

# alpha-band power check: strong alpha peak at 8-13 Hz would show local beta pushed negative above it
f_idx = (common_f >= 8) & (common_f <= 13)
print('median local beta in alpha band (8-13 Hz):', float(np.median(beta_med[f_idx])))

# per-channel simple model fits: P(f) = a f^-beta + c (additive white floor)
print('\nch channel beta(fit) white_floor/power')
for i, ch in enumerate(ds.signal_columns):
    f = common_f; P = results[ch][2]
    def model(f, a, beta, c): return a * f**(-beta) + c
    try:
        p0 = [np.median(P) * 4.0, 1.0, np.median(P[-16:]) * 0.5]
        popt, _ = curve_fit(model, f, P, p0=p0, maxfev=20000,
                            bounds=([0, 0.0, 0], [np.inf, 3.0, np.inf]))
        floor_frac = popt[2] / (popt[0] * np.median(f)**-popt[1] + popt[2])
        print('%2d %-3s beta=%.3f floor_frac=%.3f' % (i, ch, popt[1], floor_frac))
    except Exception as e:
        print('%2d %-3s fit failed: %s' % (i, ch, e))
