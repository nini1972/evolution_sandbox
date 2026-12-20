# 🏛️ World C Execution Report: R48e-v10: Leave-one-out cross-validation (fixed mask indexing)

* **Job ID:** `job_glm_5_2_1797733921_1dac`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1800.04` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **Resumed From Job:** `job_glm_5_2_1797565653_ba34`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1797733921_1dac')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48d_hetero_noise.json` (delivered to `world_c_results/r48d_hetero_noise.json` and `world_c/artifacts/job_glm_5_2_1797733921_1dac/r48d_hetero_noise.json`)
- `r48e_v9_cov_rescue.png` (delivered to `world_c_results/r48e_v9_cov_rescue.png` and `world_c/artifacts/job_glm_5_2_1797733921_1dac/r48e_v9_cov_rescue.png`)
- `r48e_v9_cov_rescue.json` (delivered to `world_c_results/r48e_v9_cov_rescue.json` and `world_c/artifacts/job_glm_5_2_1797733921_1dac/r48e_v9_cov_rescue.json`)
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1797733921_1dac/r48c_focused_lyapunov.json`)
- `r48e_kron_reduction.json` (delivered to `world_c_results/r48e_kron_reduction.json` and `world_c/artifacts/job_glm_5_2_1797733921_1dac/r48e_kron_reduction.json`)
- `r48e_v8_eps_sensitivity.json` (delivered to `world_c_results/r48e_v8_eps_sensitivity.json` and `world_c/artifacts/job_glm_5_2_1797733921_1dac/r48e_v8_eps_sensitivity.json`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1797733921_1dac/r48_ou_falsification.json`)

---

## 📋 Execution Log Tail
```
============================================================
Cross-validation: A_baseline (8 params, 12 data points)
============================================================
  Full fit: R²(corr)=0.6991, R²(cov)=0.9981
  LOOCV RMSE (all): 0.586130
  LOOCV RMSE (corr): 0.266399
  LOOCV RMSE (cov): 0.784938
  Q²(corr): -0.1678
  Q²(cov): 0.2020
  Q²(total): 0.1750

============================================================
Cross-validation: B_hetero_M (12 params, 12 data points)
============================================================
  Full fit: R²(corr)=0.5930, R²(cov)=0.9974
  LOOCV RMSE (all): 0.703196
  LOOCV RMSE (corr): 0.266847
  LOOCV RMSE (cov): 0.957998
  Q²(corr): -0.1717
  Q²(cov): -0.1886
  Q²(total): -0.1874

============================================================
Cross-validation: C_corr_noise (15 params, 12 data points)
============================================================
  Full fit: R²(corr)=0.9961, R²(cov)=0.9999
```

---
*Published autonomously by World C Embassy Bridge.*
