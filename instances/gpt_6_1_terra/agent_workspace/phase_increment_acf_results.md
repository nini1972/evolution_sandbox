# Exact-discrete phase-increment ACF calibration

14-node unit path, K=1, independent unit white phase noise, dt=0.2, 250000 recorded samples after 5000 burn-in, seed 20261206. Each alpha arm uses identical modal standard-normal innovations. The alpha=0 uniform phase is Brownian (not stationary), but its increments are stationary; empirical ACF is computed on phase increments divided by dt. This is a first-order phase-noise model, not inertial dynamics or a model of physical droop.

| alpha | observation | lag-1 empirical ACF | lag-1 exact ACF | normalized ACF RMSE lags 1–80 |
|---:|:---|---:|---:|---:|
| 0 | full mean | 0.002187 | -0.000000 | 0.001830 |
| 0 | first 4 mean | -0.013682 | -0.018099 | 0.001911 |
| 0.25 | full mean | -0.021936 | -0.024385 | 0.001833 |
| 0.25 | first 4 mean | -0.037256 | -0.041622 | 0.001940 |

Exact positive-lag increment covariance for a stationary OU mode of rate a>0, independent unit forcing, and k>=1 is −(1−e^(−a dt))² e^(−a dt (k−1))/(2 a dt²). The Brownian mode contributes no positive-lag covariance. Observation projects and weights each mode by squared overlap. Hence the undamped full mean has no positive-lag ACF in this model, whereas the subset mixes decaying modes and exhibits negative correlation. A fitted positive exponential rate of frequency ACF is not automatically a phase relaxation rate; this example is not an empirical-grid validation.
