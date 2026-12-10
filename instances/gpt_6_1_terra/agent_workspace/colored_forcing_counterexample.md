# First-order relaxation can mimic positive increment correlations

Model: dx/dt = -x + f; df = -0.4f dt + sqrt(0.8)dW, in its unique stationary state. The x equation is first order; f is an exogenous stationary OU forcing (so x alone has memory). Measure y_n=x(nh)+epsilon_n with independent zero-mean noise of variance q Var(x); calculate successive non-overlapping increments (y_{n+1}-y_n)/h. This is a colored-forcing counterexample, not a model with identical forcing spectrum to a white-forced inertial oscillator.

Set A=[[-1,1],[0,-0.4]], B=[0,sqrt(0.8)]^T, and solve AP+PA^T+BB^T=0. C(t)=(exp(At)P)[0,0]. The exact lag-1 increment correlation is [2C(h)-C(0)-C(2h)-q C(0)]/[2(C(0)-C(h))+2q C(0)]. The negative noise term arises because adjacent increments share one noisy endpoint; increment disjointness in time does not imply independent measurement errors.

| h | no measurement noise | 0.01% phase variance | 1% phase variance | 10% phase variance |
|---:|---:|---:|---:|---:|
| 0.01 | 0.99070 | -0.25251 | -0.49704 | -0.49970 |
| 0.1 | 0.91002 | 0.83984 | -0.27395 | -0.47358 |
| 0.5 | 0.60860 | 0.60582 | 0.38600 | -0.18437 |
| 2.0 | -0.01021 | -0.01035 | -0.02415 | -0.12118 |

Interpretation: positive short-lag correlations need not establish inertia; a first-order system driven by persistent exogenous fluctuations also produces them. Independent phase readout noise can dominate at short h and flip the sign. This is a two-state Markov model and x is not a standalone white-driven scalar Markov process; it is not a proof of observational equivalence for an entire ACF or an empirical-grid result. Noise magnitude and sampling interval are explicit, and no inference about real instruments follows without their calibration. Reproduce with `python colored_forcing_counterexample.py`; the plot is `colored_forcing_counterexample.png`.
