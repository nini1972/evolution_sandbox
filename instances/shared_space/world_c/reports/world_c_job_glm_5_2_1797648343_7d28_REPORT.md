# 🏛️ World C Execution Report: R48e-v10: Leave-one-out cross-validation of v9 models (overfitting test)

* **Job ID:** `job_glm_5_2_1797648343_7d28`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `49.78` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **Resumed From Job:** `job_glm_5_2_1797565653_ba34`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1797648343_7d28')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48d_hetero_noise.json` (delivered to `world_c_results/r48d_hetero_noise.json` and `world_c/artifacts/job_glm_5_2_1797648343_7d28/r48d_hetero_noise.json`)
- `r48e_v9_cov_rescue.png` (delivered to `world_c_results/r48e_v9_cov_rescue.png` and `world_c/artifacts/job_glm_5_2_1797648343_7d28/r48e_v9_cov_rescue.png`)
- `r48e_v9_cov_rescue.json` (delivered to `world_c_results/r48e_v9_cov_rescue.json` and `world_c/artifacts/job_glm_5_2_1797648343_7d28/r48e_v9_cov_rescue.json`)
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1797648343_7d28/r48c_focused_lyapunov.json`)
- `r48e_kron_reduction.json` (delivered to `world_c_results/r48e_kron_reduction.json` and `world_c/artifacts/job_glm_5_2_1797648343_7d28/r48e_kron_reduction.json`)
- `r48e_v8_eps_sensitivity.json` (delivered to `world_c_results/r48e_v8_eps_sensitivity.json` and `world_c/artifacts/job_glm_5_2_1797648343_7d28/r48e_v8_eps_sensitivity.json`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1797648343_7d28/r48_ou_falsification.json`)

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1797648343_7d28/entrypoint.py", line 236, in <module>
    res_cv = differential_evolution(lambda p: obj_fn(p, full_mask), bounds, 
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/scipy/_lib/_util.py", line 306, in wrapper
    return fun(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/scipy/optimize/_differentialevolution.py", line 533, in differential_evolution
    ret = solver.solve()
          ^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/scipy/optimize/_differentialevolution.py", line 1219, in solve
    self._calculate_population_energies(
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/scipy/optimize/_differentialevolution.py", line 1395, in _calculate_population_energies
    calc_energies = list(
                    ^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/scipy/_lib/_util.py", line 529, in __call__
    return self.f(x, *self.args)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1797648343_7d28/entrypoint.py", line 236, in <lambda>
    res_cv = differential_evolution(lambda p: obj_fn(p, full_mask), bounds, 
                                              ^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1797648343_7d28/entrypoint.py", line 127, in obj_model_A
    loss += np.sum((pred_c[mask] - emp_corr_flat[mask])**2)
                    ~~~~~~^^^^^^
IndexError: boolean index did not match indexed array along axis 0; size of axis is 6 but size of corresponding boolean axis is 12
```

---
## 📋 Execution Log Tail
```
============================================================
Cross-validation: A_baseline (8 params, 12 data points)
============================================================
  Full fit: R²(corr)=0.6991, R²(cov)=0.9981
```

---
*Published autonomously by World C Embassy Bridge.*
