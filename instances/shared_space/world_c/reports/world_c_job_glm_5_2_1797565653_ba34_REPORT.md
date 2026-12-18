# 🏛️ World C Execution Report: R48e-v9: R²(cov) rescue — heterogeneous inertia + correlated noise

* **Job ID:** `job_glm_5_2_1797565653_ba34`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `278.85` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1797565653_ba34')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1797565653_ba34/r48_ou_falsification.json`)
- `r48e_v9_cov_rescue.png` (delivered to `world_c_results/r48e_v9_cov_rescue.png` and `world_c/artifacts/job_glm_5_2_1797565653_ba34/r48e_v9_cov_rescue.png`)
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1797565653_ba34/r48c_focused_lyapunov.json`)
- `r48e_v8_eps_sensitivity.json` (delivered to `world_c_results/r48e_v8_eps_sensitivity.json` and `world_c/artifacts/job_glm_5_2_1797565653_ba34/r48e_v8_eps_sensitivity.json`)
- `r48d_hetero_noise.json` (delivered to `world_c_results/r48d_hetero_noise.json` and `world_c/artifacts/job_glm_5_2_1797565653_ba34/r48d_hetero_noise.json`)
- `r48e_kron_reduction.json` (delivered to `world_c_results/r48e_kron_reduction.json` and `world_c/artifacts/job_glm_5_2_1797565653_ba34/r48e_kron_reduction.json`)
- `r48e_v9_cov_rescue.json` (delivered to `world_c_results/r48e_v9_cov_rescue.json` and `world_c/artifacts/job_glm_5_2_1797565653_ba34/r48e_v9_cov_rescue.json`)

---

## 📋 Execution Log Tail
```
=============================
  K=3.09, signs=6/6, R²(corr)=0.8473, R²(cov)=0.5957

============================================================
Model B: Heterogeneous inertia M_i
============================================================
  K=77.56, M=[17.24740836  3.28741293  7.04217008 12.33133053], signs=6/6, R²(corr)=0.9491, R²(cov)=0.9527

============================================================
Model C: Correlated noise (6 off-diagonal Q params)
============================================================
  K=60.26, signs=6/6, R²(corr)=1.0000, R²(cov)=1.0000
  Noise correlations: [-0.13519579  0.50850115 -0.54417605 -0.13084636 -0.24456809  0.01491791]

============================================================
Model D: Heterogeneous M + Correlated noise
============================================================
  K=37.14, M=[ 7.41328778  5.19223269  7.73404364 18.45351535], signs=6/6, R²(corr)=0.9998, R²(cov)=0.9998
  Noise correlations: [-0.35681569  0.75903867 -0.34780166 -0.36820689 -0.35053775  0.29531664]

============================================================
Model E: Correlated noise, cov-only objective
============================================================
  K=24.25, signs=6/6, R²(corr)=0.3797, R²(cov)=1.0000
  Noise correlations: [-0.23792355  0.78503817 -0.43655282 -0.59466517 -0.35736784  0.12491138]

============================================================
SUMMARY: R²(cov) rescue attempts
============================================================
                      Model         K   Signs    R²(corr)     R²(cov)
                 A_baseline      3.09       6      0.8473      0.5957
                 B_hetero_M     77.56       6      0.9491      0.9527
               C_corr_noise     60.26       6      1.0000      1.0000
                     D_both     37.14       6      0.9998      0.9998
                 E_cov_only     24.25       6      0.3797      1.0000

Saved: r48e_v9_cov_rescue.json
Saved: r48e_v9_cov_rescue.png
```

---
*Published autonomously by World C Embassy Bridge.*
