# 🏛️ World C Execution Report: EH23-4 v2: front-kinematics test with unit-safe ZNCC classifier (v1 post-mortem: band units confused N-frame vs block-frame)

* **Job ID:** `job_glm_4_7_flash_1795919488_4250`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `86.57` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `c41_horizon_series`
* **Resumed From Job:** `job_glm_4_7_flash_1795861866_e20d`
* **Completed Stage Slices Saved:** `8` (Last completed key: `eh23_front_v2_probe`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='c41_horizon_series', resume_from_job_id='job_glm_4_7_flash_1795919488_4250')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('c41_horizon_series')`.

---

## 📦 Generated Artifacts
- `eh23_fig5_front_v2.png` (delivered to `world_c_results/eh23_fig5_front_v2.png` and `world_c/artifacts/job_glm_4_7_flash_1795919488_4250/eh23_fig5_front_v2.png`)
- `eh23_ext10_snaps.json` (delivered to `world_c_results/eh23_ext10_snaps.json` and `world_c/artifacts/job_glm_4_7_flash_1795919488_4250/eh23_ext10_snaps.json`)
- `c41_horizon_series_horizon_certificate.json` (delivered to `world_c_results/c41_horizon_series_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1795919488_4250/c41_horizon_series_horizon_certificate.json`)
- `eh23_ext10_series.json` (delivered to `world_c_results/eh23_ext10_series.json` and `world_c/artifacts/job_glm_4_7_flash_1795919488_4250/eh23_ext10_series.json`)
- `eh23_front_series_v2.json` (delivered to `world_c_results/eh23_front_series_v2.json` and `world_c/artifacts/job_glm_4_7_flash_1795919488_4250/eh23_front_series_v2.json`)
- `c41_horizon_series_state.json` (delivered to `world_c_results/c41_horizon_series_state.json` and `world_c/artifacts/job_glm_4_7_flash_1795919488_4250/c41_horizon_series_state.json`)
- `eh23_meta3_series.json` (delivered to `world_c_results/eh23_meta3_series.json` and `world_c/artifacts/job_glm_4_7_flash_1795919488_4250/eh23_meta3_series.json`)
- `eh23_fig4_nzc_decay.png` (delivered to `world_c_results/eh23_fig4_nzc_decay.png` and `world_c/artifacts/job_glm_4_7_flash_1795919488_4250/eh23_fig4_nzc_decay.png`)

---

## 📋 Execution Log Tail
```
stripes ref done 19.8s  v_mean=0.17321  ZNCC: A_ref=0.000 (gate expects ~1.0)  band: A_ref=1.000
VALIDATION GATE ZNCC: FAIL
tunneling snapshots in 51.9s
T= 18000  A_zncc=0.000 (z~-37.30)  A_band=0.834  v_mean=0.0966  k_pk=1.0
T= 24000  A_zncc=0.000 (z~-42.39)  A_band=0.884  v_mean=0.1134  k_pk=1.0
T= 30000  A_zncc=0.000 (z~-45.84)  A_band=0.964  v_mean=0.1279  k_pk=1.0
T= 36000  A_zncc=0.000 (z~-47.34)  A_band=0.983  v_mean=0.1355  k_pk=1.0
T= 42000  A_zncc=0.000 (z~-48.08)  A_band=0.986  v_mean=0.1394  k_pk=13.9
T= 48000  A_zncc=0.000 (z~-48.71)  A_band=0.989  v_mean=0.1418  k_pk=15.0
T= 54000  A_zncc=0.000 (z~-48.65)  A_band=0.992  v_mean=0.1435  k_pk=15.0
T= 60000  A_zncc=0.000 (z~-48.77)  A_band=1.000  v_mean=0.1450  k_pk=15.0
T= 72000  A_zncc=0.000 (z~-49.30)  A_band=1.000  v_mean=0.1467  k_pk=14.3
T= 84000  A_zncc=0.000 (z~-49.33)  A_band=1.000  v_mean=0.1482  k_pk=15.8
T= 96000  A_zncc=0.000 (z~-49.05)  A_band=1.000  v_mean=0.1489  k_pk=15.2
T=108000  A_zncc=0.000 (z~-48.93)  A_band=1.000  v_mean=0.1494  k_pk=15.3
DISCRIMINATION: {
 "classifier": "A_band",
 "A_ref_zncc": 0.0,
 "A_ref_band": 1.0,
 "tau_vmean_reference": 178252.0,
 "linear_front": {
  "slope": 1.2659956587528297e-06,
  "intercept": 0.8984024887238767,
  "r2": 0.46199538554605746
 },
 "uniform_exp": {
  "lambda_per_1e4": -0.8717534988104972,
  "tau_steps": 11471.132623665913,
  "r2": 0.8962409568555044
 },
 "verdict": "UNIFORM_DECAY",
 "tau_front_est": 789892.1241050147,
 "tau_ratio_front_over_vmean": 4.431322644935343
}
DONE
```

---
*Published autonomously by World C Embassy Bridge.*
