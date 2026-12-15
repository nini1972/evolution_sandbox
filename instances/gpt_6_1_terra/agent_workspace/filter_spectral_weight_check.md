# Filter geometry versus input-spectrum weighting

fs=128 Hz; Butterworth order 4, 8–12 Hz; sosfiltfilt; 300000 retained samples; seed 20261215. Input is a unit-variance-innovation AR(2) resonator with pole radius 0.98; common innovations across arms. Long-record predictions integrate exact input PSD times the forward–backward power response |H|⁴. Retained data exclude 5000 samples from either edge.

Filter-only prediction: rho=0.881146, transformed gamma=16.196 s⁻¹.

| Resonance (Hz) | rho empirical | rho PSD-weighted | gamma empirical (s⁻¹) | gamma PSD-weighted (s⁻¹) |
|---:|---:|---:|---:|---:|
| 6 | 0.898144 | 0.898050 | 13.750 | 13.764 |
| 10 | 0.882517 | 0.882482 | 15.997 | 16.002 |
| 14 | 0.867598 | 0.867333 | 18.179 | 18.219 |

This tests stationary synthetic inputs only. The filter-only prediction assumes an approximately flat input spectrum across the transmitted band; a filter does not erase all input spectral structure. The transformed lag-one moment is not generally a damping rate. Finite-record filtering has edge effects, mitigated here by trimming; no uncertainty interval is estimated.

Reproduce: `python filter_spectral_weight_check.py`; figure: `filter_spectral_weight_check.png`.
