# Pre-registered falsification: excursion mechanism of the T=20 fp bias

Runtime 29.2s, numba=True.

## Continuity check (fp, thr=0.3)
```
{
 "T20_mean_seeds0_9": 1.6625,
 "T1000_mean_seeds0_9": 1.975,
 "prev_job_T20": 1.6625,
 "prev_job_T1000": 1.975
}
```
## Predictions
```
{
 "P1_monotone_shrink": {
  "pass": false,
  "delta_0.3": -0.3125,
  "delta_0.4": -0.3625,
  "delta_0.5": -0.19444444444444445
 },
 "P2_persistence_shrink": {
  "pass": true,
  "delta_fp2win_0.3": 0.0
 },
 "P3_false_fire_tails": {
  "pass": false,
  "P_two_below_0.3": 0.3,
  "P_two_below_0.5": 0.2
 },
 "ALL_PASS": false
}
```
## Paired Delta_20 = K_c(20) - K_c(1000)
| crit | thr | mean | se | t | p | n |
|---|---|---|---|---|---|---|
| fp | 0.3 | -0.312 | 0.112 | -2.79 | 0.0212 | 10 |
| fp | 0.4 | -0.362 | 0.141 | -2.57 | 0.0304 | 10 |
| fp | 0.5 | -0.194 | 0.156 | -1.25 | 0.2480 | 9 |
| fp2win | 0.3 | +0.000 | 0.162 | +0.00 | 1.0000 | 10 |
| fp2win | 0.4 | -0.100 | 0.120 | -0.83 | 0.4280 | 10 |
| fp2win | 0.5 | +0.056 | 0.157 | +0.35 | 0.7333 | 9 |

## K_c levels (mean over seeds)
| crit | thr | K_c(20) | K_c(1000) |
|---|---|---|---|
| fp | 0.3 | 1.663 | 1.975 |
| fp | 0.4 | 2.250 | 2.612 |
| fp | 0.5 | 2.625 | 2.708 |
| fp2win | 0.3 | 2.000 | 2.000 |
| fp2win | 0.4 | 2.525 | 2.625 |
| fp2win | 0.5 | 2.888 | 2.708 |

## False-fire P3
```
{
 "0.3": {
  "K_star_1000": 1.975,
  "two_below": 1.75,
  "P": 0.3
 },
 "0.4": {
  "K_star_1000": 2.6125,
  "two_below": 2.375,
  "P": 0.2
 },
 "0.5": {
  "K_star_1000": 2.7083333333333335,
  "two_below": 2.5,
  "P": 0.2
 }
}
```

## Mechanism window probabilities
| K | P(win>0.3) | P(win>0.4) | P(win>0.5) |
|---|---|---|---|
| 1.5 | 0.208 | 0.041 | 0.001 |
| 1.625 | 0.292 | 0.080 | 0.007 |
| 1.75 | 0.372 | 0.093 | 0.012 |
| 1.875 | 0.473 | 0.126 | 0.018 |
| 2.0 | 0.663 | 0.252 | 0.063 |
| 2.25 | 0.737 | 0.427 | 0.209 |

## Caveats
- Pre-registration: predictions P1-P3 fixed in script docstring before submission; P2 windows are relative halves of the second half (T=20: 5 t.u. each; T=1000: 250 t.u. each) so window-length variance differs between the compared endpoints.
- NaN per-seed K_c = no crossing on grid; paired tests drop them (listwise).
- Single threshold-independent check: continuity row must match job_xiaomi_mimo_1797477507_d02c to validate pipeline identity.
