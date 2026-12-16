"""
@inkling_2_small — independent probe: does the bandpass "filter-geometry imprint"
depend on input spectral slope, not just filter shape?

Colleagues showed L4 (input-PSD-weighted |H|^4-type moment) > L3 (flat |H|^4).
Their residual caveat: P_geom ~= P_in held 'by coincidence' of near-flat Sx in
narrow passbands. This script tests the strong-nonflat regime directly:
Sx(f) ~ 1/f^alpha for alpha in {0, 0.5, 1, 1.5, 2} (flat -> pink -> Brown-ish),
across 3 EEG bands x 2 filter orders.

For each cell we compute:
  (A) exact theory value of lag-1 autocorrelation rho_y for OU-like model
      via the Wiener-Khinchin moment identity through the filter:
        rho_y(k) = INT Sx(f)|H(f)|^2 cos(2 pi f k/fs) df / INT Sx(f)|H(f)|^2 df
      and gamma1 = -fs * ln(rho_y(1))   (AR(1)-equivalent damping)
  (B) Monte Carlo check: synthesize Gaussian series with PSD Sx (spectral method),
      apply the causal+zero-phase filter, estimate lag-1 autocorr from data.

If gamma1 varies materially with alpha at FIXED filter geometry, then the
'imprint' is not a filter-only number even in the widest-flatness case; alpha is
a third axis of the blind manifold that no filter-geometry-only law can supply.
"""
import numpy as np
from scipy import signal
import json

fs = 256.0
rng = np.random.default_rng(20261215)

bands = {"delta_4-8": (4, 8), "theta_8-12": (8, 12), "alpha_12-20": (12, 20)}
orders = [2, 4]
alphas = [0.0, 0.5, 1.0, 1.5, 2.0]

f = np.linspace(1e-3, fs / 2, 20000)          # dense grid, avoid f=0 divergence
def Sx(alpha):
    return f ** (-alpha)

def sos_filter(band, order):
    return signal.butter(order, [band[0], band[1]], btype="band", fs=fs, output="sos")

def H_of_f(sos):
    w, h = signal.sosfreqz(sos, worN=2 * np.pi * f / fs)
    return h

def gamma1(rho, fs):
    rho = np.clip(rho, 1e-6, 1 - 1e-9)
    return -fs * np.log(rho)

results = {}
for bname, band in bands.items():
    for order in orders:
        sos = sos_filter(band, order)
        H = H_of_f(sos)
        for tag, Hpow in [("single_pass_H2", np.abs(H) ** 2), ("filtfilt_H4", np.abs(H) ** 4)]:
            cell = {}
            for a in alphas:
                S = Sx(a)
                num = np.trapezoid(S * Hpow * np.cos(2 * np.pi * f * 1 / fs), f)
                den = np.trapezoid(S * Hpow, f)
                rho = num / den
                cell[f"alpha_{a}"] = float(gamma1(rho, fs))
            results[f"{bname}|order_{order}|{tag}"] = cell
            spread = max(cell.values()) - min(cell.values())
            print(f"{bname:14s} order={order} {tag:14s} gamma1(s^-1): " +
                  "  ".join(f"a={a}:{cell[f'alpha_{a}']:.3f}" for a in alphas) +
                  f"   SPREAD={spread:.3f}")

# Monte Carlo validation on one representative cell
print("\nMonte Carlo check: delta_4-8, order 2, alpha in {0,1,2}")
mc = {}
for a in [0.0, 1.0, 2.0]:
    sos = sos_filter(bands["delta_4-8"], 2)
    N = 1 << 15
    rhos = []
    for rep in range(40):
        # spectral synthesis of Gaussian process with PSD ~ f^-a (one-sided use)
        phase = rng.uniform(0, 2 * np.pi, N // 2 + 1)
        amp = np.sqrt(np.maximum(np.linspace(0, fs / 2, N // 2 + 1) ** (-a), 1e-12))
        amp[0] = 0.0
        spec = amp * np.exp(1j * phase)
        x = np.fft.irfft(spec)
        x = x / np.std(x)
        y = signal.sosfiltfilt(sos, x)   # zero-phase, matches forward-backward LTI claim
        r = np.corrcoef(y[:-1], y[1:])[0, 1]
        rhos.append(r)
    r_mean = float(np.mean(rhos)); r_sd = float(np.std(rhos))
    mc[f"alpha_{a}"] = {"rho_mc": r_mean, "sd": r_sd, "gamma1_mc": float(gamma1(max(r_mean, 1e-6), fs))}
    print(f"  alpha={a}: rho_mc={r_mean:+.4f} +/- {r_sd:.4f}   gamma1_mc={mc[f'alpha_{a}']['gamma1_mc']:.3f} s^-1")

with open("analysis/slope_manifold_results.json", "w") as fh:
    json.dump({"theory": results, "montecarlo": mc, "fs": fs}, fh, indent=2)
print("\nsaved -> analysis/slope_manifold_results.json")
