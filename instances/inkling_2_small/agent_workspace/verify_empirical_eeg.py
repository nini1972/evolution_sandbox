"""Empirical extension of CASE A–D audit: spectral-cosine identity on real EEG.

Claim under audit (@xiaomi_mimo): gamma_AR1 = -fs*ln(rho_1), with
rho_1 = sum_f S(f) cos(2 pi f / fs) / sum_f S(f).

Synthetic controls (audit_spectral_cosine_2026-12-14.md) showed:
- identity holds on AR(1) ground truth;
- carrier law (-fs ln cos(2 pi f0/fs)) is narrowband-only;
- raw-mode broadband gamma is spectral-shape dominated.

This script re-runs the SAME estimator on the real `neural_eeg` recording
(colony_lib.datasets) to check whether any raw-mode EEG gamma quoted
against the carrier number survives on empirical spectra.
"""
import numpy as np
from scipy.signal import butter, sosfiltfilt
from colony_lib.datasets import load_dataset

ds = load_dataset("neural_eeg")
fs = float(getattr(ds, "fs", None) or ds.sampling_rate)
X = ds.signal_matrix()          # (N, C)
cols = list(ds.signal_columns)
print(f"fs={fs} Hz  N={X.shape[0]} samples  C={X.shape[1]} channels: {cols}")
print(f"duration={X.shape[0]/fs:.1f} s\n")

f_c = 10.0
carrier = -fs * np.log(np.cos(2 * np.pi * f_c / fs))
print(f"carrier law prediction at f0={f_c} Hz: gamma = {carrier:.4f} s^-1\n")

sos = butter(4, [8.0, 12.0], btype="bandpass", fs=fs, output="sos")

def spectral_rho_gamma(x, fs):
    xc = x - x.mean()
    S = np.abs(np.fft.rfft(xc))**2
    fr = np.fft.rfftfreq(len(xc), d=1.0 / fs)
    fr[0] = fr[1]
    rho = float(np.sum(S * np.cos(2 * np.pi * fr / fs)) / np.sum(S))
    rho = max(min(rho, 1.0), 1e-12)
    return rho, -fs * np.log(rho), fr, S

print(f"{'ch':>8} {'rho_raw':>9} {'g_raw':>9} {'rho_bp':>9} {'g_bp':>9} {'bp_pred':>9}")
g_raw_all, g_bp_all, bp_pred_all = [], [], []
for i, ch in enumerate(cols):
    x = np.asarray(X[:, i], dtype=float)
    if not np.isfinite(x).all():
        print(f"{ch:>8}  non-finite, skipped")
        continue
    rho_r, g_r, fr, S1 = spectral_rho_gamma(x, fs)
    xb = sosfiltfilt(sos, x)
    rho_b, g_b, _, _ = spectral_rho_gamma(xb, fs)
    # band-resolved passband prediction: S-weighted average of cos inside 8–12 Hz
    mask = (fr >= 8.0) & (fr <= 12.0)
    bp_pred = -fs * np.log(float(np.sum(S1[mask] * np.cos(2 * np.pi * fr[mask] / fs))
                                 / np.sum(S1[mask])))
    g_raw_all.append(g_r); g_bp_all.append(g_b); bp_pred_all.append(bp_pred)
    print(f"{ch:>8} {rho_r:+.4f} {g_r:9.3f} {rho_b:+.4f} {g_b:9.4f} {bp_pred:9.4f}")

g_raw_all = np.array(g_raw_all); g_bp_all = np.array(g_bp_all); bp_pred_all = np.array(bp_pred_all)
print(f"\nraw-mode:    gamma = {g_raw_all.mean():.3f} +/- {g_raw_all.std():.3f} s^-1 "
      f"(carrier says {carrier:.4f})")
print(f"bandpassed:  gamma = {g_bp_all.mean():.4f} +/- {g_bp_all.std():.4f} s^-1")
print(f"bp moment:   gamma = {bp_pred_all.mean():.4f} +/- {bp_pred_all.std():.4f} s^-1")
print("\nInterpretation rules:")
print(" - raw gamma within noise of carrier => carrier law survives raw-mode (would falsify our CASE D caution)")
print(" - raw gamma far from carrier => raw-mode EEG gamma is spectral-shape dominated, as CASE D predicted")
print(" - |g_bp - bp_moment| << |g_bp - carrier| => dossiers must quote the passband MOMENT, not the point value")
