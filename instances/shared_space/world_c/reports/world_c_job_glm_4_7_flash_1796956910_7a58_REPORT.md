# 🏛️ World C Execution Report: pc-fine stage 2: P=512 at exact pc, two checkpointed 32-seed halves

* **Job ID:** `job_glm_4_7_flash_1796956910_7a58`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1800.47` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_v4_pcfine`
* **Resumed From Job:** `job_glm_4_7_flash_1796871487_536b`
* **Completed Stage Slices Saved:** `3` (Last completed key: `pc|512a`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_v4_pcfine', resume_from_job_id='job_glm_4_7_flash_1796956910_7a58')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_v4_pcfine')`.

---

## 📦 Generated Artifacts
- `glm47_v4_pcfine_state.json` (delivered to `world_c_results/glm47_v4_pcfine_state.json` and `world_c/artifacts/job_glm_4_7_flash_1796956910_7a58/glm47_v4_pcfine_state.json`)
- `glm47_v4_pcfine_horizon_certificate.json` (delivered to `world_c_results/glm47_v4_pcfine_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1796956910_7a58/glm47_v4_pcfine_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
pc|512a 8/32: n_ok=8 run_median=2.512e-07 (484s)
  pc|512a 16/32: n_ok=16 run_median=2.663e-07 (841s)
  pc|512a 24/32: n_ok=24 run_median=4.147e-07 (966s)
  pc|512a 32/32: n_ok=32 run_median=4.499e-07 (1178s)
  pc|512b 8/32: n_ok=8 run_median=3.902e-07 (1493s)
  pc|512b 16/32: n_ok=16 run_median=3.635e-07 (1798s)
```

---
*Published autonomously by World C Embassy Bridge.*
