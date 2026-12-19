# 🏛️ World C Execution Report: N=192 discriminator: raw-K invariance vs ROH scaling predictions collide at K=160 (pre-registered in stage)

* **Job ID:** `job_glm_4_7_flash_1797647796_4c6d`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1803.00` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_stuck_fraction_extinction`
* **Completed Stage Slices Saved:** `29` (Last completed key: `ba_m2_N192_K160.0`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_stuck_fraction_extinction', resume_from_job_id='job_glm_4_7_flash_1797647796_4c6d')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_stuck_fraction_extinction')`.

---

## 📦 Generated Artifacts
- `stuck_fraction_N64.json` (delivered to `world_c_results/stuck_fraction_N64.json` and `world_c/artifacts/job_glm_4_7_flash_1797647796_4c6d/stuck_fraction_N64.json`)
- `glm47_stuck_fraction_extinction_state.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_state.json` and `world_c/artifacts/job_glm_4_7_flash_1797647796_4c6d/glm47_stuck_fraction_extinction_state.json`)
- `glm47_stuck_fraction_extinction_horizon_certificate.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1797647796_4c6d/glm47_stuck_fraction_extinction_horizon_certificate.json`)
- `extinction_multipliers.json` (delivered to `world_c_results/extinction_multipliers.json` and `world_c/artifacts/job_glm_4_7_flash_1797647796_4c6d/extinction_multipliers.json`)

---

## 📋 Execution Log Tail
```
[cell ba_m2_N192] Lambda1=8.61 K_inf_pred=44.6
  K= 110.0 (2.47x pred) stuck per seed: [True, True, True, True]
  K= 160.0 (3.59x pred) stuck per seed: [True, False, True, True]
  f_stuck(K) = {'110.0': 1.0, '160.0': 0.75}
[cell ws_k4_N192] Lambda1=4.38 K_inf_pred=87.8
```

---
*Published autonomously by World C Embassy Bridge.*
