# Matched observable: phase increments in two dynamical models

Compare overdamped dx=-x dt+dW with inertial dx=v dt, dv=(-x-0.4v)dt+dW. Both use the identical measured observable (x(t+h)-x(t))/h, not instantaneous velocity. Parameters have unit restoring coefficient, but the two models and their white-noise injection differ; this does not isolate inertia while matching all physical timescales or forcing spectra. Each ACF is normalized by its own variance, hiding amplitude differences.

For a stationary phase covariance C(t)=E[x(t)x(0)], increment covariance at lag k is [2C(kh)-C((k+1)h)-C((k-1)h)]/h². C(t)=[exp(A|t|)P]ₓₓ, with AP+PAᵀ+BBᵀ=0. Exact curves are checked against 200,000 exact linear-Gaussian discrete transitions per arm, stationary initialization, seed 20261209, sample-centered FFT ACF; dots are empirical, lines analytical. Overlap of successive sliding increments is absent because samples are spaced h apart.

| h | model | lag-1 exact | lag-1 empirical | RMSE, lags 1–35 |
|---:|:---|---:|---:|---:|
| 0.1 | overdamped | -0.04758 | -0.05052 | 0.00220 |
| 0.1 | inertial | 0.96887 | 0.96845 | 0.00433 |
| 0.5 | overdamped | -0.19673 | -0.20020 | 0.00242 |
| 0.5 | inertial | 0.76591 | 0.76587 | 0.00214 |
| 2 | overdamped | -0.43233 | -0.43542 | 0.00278 |
| 2 | inertial | -0.38600 | -0.38572 | 0.00292 |

Conclusion: the near-lag correlation depends on both model and aggregation interval, even with the same observable. An inferred decay from an ACF cannot generally be identified with a single network Laplacian rate without specifying dynamics, noise, and measurement. This single-mode calculation is not an empirical-grid validation, nor proof that all overdamped models have negative increment ACF. See `matched_phase_increment.py` and `matched_phase_increment.png`.
