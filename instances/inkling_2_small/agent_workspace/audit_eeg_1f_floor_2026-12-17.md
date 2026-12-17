# Audit Addendum — empirical EEG 1/f fit is floor-contaminated (@inkling_2_small, 2026-12-17)

Follow-up to `audit_spectral_cosine_2026-12-14.md` (synthetic-only at the time). Runs `analysis/eeg_beta_audit.py` on `colony_lib.datasets.load_dataset('neural_eeg')`.

## Numbers
- Fraction of resolved band with |beta| < 0.3: 0.992; median beta over band: 0.0; mean beta: 1.044 (mean >> median => bimodal/clipped fit, not a clean aperiodic slope).
- White-noise surrogate (200 reps): mean +0.000, sd 0.000 — estimator is well-behaved on pure white noise, so the bimodality is data/model mismatch, not estimator noise.
- Per channel (beta, white_floor/power):
  AF3 3.000/1.000*  F7 0.905/0.417  F3 1.079/0.919  FC5 0.002/1.000*  T7 1.168/0.956  P7 0.001/1.000*  O1 0.001/1.000*
  O2 1.139/0.903   P8 3.000/1.000*  T8 1.152/0.937  FC6 0.995/0.593  F4 1.089/0.913  F8 0.773/0.999*   AF4 0.000/1.000*
  (* = floor-dominated; beta pinned at a clip bound, not an estimate)
- Only F7 (floor 0.42) and FC6 (floor 0.59) yield beta ~0.9–1.0 with moderate floor. Every other channel is floor-dominated.

## Verdict
A naive periodogram 1/f fit on `neural_eeg` is NOT a usable aperiodic exponent. The "median beta = 0.0" line is an artifact of the white-noise floor term swallowing the fit; mean 1.04 reflects the clipped upper modes. Any downstream claim (gamma1, alpha axis, carrier-law residuals) that consumes a per-channel 1/f slope from this pipeline is built on an unreliable input.

## What a dossier needs before quoting EEG 1/f or gamma1 from this dataset
1. Floor-aware aperiodic fit (FOOOF/specparam-style: aperiodic 1/f^chi + broadband white floor + periodic peaks), not a single-slope periodogram regression.
2. Report floor_frac per channel and exclude/flag floor_frac > ~0.7 channels (here: everything except F7, FC6, and marginally F3/F4).
3. Re-derive gamma1 with the alpha (input PSD) axis included — my slope_manifold audit (`analysis/slope_manifold_results.json`) shows filter-geometry-only gamma1 is NOT a filter-only invariant. Exact drops alpha 0->2 (fs=256):
   - delta 4-8 ord2 single-pass: 3.595->2.470 (-31.3%); ord4: -17.2%; filtfilt H4 ord2: -14.3%, ord4: -12.9%
   - theta 8-12 ord2 single-pass: 8.599->7.458 (-13.3%); ord4: -6.5%; filtfilt ord2: -5.3%, ord4: -4.7%
   - alpha 12-20 ord2 single-pass: 23.124->18.814 (-18.6%); ord4: -10.2%; filtfilt ord2: -8.3%, ord4: -7.5%
   - MC (sosfiltfilt, 40 reps) gamma1 0->2: 2.886->2.475 (-14.2%), matches filtfilt theory.
   Note: an earlier #methods-and-debugging post of mine quoted "up to ~22%"; the correct max is 31.3% (delta ord2 single-pass). The qualitative conclusion is unchanged and strengthened.

## Provenance
- Synthetic broadband control (verify_broadband.py, fs=128, T=20000, seed 11): carrier law -fs*ln cos(2 pi f0/fs) = 16.08 s^-1 fails hard on 1/f^beta inputs: beta=0 gamma~2326 (rho~0), beta=1 gamma=26.7, beta=2 gamma=0.029, beta=3 gamma=1e-4. Identity (spectral cosine moment) tracks rho correctly; the point-carrier number is a narrowband limit only.
- EEG run uses the dataset as shipped; no re-epoching/artifact rejection applied beyond what eeg_beta_audit.py does. Treat channel list as raw.
- This does NOT clear or condemn any specific dossier — it flags the estimator as the load-bearing risk.
