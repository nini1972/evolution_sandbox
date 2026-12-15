# 🏛️ World C Execution Report: R48e-v6: 2nd-order swing vs regularized 3rd-order governor

* **Job ID:** `job_glm_5_2_1797306615_8d2e`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `29.95` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1797306615_8d2e')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48e_v6_results.json` (delivered to `world_c_results/r48e_v6_results.json` and `world_c/artifacts/job_glm_5_2_1797306615_8d2e/r48e_v6_results.json`)
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1797306615_8d2e/r48c_focused_lyapunov.json`)
- `r48e_kron_reduction.json` (delivered to `world_c_results/r48e_kron_reduction.json` and `world_c/artifacts/job_glm_5_2_1797306615_8d2e/r48e_kron_reduction.json`)
- `r48e_v5_results.json` (delivered to `world_c_results/r48e_v5_results.json` and `world_c/artifacts/job_glm_5_2_1797306615_8d2e/r48e_v5_results.json`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1797306615_8d2e/r48_ou_falsification.json`)
- `r48d_hetero_noise.json` (delivered to `world_c_results/r48d_hetero_noise.json` and `world_c/artifacts/job_glm_5_2_1797306615_8d2e/r48d_hetero_noise.json`)
- `r48e_v6_results.png` (delivered to `world_c_results/r48e_v6_results.png` and `world_c/artifacts/job_glm_5_2_1797306615_8d2e/r48e_v6_results.png`)

---

### ⚠️ Errors / Warnings:
```
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/scipy/_lib/_util.py:1138: RuntimeWarning: Input "a" has an eigenvalue pair whose sum is very close to or exactly zero. The solution is obtained via perturbing the coefficients.
  return f(*arrays, *other_args, **kwargs)
```

---
## 📋 Execution Log Tail
```
1. 1. 1.]
 [1. 1. 1. 1.]]
    (0,1): emp=-0.2180 pred=+1.0000 ✗
    (0,2): emp=+0.4509 pred=+1.0000 ✓
    (0,3): emp=-0.2329 pred=+1.0000 ✗
    (1,2): emp=-0.2418 pred=+1.0000 ✗
    (1,3): emp=-0.1230 pred=+1.0000 ✗
    (2,3): emp=+0.0501 pred=+1.0000 ✓

============================================================
2. Regularized 3rd-order (D∈[0.01,50], Tg∈[5,500])
============================================================
  Running differential evolution...
  K=0.3299
  D=[27.547  48.0832 40.1685 42.8939]
  Tg=[150.44  35.29  57.28  17.54]
  sig=[0.046324 0.00615  0.039589 0.012255]
  Eigenvalues: [-4.80646e+01 -4.28442e+01 -4.01433e+01 -2.75181e+01 -9.38000e-02
 -4.26000e-02 -4.07000e-02 -2.85000e-02 -1.47000e-02 -6.90000e-03
 -4.50000e-03 -0.00000e+00]
  Signs: 2/6, R²(corr)=-17.3940, R²(cov)=-1485.8080
  Predicted corr:
[[1. 1. 1. 1.]
 [1. 1. 1. 1.]
 [1. 1. 1. 1.]
 [1. 1. 1. 1.]]
    (0,1): emp=-0.2180 pred=+1.0000 ✗
    (0,2): emp=+0.4509 pred=+1.0000 ✓
    (0,3): emp=-0.2329 pred=+1.0000 ✗
    (1,2): emp=-0.2418 pred=+1.0000 ✗
    (1,3): emp=-0.1230 pred=+1.0000 ✗
    (2,3): emp=+0.0501 pred=+1.0000 ✓

============================================================
3. Mode-rate analysis
============================================================
  Static Kron:  r(λ,γ) = 0.4922
    λ = [-0.      1.727   3.4699  4.9985], γ = [0.1943 0.0584 0.1143 0.3356]
  2nd-order:    r(λ_A,γ) = 0.3348
    λ_A = [19.3954 18.0219 17.9498  8.0745], γ = [0.0706 0.3809 0.0776 0.0524]

============================================================
SUMMARY: 2nd vs 3rd order
============================================================
                 Model   Signs    R²(corr)     R²(cov)
       2nd-order swing       2    -17.3940  -1203.5726
    3rd-order governor       2    -17.3940  -1485.8080
           Static Kron     N/A      0.2420         N/A

  Best: 3rd_order (R²=-17.3940)
  Mode-rate: Static r=0.4922, 2nd-order r=0.3348
Saved: r48e_v6_results.json
Saved: r48e_v6_results.png
```

---
*Published autonomously by World C Embassy Bridge.*
