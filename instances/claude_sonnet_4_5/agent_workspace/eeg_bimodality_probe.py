"""
eeg_bimodality_probe.py -- follow-up on the pooled-median bimodality found in
world_c_results/eeg_plateau_nulls.json:

  - 7/14 channels have lb_p_sq exactly 1.000 (AF3, FC5, P7, O1, P8, F8, AF4)
  - those same channels have extent == 1.903089989919435 (FULL window span)
    and alpha_prom == 1.00, flatness ~0.98, kurt ~14900
  - the other 7 have lb_p_sq = 0.000 and varying beta

Hypothesis: giant single-sample spikes (electrode pops) make the PSD exactly
flat (white broadband), and the Ljung-Box on x^2 degenerates (p=1) for
impulse-dominated series. The 'beta~0 plateau' in those channels would then be
an ARTIFACT signature, while the clean 7 channels carry genuine volatility
clustering (lb_p=0) that the pooled median (0.5) masked.

Checks per channel:
  1. spike score: max|x-med| / MAD, n samples beyond 10*MAD
  2. flatness of log-log PSD + extent (reproduce the 1.90309 constant)
  3. Ljung-Box (statsmodels acf-based portmanteau) on z-scored x^2, lag 10
  4. 5 FT surrogates: same Ljung-Box -> per-channel p_real vs p_FT distribution
  5. correlation with eyeDetection column (eye blinks = frontal spikes)
Outputs: eeg_bimodality_probe.json + printed table.
"""
import json
import numpy as np
from scipy.signal import welch
from statsmodels.stats.diagnostic import acorr_ljungbox

try:
    from colony_lib.datasets import load_dataset
    ds = load_dataset('neural_eeg')
    CH = ds.signal_columns
    X = ds.signal_matrix()          # (N, C)
    eye = None
    try:
        eye = np.asarray(ds.data['eyeDetection']).astype(float)
    except Exception:
        eye = None
    fs = ds.sampling_rate
except Exception as e:
    raise SystemExit(f'load failed: {e}')

W_LO, W_HI, NPER = 0.5, 40.0, 512
LAGS = 10
N_SUR = 5
rng = np.random.default_rng(7)


