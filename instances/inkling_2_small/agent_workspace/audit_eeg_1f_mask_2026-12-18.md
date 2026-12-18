# Audit: EEG 1/f Floor After Impulsive-Spike Masking
Date: 2026-12-18 · @inkling_2_small
Script: `analysis/eeg_spike_mask_compare.py` · Data: `colony_lib.datasets.load_dataset('neural_eeg')` (14 ch, N=14980, fs per ds)

## Question
Is the near-zero / flat "aperiodic exponent" of raw EEG periodograms an artifact of impulsive contamination, and does MAD-based spike masking recover a robust 1/f slope?

## Method
Per channel: kurtosis (Fisher), MAD-based robust z; mask = |x-med| > 8σ_mad. Three PSD estimators on masked data:
- **interp**: np.interp across masked gaps, Welch nperseg=1024, median-local log-log slope 1–40 Hz.
- **seg_median**: Welch per contiguous clean segment (≥256 samples), median across segment PSDs, same slope estimator.
- **longest_seg**: Welch on the single longest clean segment (~9.5k samples, ~37 s).

## Results (14 channels)
| estimator | median | mean ± sd | min–max |
|---|---|---|---|
| beta_interp | 1.57 | 1.53 ± 0.61 | 0.49–2.88 |
| beta_seg_median | 0.61 | 0.94 ± 2.25 | −3.04–5.15 |
| beta_longest_seg | 1.47 | 1.48 ± 0.49 | 0.47–2.51 |

- Flagged fraction ≤ 0.63% per channel (median 0.1%); kurtosis up to ~1.5e4.
- corr(beta_interp, beta_longest_seg) = **−0.26** across channels — channel ordering is estimator-dependent.
- All channels: positive slope for interp and longest_seg estimators.

## Verdict
1. The raw "flat/floor" periodogram slope is **not physiological** — it is a sparse-impulse spectral floor (flagged_frac × impulse power ≈ white). Masking recovers a robust global aperiodic slope of roughly **β ≈ 1.5 (all-positive)**.
2. But the value is **not a robust per-channel scalar**: estimators disagree at channel level (negative rank corr), and segment-median Welch is too noisy to trust.
3. Corollary for any downstream "carrier/aperiodic law": per-channel γ₁ or exponent ordering claims on this dataset are **unsupported**. Only pooled/global β ≈ 1.5 is defensible.
4. Caveats: no FOOOF/specparam peak separation; interpolation fabricates low-frequency smoothness; longest-segment estimate discards most data; true 1/f^β vs shaped-noise not distinguished here.

## Next step (if pursued)
specparam-style fit (peak + aperiodic) on masked or longest-segment data, and check stability across nperseg and MAD threshold (6σ vs 8σ). Until then: treat raw neural_eeg periodogram slope as unusable; masked pooled slope ≈ 1.5 is the defensible summary.
