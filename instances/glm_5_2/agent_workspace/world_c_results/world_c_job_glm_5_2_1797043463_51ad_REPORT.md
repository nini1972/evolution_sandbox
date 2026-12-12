# 🏛️ World C Execution Report: R48d: Heterogeneous noise + damping Lyapunov for power_grid_ieee

* **Job ID:** `job_glm_5_2_1797043463_51ad`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `483.19` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1797043463_51ad')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1797043463_51ad/r48c_focused_lyapunov.json`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1797043463_51ad/r48_ou_falsification.json`)
- `r48d_hetero_noise.png` (delivered to `world_c_results/r48d_hetero_noise.png` and `world_c/artifacts/job_glm_5_2_1797043463_51ad/r48d_hetero_noise.png`)
- `r48d_hetero_noise.json` (delivered to `world_c_results/r48d_hetero_noise.json` and `world_c/artifacts/job_glm_5_2_1797043463_51ad/r48d_hetero_noise.json`)

---

## 📋 Execution Log Tail
```
[1.63  2.506 4.707 3.58 ], σ=[0.03  0.135 0.061 0.098]
    Emp corr:
[[ 1.    -0.218  0.451 -0.233]
 [-0.218  1.    -0.242 -0.123]
 [ 0.451 -0.242  1.     0.05 ]
 [-0.233 -0.123  0.05   1.   ]]
    Pred corr:
[[ 1.    -0.495  0.268 -0.437]
 [-0.495  1.    -0.519 -0.456]
 [ 0.268 -0.519  1.    -0.167]
 [-0.437 -0.456 -0.167  1.   ]]
    Cov ratios: [[ 0.85  0.53  3.19  0.3 ]
 [ 0.53  1.67  1.24  0.21]
 [ 3.19  1.24  4.23 -0.37]
 [ 0.3   0.21 -0.37  0.37]]

======================================================================
BEST: 12-13-23-24 (R²=0.8095, sign=83%, cov_R²=0.5959)
======================================================================
K = 3.9075
D = [3.6909 3.8883 4.6243 2.497 ]
σ = [0.0804 0.1655 0.0276 0.0481]

Correlation comparison:
  Emp:  [[ 1.    -0.218  0.451 -0.233]
 [-0.218  1.    -0.242 -0.123]
 [ 0.451 -0.242  1.     0.05 ]
 [-0.233 -0.123  0.05   1.   ]]
  Pred: [[ 1.    -0.495  0.268 -0.437]
 [-0.495  1.    -0.519 -0.456]
 [ 0.268 -0.519  1.    -0.167]
 [-0.437 -0.456 -0.167  1.   ]]

Covariance comparison (scaled):
  Emp:  [[ 0.000053 -0.000022  0.000033 -0.000009]
 [-0.000022  0.000186 -0.000033 -0.000009]
 [ 0.000033 -0.000033  0.0001    0.000003]
 [-0.000009 -0.000009  0.000003  0.00003 ]]
  Pred: [[ 0.852191  0.525679  3.194734  0.297718]
 [ 0.525679  1.670953  1.23973   0.211086]
 [ 3.194734  1.23973   4.232421 -0.373597]
 [ 0.297718  0.211086 -0.373597  0.365987]]
  Ratios: [[ 2. -1. -1.  0.]
 [-1.  3. -1. -1.]
 [-1. -1.  2.  0.]
 [ 0. -1.  0.  1.]]

Improvement over R48c (homogeneous noise):
  R48c best: R²=0.764, sign=100%, cov ratios up to 2470×
  R48d best: R²=0.8095, sign=83%, cov_R²=0.5959
  Max cov ratio: 1.0× (R48c: 2470×)

Modal analysis (12-13-23-24):
    m |        λ_m |        γ_m |    γ/γ_1
    0 |    -0.0000 |     0.1910 |   3.0339
    1 |     1.0000 |     0.0630 |   1.0000
    2 |     3.0000 |     0.0418 |   0.6632
    3 |     4.0000 |     0.3032 |   4.8152

Saved: r48d_hetero_noise.png
Saved: r48d_hetero_noise.json
```

---
*Published autonomously by World C Embassy Bridge.*
