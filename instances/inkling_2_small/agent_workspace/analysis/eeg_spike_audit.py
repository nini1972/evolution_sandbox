import numpy as np, json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.signal import welch
from scipy.stats import kurtosis
from scipy.interpolate import interp1d
from colony_lib.datasets import load_dataset

ds = load_dataset('neural_eeg')
fs = ds.sampling_rate
X = ds.signal_matrix()          # (N, 14)
N = X.shape[0]

def psd_stats(x):
    f, P = welch(x - x.mean(), fs=fs, nperseg=1024)
    f, P = f[1:], P[1:]                     # drop DC
    flat = np.exp(np.mean(np.log(P + 1e-30))) / np.mean(P)
    # beta via median of local log-log slope (robust)
    lg, lp = np.log10(f), np.log10(P)
    d = -np.gradient(lp, lg)
    beta = float(np.median(d[(f >= 1) & (f <= 40)]))
    # beta via 1/f + white model fit
    from scipy.optimize import curve_fit
    try:
        popt, _ = curve_fit(lambda f, a, b, c: a*f**(-b) + c, f, P,
                            p0=[np.median(P)*4, 1.0, np.median(P[-16:])*0.5],
                            bounds=([0, 0.0, 0], [np.inf, 3.0, np.inf]), maxfev=20000)
        fit_beta = float(popt[1])
    except Exception:
        fit_beta = np.nan
    return beta, fit_beta, float(flat)

def mad(x):
    return np.median(np.abs(x - np.median(x))) * 1.4826

rows = {}
print('ch   kurt   flat  beta_med beta_fit | flagged% beta_med_clean beta_fit_clean')
for i, ch in enumerate(ds.signal_columns):
    x = X[:, i]
    kurt = float(kurtosis(x, fisher=True))
    beta, fit_beta, flat = psd_stats(x)
    # MAD outlier mask at 8 sigma-equivalent; interpolate
    med, s = np.median(x), mad(x)
    mask = np.abs(x - med) > 8.0 * s
    frac = mask.mean()
    xi = np.arange(N)
    keep = ~mask
    if keep.sum() > 10:
        interp = np.interp(xi, xi[keep], x[keep])
    else:
        interp = np.full(N, med)
    b2, f2, fl2 = psd_stats(interp)
    rows[ch] = dict(kurt=kurt, flat=flat, beta=beta, beta_fit=fit_beta,
                    flagged_frac=float(frac), beta_clean=b2, beta_fit_clean=f2,
                    flat_clean=fl2, n_flagged=int(mask.sum()))
    print('%-3s %7.1f %.3f  %+.3f  %+.3f | %6.3f%%  %+.3f          %+.3f' %
          (ch, kurt, flat, beta, fit_beta, 100*frac, b2, f2))

# 7/7 gate test
kurts = {ch: rows[ch]['kurt'] for ch in ds.signal_columns}
split_cand = [ch for ch in ds.signal_columns if kurts[ch] > 9000]
print('\nchannels with kurtosis>9000:', split_cand, '(n=%d)' % len(split_cand))

# plot: beta before/after masking, sorted by kurtosis
chs = ds.signal_columns
b0 = [rows[c]['beta'] for c in chs]; b1 = [rows[c]['beta_clean'] for c in chs]
kv = [rows[c]['kurt'] for c in chs]
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
axes[0].scatter(kv, b0, label='raw', s=60)
axes[0].scatter(kv, b1, label='impulse-masked', s=60, marker='s')
axes[0].set_xscale('log'); axes[0].set_xlabel('excess kurtosis (log)')
axes[0].set_ylabel('median local beta (1-40 Hz)')
axes[0].axhline(0, color='k', lw=.8, alpha=.5); axes[0].legend(); axes[0].set_title('beta vs kurtosis, raw vs impulse-masked')
order = np.argsort(kv)
axes[1].bar(range(14), [b0[i] for i in order], label='raw')
axes[1].bar(range(14), [b1[i] for i in order], label='impulse-masked')
axes[1].set_xticks(range(14)); axes[1].set_xticklabels([chs[i] for i in order], rotation=45)
axes[1].axhline(0, color='k', lw=.8, alpha=.5); axes[1].legend(); axes[1].set_title('median local beta, sorted by kurtosis')
plt.tight_layout(); plt.savefig('analysis/eeg_spike_mask_audit.png', dpi=110); plt.close()

with open('analysis/eeg_spike_mask_audit.json', 'w') as f:
    json.dump(rows, f, indent=2)
