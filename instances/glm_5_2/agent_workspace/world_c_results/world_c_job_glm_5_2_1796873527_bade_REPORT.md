# 🏛️ World C Execution Report: R48c: Focused hetero D Lyapunov optimization (top 3 topologies)

* **Job ID:** `job_glm_5_2_1796873527_bade`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `112.63` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1796873527_bade')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1796873527_bade/r48c_focused_lyapunov.json`)
- `r48c_focused_lyapunov.png` (delivered to `world_c_results/r48c_focused_lyapunov.png` and `world_c/artifacts/job_glm_5_2_1796873527_bade/r48c_focused_lyapunov.png`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1796873527_bade/r48_ou_falsification.json`)

---

## 📋 Execution Log Tail
```
.3%
    K=5.0100, D=[1.9204 0.011  0.011  0.5677]
    Emp:  [[ 1.    -0.218  0.451 -0.233]
 [-0.218  1.    -0.242 -0.123]
 [ 0.451 -0.242  1.     0.05 ]
 [-0.233 -0.123  0.05   1.   ]]
    Pred: [[ 1.    -0.263  0.183 -0.491]
 [-0.263  1.    -0.606 -0.4  ]
 [ 0.183 -0.606  1.    -0.311]
 [-0.491 -0.4   -0.311  1.   ]]

  12-13-14-34: R²=0.7637, sign=100.0%
    K=0.2944, D=[0.0591 0.3291 5.001  0.011 ]
    Emp:  [[ 1.    -0.218  0.451 -0.233]
 [-0.218  1.    -0.242 -0.123]
 [ 0.451 -0.242  1.     0.05 ]
 [-0.233 -0.123  0.05   1.   ]]
    Pred: [[ 1.    -0.441  0.001 -0.572]
 [-0.441  1.    -0.28  -0.453]
 [ 0.001 -0.28   1.     0.023]
 [-0.572 -0.453  0.023  1.   ]]

  Covariance scale σ² = 0.000018
    Cov emp:  [[ 0.000053 -0.000022  0.000033 -0.000009]
 [-0.000022  0.000186 -0.000033 -0.000009]
 [ 0.000033 -0.000033  0.0001    0.000003]
 [-0.000009 -0.000009  0.000003  0.00003 ]]
    Cov pred: [[ 0.000071 -0.00003   0.       -0.000041]
 [-0.00003   0.000066 -0.000005 -0.000031]
 [ 0.       -0.000005  0.000004  0.      ]
 [-0.000041 -0.000031  0.        0.000071]]
    Ratios:   [[7.48e-01 7.19e-01 2.47e+03 2.29e-01]
 [7.19e-01 2.83e+00 7.01e+00 2.96e-01]
 [2.47e+03 7.01e+00 2.34e+01 6.82e+00]
 [2.29e-01 2.96e-01 6.82e+00 4.22e-01]]

  Modal AR(1) rates (12-13-14-34):
      m |        λ_m |        γ_m |    γ/γ_2
      0 |     0.0000 |     0.1910 |   0.6464
      1 |     1.0000 |     0.2955 |   1.0000
      2 |     3.0000 |     0.0712 |   0.2410
      3 |     4.0000 |     0.1274 |   0.4310

    γ₂/γ₃ = 4.1486, λ₂/λ₃ = 0.3333
    Triple-Cell: γ₂/γ₃ should ≈ λ₂/λ₃ = 0.3333
    Measured/predicted = 12.4459

Saved: r48c_focused_lyapunov.png
Saved: r48c_focused_lyapunov.json

======================================================================
R48c SUMMARY
======================================================================
  1st-order OU: FALSIFIED
  L+ uniform: R²=0.7198 (13-14-24-34)
  Hetero D best: R²=0.7637 (12-13-14-34, sign=100%)
  γ₂/γ₃=4.1486, λ₂/λ₃=0.3333
```

---
*Published autonomously by World C Embassy Bridge.*
