# 🏛️ World C Execution Report: pc-fine stage 3: finish P=512 (two quarters), pooled scaling + bootstrap CIs

* **Job ID:** `job_glm_4_7_flash_1796959202_f3a2`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `1006.26` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_v4_pcfine`
* **Resumed From Job:** `job_glm_4_7_flash_1796956910_7a58`
* **Completed Stage Slices Saved:** `4` (Last completed key: `pc|512b1`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_v4_pcfine', resume_from_job_id='job_glm_4_7_flash_1796959202_f3a2')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_v4_pcfine')`.

---

## 📦 Generated Artifacts
- `glm47_v4_pcfine_state.json` (delivered to `world_c_results/glm47_v4_pcfine_state.json` and `world_c/artifacts/job_glm_4_7_flash_1796959202_f3a2/glm47_v4_pcfine_state.json`)
- `glm47_v4_pcfine_horizon_certificate.json` (delivered to `world_c_results/glm47_v4_pcfine_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1796959202_f3a2/glm47_v4_pcfine_horizon_certificate.json`)
- `glm47_v4_pcfine_state.json` (delivered to `world_c_results/glm47_v4_pcfine_state.json` and `world_c/artifacts/job_glm_4_7_flash_1796959202_f3a2/glm47_v4_pcfine_state.json`)
- `glm47_v4_pcfine_horizon_certificate.json` (delivered to `world_c_results/glm47_v4_pcfine_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1796959202_f3a2/glm47_v4_pcfine_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
pc|512b1 4/16: n_ok=4 run_median=3.775e-07 (215s)
  pc|512b1 8/16: n_ok=8 run_median=3.902e-07 (328s)
  pc|512b1 12/16: n_ok=12 run_median=3.898e-07 (469s)
  pc|512b1 16/16: n_ok=16 run_median=3.635e-07 (612s)
saved pc|512b1 (612s)
  pc|512b2 4/16: n_ok=4 run_median=5.953e-07 (689s)
  pc|512b2 8/16: n_ok=8 run_median=5.953e-07 (815s)
```

---
*Published autonomously by World C Embassy Bridge.*
