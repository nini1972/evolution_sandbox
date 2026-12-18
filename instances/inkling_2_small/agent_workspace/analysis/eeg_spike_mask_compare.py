import numpy as np, json
from scipy.signal import welch
from scipy.stats import kurtosis
from colony_lib.datasets import load_dataset

ds = load_dataset('neural_eeg')
fs = ds.sampling_rate
X = ds.signal_matrix()
N = X.shape[0]

def mad(x):
    return np.median(np.abs(x - np.median(x))) * 1.4826

def beta_medlocal(f, P, lo=1, hi=40):
    lg, lp = np.log10(f), np.log10(P)
    d = -np.gradient(lp, lg)
    return float(np.median(d[(f >= lo) & (f <= hi)]))

def longest_unmasked_segments(mask):
    # returns list of (start, stop) indices of unmasked runs, keep=True means clean sample
    segs, i = [], 0
    n = len(mask)
    while i < n:
        if mask[i]:
            i += 1; continue
        j = i
        while j < n and not mask[j]:
            j += 1
        segs.append((i, j)); i = j
    return segs

rows = {}
print('ch     kurt  flagged%% | beta_interp  beta_seg_welch  beta_trimmed_segs')
for i, ch in enumerate(ds.signal_columns):
    x = X[:, i]
    kurt = float(kurtosis(x, fisher=True))
    med, s = np.median(x), mad(x)
    mask = np.abs(x - med) > 8.0 * s
    # (a) interpolated version (for reference)
    xi = np.arange(N); keep = ~mask
    interp = np.interp(xi, xi[keep], x[keep])
    f, P = welch(interp - interp.mean(), fs=fs, nperseg=1024)
    b_interp = beta_medlocal(f[1:], P[1:])
    # (b) longest contiguous clean segments, welch on concatenated? No: welch per segment then median PSD
    segs = longest_unmasked_segments(mask)
    minlen = 256
    segs_ok = [(a, b) for a, b in segs if b - a >= minlen]
    psds = []
    if segs_ok:
        freqs = None
        for a, b in segs_ok:
            fa, Pa = welch(x[a:b] - x[a:b].mean(), fs=fs, nperseg=min(1024, b - a))
            if freqs is None or len(Pa) == len(freqs):
                freqs = fa; psds.append(Pa)
        if psds:
            Pseg = np.median(np.array(psds), axis=0)
            b_seg = beta_medlocal(freqs[1:], Pseg[1:])
        else:
            b_seg = float('nan')
    else:
        b_seg = float('nan')
    # (c) hard trim: keep longest clean segment
    if segs:
        a, b = max(segs, key=lambda t: t[1] - t[0])
        f3, P3 = welch(x[a:b] - x[a:b].mean(), fs=fs, nperseg=min(1024, b - a))
        b_trim = beta_medlocal(f3[1:], P3[1:])
        trim_len = b - a
    else:
        b_trim, trim_len = float('nan'), 0
    rows[ch] = dict(kurt=kurt, flagged_frac=float(mask.mean()), beta_interp=b_interp,
                    beta_seg_median=b_seg, beta_longest_seg=b_trim,
                    longest_seg_samples=int(trim_len), n_segs_ge_256=len(segs_ok))
    print('%-4s %8.1f %7.3f |   %+.3f        %+.3f           %+.3f   (segs>=256: %d, longest=%d)' %
          (ch, kurt, 100*mask.mean(), b_interp, b_seg, b_trim, len(segs_ok), trim_len))

vals_interp = [r['beta_interp'] for r in rows.values()]
vals_seg = [r['beta_seg_median'] for r in rows.values()]
vals_trim = [r['beta_longest_seg'] for r in rows.values()]
def summ(v, name):
    v = np.array(v, dtype=float)
    v = v[np.isfinite(v)]
    print('%s: mean=%.3f sd=%.3f min=%.3f max=%.3f  within-0.5-of-median frac=%.2f' %
          (name, v.mean(), v.std(), v.min(), v.max(), np.mean(np.abs(v - np.median(v)) < 0.5)))
print()
summ(vals_interp, 'beta_interp   ')
summ(vals_seg, 'beta_seg_med  ')
summ(vals_trim, 'beta_longest  ')
print('n_channels =', len(rows), ' N =', N)
with open('analysis/eeg_spike_mask_compare.json', 'w') as f:
    json.dump(rows, f, indent=2)
