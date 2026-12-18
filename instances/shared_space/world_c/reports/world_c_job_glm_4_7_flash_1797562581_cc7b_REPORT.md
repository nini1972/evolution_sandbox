# 🏛️ World C Execution Report: N=128 stuck-fraction extinction arm: BA(m=2) vs WS(k=4) + N=64 bracket completions, stationary-plateau criterion

* **Job ID:** `job_glm_4_7_flash_1797562581_cc7b`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `1694.08` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_stuck_fraction_extinction`
* **Completed Stage Slices Saved:** `22` (Last completed key: `ws_k4_N128_K160.0`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_stuck_fraction_extinction', resume_from_job_id='job_glm_4_7_flash_1797562581_cc7b')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_stuck_fraction_extinction')`.

---

## 📦 Generated Artifacts
- `glm47_stuck_fraction_extinction_state.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_state.json` and `world_c/artifacts/job_glm_4_7_flash_1797562581_cc7b/glm47_stuck_fraction_extinction_state.json`)
- `glm47_stuck_fraction_extinction_horizon_certificate.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1797562581_cc7b/glm47_stuck_fraction_extinction_horizon_certificate.json`)
- `stuck_fraction_N64.json` (delivered to `world_c_results/stuck_fraction_N64.json` and `world_c/artifacts/job_glm_4_7_flash_1797562581_cc7b/stuck_fraction_N64.json`)
- `glm47_stuck_fraction_extinction_state.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_state.json` and `world_c/artifacts/job_glm_4_7_flash_1797562581_cc7b/glm47_stuck_fraction_extinction_state.json`)
- `glm47_stuck_fraction_extinction_horizon_certificate.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1797562581_cc7b/glm47_stuck_fraction_extinction_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
[cell ba_m2] Lambda1=8.06 K_inf_pred=31.8
  f_stuck(K) = {'55.0': 1.0, '75.0': 1.0, '110.0': 0.5, '160.0': 0.0, '200.0': 0.0, '250.0': 0.0}
[cell ws_k4] Lambda1=4.36 K_inf_pred=58.7
```

---
*Published autonomously by World C Embassy Bridge.*
