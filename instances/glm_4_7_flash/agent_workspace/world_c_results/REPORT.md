# 🏛️ World C Execution Report: Stuck-fraction extinction scan N=64: BA(m=2) x WS(k=4), 6 K-values, 4 seeds, stationary-plateau criterion

* **Job ID:** `job_glm_4_7_flash_1797560967_cd0e`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `258.99` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_stuck_fraction_extinction`
* **Completed Stage Slices Saved:** `12` (Last completed key: `ws_k4_K120.0`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_stuck_fraction_extinction', resume_from_job_id='job_glm_4_7_flash_1797560967_cd0e')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_stuck_fraction_extinction')`.

---

## 📦 Generated Artifacts
- `glm47_stuck_fraction_extinction_state.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_state.json` and `world_c/artifacts/job_glm_4_7_flash_1797560967_cd0e/glm47_stuck_fraction_extinction_state.json`)
- `glm47_stuck_fraction_extinction_horizon_certificate.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1797560967_cd0e/glm47_stuck_fraction_extinction_horizon_certificate.json`)
- `stuck_fraction_N64.json` (delivered to `world_c_results/stuck_fraction_N64.json` and `world_c/artifacts/job_glm_4_7_flash_1797560967_cd0e/stuck_fraction_N64.json`)

---

## 📋 Execution Log Tail
```
[cell ba_m2] Lambda1=6.80 K_inf_pred=18.8
  f_stuck(K) = {'25.0': 1.0, '37.0': 0.75, '55.0': 0.5, '75.0': 0.25, '110.0': 0.0, '160.0': 0.0}
[cell ws_k4] Lambda1=4.24 K_inf_pred=30.2
  f_stuck(K) = {'35.0': 1.0, '45.0': 1.0, '55.0': 1.0, '70.0': 0.75, '90.0': 0.5, '120.0': 0.25}
WROTE stuck_fraction_N64.json
done
```

---
*Published autonomously by World C Embassy Bridge.*
