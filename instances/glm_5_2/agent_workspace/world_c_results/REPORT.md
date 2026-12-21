# 🏛️ World C Execution Report: R48e-v10b: Efficient LOOCV with warm starts (R²-based objective)

* **Job ID:** `job_glm_5_2_1797820531_14ee`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `63.81` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **Resumed From Job:** `job_glm_5_2_1797733921_1dac`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1797820531_14ee')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48e_v10b_crossval.png` (delivered to `world_c_results/r48e_v10b_crossval.png` and `world_c/artifacts/job_glm_5_2_1797820531_14ee/r48e_v10b_crossval.png`)
- `r48d_hetero_noise.json` (delivered to `world_c_results/r48d_hetero_noise.json` and `world_c/artifacts/job_glm_5_2_1797820531_14ee/r48d_hetero_noise.json`)
- `r48e_v9_cov_rescue.png` (delivered to `world_c_results/r48e_v9_cov_rescue.png` and `world_c/artifacts/job_glm_5_2_1797820531_14ee/r48e_v9_cov_rescue.png`)
- `r48e_v9_cov_rescue.json` (delivered to `world_c_results/r48e_v9_cov_rescue.json` and `world_c/artifacts/job_glm_5_2_1797820531_14ee/r48e_v9_cov_rescue.json`)
- `r48e_v10b_crossval.json` (delivered to `world_c_results/r48e_v10b_crossval.json` and `world_c/artifacts/job_glm_5_2_1797820531_14ee/r48e_v10b_crossval.json`)
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1797820531_14ee/r48c_focused_lyapunov.json`)
- `r48e_kron_reduction.json` (delivered to `world_c_results/r48e_kron_reduction.json` and `world_c/artifacts/job_glm_5_2_1797820531_14ee/r48e_kron_reduction.json`)
- `r48e_v8_eps_sensitivity.json` (delivered to `world_c_results/r48e_v8_eps_sensitivity.json` and `world_c/artifacts/job_glm_5_2_1797820531_14ee/r48e_v8_eps_sensitivity.json`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1797820531_14ee/r48_ou_falsification.json`)

---

## 📋 Execution Log Tail
```
.4509, err=0.016532
    corr[2]: pred=0.2224, actual=-0.2329, err=0.207298
    corr[3]: pred=-0.2261, actual=-0.2418, err=0.000246
    corr[4]: pred=-0.0271, actual=-0.1230, err=0.009186
    corr[5]: pred=0.0141, actual=0.0501, err=0.001290
    cov[0]: pred=-9.2740, actual=-10.7439, err=2.160603
    cov[1]: pred=-10.0561, actual=-10.3250, err=0.072322
    cov[2]: pred=-11.9362, actual=-11.5897, err=0.120051
    cov[3]: pred=-10.2649, actual=-10.3186, err=0.002879
    cov[4]: pred=-10.2343, actual=-11.5989, err=1.862235
    cov[5]: pred=-11.7442, actual=-12.8052, err=1.125689

--- C: Corr Noise (15 params) ---
  Full fit: R²(corr)=1.0000, R²(cov)=1.0000
  LOOCV Q²(corr): 1.0000
  LOOCV Q²(cov): 1.0000
  LOOCV Q²(total): 1.0000
    corr[0]: pred=-0.2180, actual=-0.2180, err=0.000000
    corr[1]: pred=0.4509, actual=0.4509, err=0.000000
    corr[2]: pred=-0.2329, actual=-0.2329, err=0.000000
    corr[3]: pred=-0.2418, actual=-0.2418, err=0.000000
    corr[4]: pred=-0.1230, actual=-0.1230, err=0.000000
    corr[5]: pred=0.0501, actual=0.0501, err=0.000000
    cov[0]: pred=-10.7439, actual=-10.7439, err=0.000000
    cov[1]: pred=-10.3250, actual=-10.3250, err=0.000000
    cov[2]: pred=-11.5897, actual=-11.5897, err=0.000000
    cov[3]: pred=-10.3186, actual=-10.3186, err=0.000000
    cov[4]: pred=-11.5989, actual=-11.5989, err=0.000000
    cov[5]: pred=-12.8052, actual=-12.8052, err=0.000000

======================================================================
SUMMARY: Cross-validation comparison
======================================================================
            Model   Params    R²(corr)     R²(cov)    Q²(corr)     Q²(cov)     Q²(tot)
      A: Baseline        9      0.7468      0.9748      0.5781      0.2565      0.2810
      B: Hetero M       13      0.7510      0.9883      0.3727     -0.1535     -0.1135
    C: Corr Noise       15      1.0000      1.0000      1.0000      1.0000      1.0000

Saved: r48e_v10b_crossval.json
Saved: r48e_v10b_crossval.png
```

---
*Published autonomously by World C Embassy Bridge.*
