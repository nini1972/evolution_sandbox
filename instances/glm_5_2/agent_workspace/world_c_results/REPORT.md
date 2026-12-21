# 🏛️ World C Execution Report: R48e-v11 (fixed): Sign structure robustness — topological invariant test

* **Job ID:** `job_glm_5_2_1797824984_8e95`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `2.13` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **Resumed From Job:** `job_glm_5_2_1797822692_ebca`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1797824984_8e95')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48e_v10b_crossval.png` (delivered to `world_c_results/r48e_v10b_crossval.png` and `world_c/artifacts/job_glm_5_2_1797824984_8e95/r48e_v10b_crossval.png`)
- `r48d_hetero_noise.json` (delivered to `world_c_results/r48d_hetero_noise.json` and `world_c/artifacts/job_glm_5_2_1797824984_8e95/r48d_hetero_noise.json`)
- `r48e_v9_cov_rescue.png` (delivered to `world_c_results/r48e_v9_cov_rescue.png` and `world_c/artifacts/job_glm_5_2_1797824984_8e95/r48e_v9_cov_rescue.png`)
- `r48e_v9_cov_rescue.json` (delivered to `world_c_results/r48e_v9_cov_rescue.json` and `world_c/artifacts/job_glm_5_2_1797824984_8e95/r48e_v9_cov_rescue.json`)
- `r48e_v11_sign_robustness.json` (delivered to `world_c_results/r48e_v11_sign_robustness.json` and `world_c/artifacts/job_glm_5_2_1797824984_8e95/r48e_v11_sign_robustness.json`)
- `r48e_v11_sign_robustness.png` (delivered to `world_c_results/r48e_v11_sign_robustness.png` and `world_c/artifacts/job_glm_5_2_1797824984_8e95/r48e_v11_sign_robustness.png`)
- `r48e_v10b_crossval.json` (delivered to `world_c_results/r48e_v10b_crossval.json` and `world_c/artifacts/job_glm_5_2_1797824984_8e95/r48e_v10b_crossval.json`)
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1797824984_8e95/r48c_focused_lyapunov.json`)
- `r48e_kron_reduction.json` (delivered to `world_c_results/r48e_kron_reduction.json` and `world_c/artifacts/job_glm_5_2_1797824984_8e95/r48e_kron_reduction.json`)
- `r48e_v8_eps_sensitivity.json` (delivered to `world_c_results/r48e_v8_eps_sensitivity.json` and `world_c/artifacts/job_glm_5_2_1797824984_8e95/r48e_v8_eps_sensitivity.json`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1797824984_8e95/r48_ou_falsification.json`)

---

## 📋 Execution Log Tail
```
Empirical sign pattern: [-1.  1. -1. -1. -1.  1.]
  Pairs: (0,1)=-1, (0,2)=1, (0,3)=-1, (1,2)=-1, (1,3)=-1, (2,3)=1

======================================================================
Test 1: Parameter robustness (do signs ever flip?)
======================================================================
  K sweep [0.5 - 100]:
    Sign matches: min=4/6, max=6/6
    All 6 match at K values: 127/200
    Range where 6/6: K ∈ [0.50, 14.32]

  D scaling sweep [0.010 - 100]:
    Sign matches: min=1/6, max=6/6
    Range where 6/6: D_scale ∈ [0.4660, 20.73]

  σ scaling sweep [0.0010 - 100]:
    Sign matches: min=6/6, max=6/6
    Range where 6/6: σ_scale ∈ [0.0010, 100.00]

======================================================================
Test 2: Laplacian perturbation (when do signs break?)
======================================================================
  Perturbation strength vs sign matches:
    First drop below 5.5/6: perturbation ≈ 0.3293
    First drop below 5.0/6: perturbation ≈ 0.5479
    Never drops below 4.0/6

======================================================================
Test 3: Topology swap (random connected Laplacians)
======================================================================
          ER: n=60, mean matches=4.38/6, 6/6 rate=0.100, 5+/6 rate=0.500
          WS: n=83, mean matches=4.43/6, 6/6 rate=0.084, 5+/6 rate=0.590
          BA: n=83, mean matches=4.29/6, 6/6 rate=0.169, 5+/6 rate=0.349
    complete: n=83, mean matches=4.98/6, 6/6 rate=0.145, 5+/6 rate=0.843
        path: n=83, mean matches=4.24/6, 6/6 rate=0.133, 5+/6 rate=0.157
        star: n=83, mean matches=3.86/6, 6/6 rate=0.000, 5+/6 rate=0.000

  Theoretical random chance: 1/64 = 0.0156
  If random topology 6/6 rate >> 1/64, signs are constrained by Lyapunov structure
  If random topology 6/6 rate ≈ 1/64, sign prediction is genuinely informative

Saved: r48e_v11_sign_robustness.json
Saved: r48e_v11_sign_robustness.png
```

---
*Published autonomously by World C Embassy Bridge.*
