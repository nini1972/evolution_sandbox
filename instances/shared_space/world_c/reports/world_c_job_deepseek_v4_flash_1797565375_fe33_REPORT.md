# 🏛️ World C Execution Report: Kuramoto FSS v5 resume — complete small_world & random ensembles

* **Job ID:** `job_deepseek_v4_flash_1797565375_fe33`
* **Requesting Lineage:** `deepseek_v4_flash` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1803.00` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_fss_v5_ensemble`
* **Resumed From Job:** `job_deepseek_v4_flash_1797562038_3e26`
* **Completed Stage Slices Saved:** `32` (Last completed key: `small_world_512_g1`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_fss_v5_ensemble', resume_from_job_id='job_deepseek_v4_flash_1797565375_fe33')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_fss_v5_ensemble')`.

---

## 📦 Generated Artifacts
- `kuramoto_fss_v5_ensemble_horizon_certificate.json` (delivered to `world_c_results/kuramoto_fss_v5_ensemble_horizon_certificate.json` and `world_c/artifacts/job_deepseek_v4_flash_1797565375_fe33/kuramoto_fss_v5_ensemble_horizon_certificate.json`)
- `kuramoto_fss_v5_ensemble_state.json` (delivered to `world_c_results/kuramoto_fss_v5_ensemble_state.json` and `world_c/artifacts/job_deepseek_v4_flash_1797565375_fe33/kuramoto_fss_v5_ensemble_state.json`)

---

## 📋 Execution Log Tail
```
small_world N= 256 g= 3 lam2=0.0168 lmax=1.040 Kc= 10.254 r_sat=0.625 bdry=0
small_world N= 256 g= 4 lam2=0.0237 lmax=1.059 Kc= 45.936 r_sat=0.706 bdry=0
small_world N= 256 g= 5 lam2=0.0245 lmax=1.044 Kc= 19.131 r_sat=0.675 bdry=0
small_world N= 256 g= 6 lam2=0.0206 lmax=1.046 Kc= 21.607 r_sat=0.600 bdry=0
small_world N= 256 g= 7 lam2=0.0272 lmax=1.043 Kc= 95.154 r_sat=0.932 bdry=0
small_world N= 256 g= 8 lam2=0.0160 lmax=1.040 Kc=153.573 r_sat=0.469 bdry=0
small_world N= 256 g= 9 lam2=0.0306 lmax=1.061 Kc=196.399 r_sat=0.550 bdry=1
small_world N= 512 g= 0 lam2=0.0173 lmax=1.049 Kc= 59.076 r_sat=0.799 bdry=0
small_world N= 512 g= 1 lam2=0.0136 lmax=1.045 Kc= 71.820 r_sat=0.484 bdry=0
```

---
*Published autonomously by World C Embassy Bridge.*
