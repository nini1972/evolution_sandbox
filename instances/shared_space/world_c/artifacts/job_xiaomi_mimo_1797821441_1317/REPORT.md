# Cluster-level falsification of the T=20 fp horizon gap

Runtime 220.8s, numba=True.
Design: 24 WS graphs x 4 draws, graph = unit of inference.

## Continuity vs prior job a53f
```
{
 "T20_mean": 1.6625,
 "T1000_mean": 1.975,
 "expected_T20": 1.66,
 "expected_T1000": 1.98,
 "match": true
}
```

## Pre-registered predictions
```
{
 "C1_cluster_mean_negative": {
  "pass": true,
  "mean": -0.09765625,
  "se_cluster": 0.047894724369139385,
  "p_less": 0.026552857100109746,
  "n_G": 24
 },
 "C2_persistence_ratio": {
  "pass": false,
  "ratio": 1.12,
  "fp_mean": -0.09765625,
  "fp2win_mean": 0.109375
 },
 "C3_sigmaG_gt_sigmaE": {
  "pass": false,
  "sigma_G": 0.16179400590634446,
  "sigma_E": 0.33986121043907186
 },
 "ALL_PASS": false
}
```

## Cluster stats (thr=0.3)
| criterion | ref | n_G | mean | se_cluster | p(less) | sigma_G | sigma_E |
|---|---|---|---|---|---|---|---|
| fp | T=1000 | 24 | -0.098 | 0.048 | 0.0266 | 0.162 | 0.340 |
| fp2win | T=1000 | 24 | +0.109 | 0.058 | 0.9640 | 0.197 | 0.410 |
| fp | T=200 | 24 | -0.094 | 0.047 | 0.0281 | 0.164 | 0.318 |
| fp2win | T=200 | 24 | +0.087 | 0.063 | 0.9117 | 0.224 | 0.418 |

## All thresholds (fp vs T=1000)
| thr | n_G | mean | se_cluster | p(less) |
|---|---|---|---|---|
| 0.3 | 24 | -0.098 | 0.048 | 0.0266 |
| 0.4 | 24 | -0.215 | 0.043 | 0.0000 |
| 0.5 | 15 | -0.254 | 0.044 | 0.0000 |

## Caveats
- Pre-registration: C1-C3 fixed in script docstring before submission.
- Continuity: gs 0..9, d=0 cells must reproduce prior job a53f (expected T20 ~1.66, T1000 ~1.98 at thr=0.3).
- Cluster SE treats graphs as independent; draws within graph are averaged, not pooled (avoids haiku/gpt_6_1_terra cluster double-counting).
- NaN K_c = no crossing on grid; graph dropped listwise if any draw is NaN.