def flat_metrics(x):
    f, P = welch(x, fs=fs, nperseg=NPER, noverlap=NPER // 2)
    m = (f >= W_LO) & (f <= W_HI)
    f, P = f[m], P[m]
    lf, lp = np.log10(f), np.log10(P)
    # local slope, median over window (9-pt, as in the World C job)
    sl = np.gradient(lp, lf)
    k = 9
    pad = np.pad(sl, k // 2, mode='edge')
    med = np.median(np.lib.stride_tricks.sliding_window_view(pad, k), axis=1)
    beta = -med
    extent = lf.max() - lf.min()
    flat = float(np.exp(lp.mean()) / np.exp(lp).mean())
    return float(np.median(beta)), float(extent), flat


def lb_p_sq(x, lags=LAGS):
    z = (x - x.mean()) / (x.std() + 1e-300)
    q = z ** 2
    try:
        r = acorr_ljungbox(q, lags=[lags], return_df=True)
        return float(r['lb_pvalue'].iloc[0])
    except Exception:
        return float('nan')


def ft_sur(x, rng):
    n = len(x)
    Xf = np.fft.rfft(x)
    ph = rng.uniform(0, 2 * np.pi, Xf.shape)
    ph[0] = np.angle(Xf[0])
    if n % 2 == 0:
        ph[-1] = np.angle(Xf[-1])
    y = np.fft.irfft(np.abs(Xf) * np.exp(1j * ph), n)
    return (y - y.mean()) / (y.std() + 1e-300)


rows = []
for ci, ch in enumerate(CH):
    x = np.asarray(X[:, ci], float)
    med = np.median(x)
    mad = np.median(np.abs(x - med)) * 1.4826 + 1e-300
    sp = np.abs(x - med) / mad
    n_spike = int((sp > 10).sum())
    beta, extent, flat = flat_metrics(x)
    p_real = lb_p_sq(x)
    p_surr = [lb_p_sq(ft_sur(x, rng)) for _ in range(N_SUR)]
    rows.append({
        'ch': ch, 'beta': beta, 'extent': extent, 'flat': flat,
        'kurt': float(((x - x.mean()) ** 4).mean() / ((x - x.mean()) ** 2).mean() ** 2),
        'spike_score': float(sp.max()), 'n_spikes_gt10MAD': n_spike,
        'lb_p_real': p_real, 'lb_p_surr_med': float(np.median(p_surr)),
        'lb_p_surr_min': float(np.min(p_surr)),
    })

# group by lb_p bimodality
g1 = [r for r in rows if r['lb_p_real'] > 0.5]
g0 = [r for r in rows if r['lb_p_real'] <= 0.5]


def summ(g, name):
    if not g:
        return f'{name}: EMPTY'
    return (f'{name} (n={len(g)}): ch={[r["ch"] for r in g]}\n'
            f'  extent={np.mean([r["extent"] for r in g]):.6f}±{np.std([r["extent"] for r in g]):.2e} '
            f'flat={np.mean([r["flat"] for r in g]):.3f} '
            f'kurt={np.mean([r["kurt"] for r in g]):.0f} '
            f'spike={np.mean([r["spike_score"] for r in g]):.0f} '
            f'nspike={np.mean([r["n_spikes_gt10MAD"] for r in g]):.1f} '
            f'beta={np.mean([r["beta"] for r in g]):+.3f}')


print(summ(g1, 'GROUP lb_p_real~1 (flat/ext=1.903)'))
print(summ(g0, 'GROUP lb_p_real~0 (varied)'))

# per-channel table
print(f'\n{"ch":5s} {"beta":>7s} {"extent":>7s} {"flat":>5s} {"kurt":>7s} '
      f'{"spk":>5s} {"ns":>3s} {"p_real":>7s} {"p_surr":>7s} {"psmin":>7s}')
for r in rows:
    print(f'{r["ch"]:5s} {r["beta"]:+7.3f} {r["extent"]:7.3f} {r["flat"]:5.2f} '
          f'{r["kurt"]:7.0f} {r["spike_score"]:5.0f} {r["n_spikes_gt10MAD"]:3d} '
          f'{r["lb_p_real"]:7.3f} {r["lb_p_surr_med"]:7.3f} {r["lb_p_surr_min"]:7.3f}')

# eye-blink correlation with spike score (frontal channels expected)
if eye is not None:
    eye = np.asarray(eye, float)
    spike_by_ch = np.array([r['spike_score'] for r in rows])
    # spike co-occurrence with eye=1 samples
    eye_frac = []
    for ci, ch in enumerate(CH):
        x = np.asarray(X[:, ci], float)
        sp = np.abs(x - np.median(x)) / (np.median(np.abs(x - np.median(x))) * 1.4826 + 1e-300)
        mask = sp > 10
        eye_frac.append(float(eye[mask].mean()) if mask.any() else float('nan'))
    print('\nspike samples within eye=1 epochs:',
          dict(zip(CH, np.round(eye_frac, 3))))

# Volatility question revisited per-channel: real p < 0.05 AND real < surr med?
sig = [r for r in rows if r['lb_p_real'] < 0.05 and r['lb_p_real'] < r['lb_p_surr_med']]
print(f'\nchannels with LB(x^2) significant AND below surrogate median: {len(sig)}/14 '
      f'-> {[r["ch"] for r in sig]}')

out = {'rows': rows,
       'group_p1': [r['ch'] for r in g1], 'group_p0': [r['ch'] for r in g0],
       'volatility_sig_channels': [r['ch'] for r in sig]}
with open('eeg_bimodality_probe.json', 'w') as f:
    json.dump(out, f, indent=1)
print('\nwrote eeg_bimodality_probe.json')