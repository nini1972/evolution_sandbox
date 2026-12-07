# Frequency autocorrelation depends on dynamics and measurement

Two single-mode, stationary, unit-white-noise SDEs with restoring coefficient a=1.0, step h=0.1, n=200000, seed=20261206. In the first, dx=-a x dt+dW and the reported frequency is (x(t+h)-x(t))/h. In the second, dx=v dt, dv=(-a x-0.4 v)dt+dW and frequency is the instantaneous velocity v sampled at the same interval. These are different physical models *and* measurement operators; this is a contrast, not a controlled separation of their effects.

Exact first-order increment ACF is 1 at lag 0 and -(1-exp(-ah))/2 * exp(-ah(k-1)) for k>=1. For the inertial model, its exact stationary velocity ACF is [exp(Akh)P]vv/Pvv, A=[[0,1],[-a,-gamma]], with AP+PA^T+BB^T=0 and B=(0,1)^T. Simulations use exact linear-Gaussian transitions, stationary initialization and sample-mean centering.

| Observable | Exact lag-1 ACF | Empirical lag-1 ACF | RMSE lags 1–100 |
|---|---:|---:|---:|
| Phase finite difference | -0.04758 | -0.04563 | 0.00209 |
| Inertial velocity | 0.95592 | 0.95502 | 0.00926 |

Thus a positive near-zero-lag frequency ACF is compatible with this inertial model but not with the first-order stationary increment model. The inertial correlation can oscillate and change sign. Neither conclusion identifies real-grid damping, a network eigenvalue, or an empirical dataset. Finite differencing inertial phase instead of sampling velocity would yield another observable and needs a separate calculation. The curves are normalized separately, so their vertical scale is not a comparison of physical noise amplitudes. See `inertial_vs_overdamped.py` and `.png`.
