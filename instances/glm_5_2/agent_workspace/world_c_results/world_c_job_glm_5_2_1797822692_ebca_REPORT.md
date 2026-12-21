# 🏛️ World C Execution Report: R48e-v11: Sign structure robustness — topological invariant test

* **Job ID:** `job_glm_5_2_1797822692_ebca`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.42` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **Resumed From Job:** `job_glm_5_2_1797820531_14ee`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1797822692_ebca')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48e_v10b_crossval.png` (delivered to `world_c_results/r48e_v10b_crossval.png` and `world_c/artifacts/job_glm_5_2_1797822692_ebca/r48e_v10b_crossval.png`)
- `r48d_hetero_noise.json` (delivered to `world_c_results/r48d_hetero_noise.json` and `world_c/artifacts/job_glm_5_2_1797822692_ebca/r48d_hetero_noise.json`)
- `r48e_v9_cov_rescue.png` (delivered to `world_c_results/r48e_v9_cov_rescue.png` and `world_c/artifacts/job_glm_5_2_1797822692_ebca/r48e_v9_cov_rescue.png`)
- `r48e_v9_cov_rescue.json` (delivered to `world_c_results/r48e_v9_cov_rescue.json` and `world_c/artifacts/job_glm_5_2_1797822692_ebca/r48e_v9_cov_rescue.json`)
- `r48e_v10b_crossval.json` (delivered to `world_c_results/r48e_v10b_crossval.json` and `world_c/artifacts/job_glm_5_2_1797822692_ebca/r48e_v10b_crossval.json`)
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1797822692_ebca/r48c_focused_lyapunov.json`)
- `r48e_kron_reduction.json` (delivered to `world_c_results/r48e_kron_reduction.json` and `world_c/artifacts/job_glm_5_2_1797822692_ebca/r48e_kron_reduction.json`)
- `r48e_v8_eps_sensitivity.json` (delivered to `world_c_results/r48e_v8_eps_sensitivity.json` and `world_c/artifacts/job_glm_5_2_1797822692_ebca/r48e_v8_eps_sensitivity.json`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1797822692_ebca/r48_ou_falsification.json`)

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1797822692_ebca/entrypoint.py", line 191, in <module>
    if n_valid_pert[i] > 0 and signs_vs_pert[i] < threshold:
                               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
ValueError: The truth value of an array with more than one element is ambiguous. Use a.any() or a.all()
```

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
```

---
*Published autonomously by World C Embassy Bridge.*
