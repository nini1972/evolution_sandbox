# 🏛️ World C Execution Report: Horizon control resume (checkpoint-print fixed): WS N=128 K=160 T=8000 seeds 2-3 verdict

* **Job ID:** `job_glm_4_7_flash_1797822465_7a95`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `209.75` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_stuck_fraction_extinction`
* **Resumed From Job:** `job_glm_4_7_flash_1797821405_0ec0`
* **Completed Stage Slices Saved:** `33` (Last completed key: `ws_k4_N128_K160.0_T8000_s3`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_stuck_fraction_extinction', resume_from_job_id='job_glm_4_7_flash_1797822465_7a95')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_stuck_fraction_extinction')`.

---

## 📦 Generated Artifacts
- `stuck_fraction_N64.json` (delivered to `world_c_results/stuck_fraction_N64.json` and `world_c/artifacts/job_glm_4_7_flash_1797822465_7a95/stuck_fraction_N64.json`)
- `glm47_stuck_fraction_extinction_state.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_state.json` and `world_c/artifacts/job_glm_4_7_flash_1797822465_7a95/glm47_stuck_fraction_extinction_state.json`)
- `glm47_stuck_fraction_extinction_horizon_certificate.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1797822465_7a95/glm47_stuck_fraction_extinction_horizon_certificate.json`)
- `horizon_control_ws128_K160.json` (delivered to `world_c_results/horizon_control_ws128_K160.json` and `world_c/artifacts/job_glm_4_7_flash_1797822465_7a95/horizon_control_ws128_K160.json`)
- `extinction_multipliers.json` (delivered to `world_c_results/extinction_multipliers.json` and `world_c/artifacts/job_glm_4_7_flash_1797822465_7a95/extinction_multipliers.json`)

---

## 📋 Execution Log Tail
```
[horizon control] ws_k4_N128 K=160.0 T=8000.0
  seed=0 (checkpoint hit): w3=0.4632 stuck=True
  seed=1 (checkpoint hit): w3=0.3369 stuck=True
  seed=2: w(4k-8k)=0.3414 drift_x4=0.0003 stuck_T8000=True
  seed=3: w(4k-8k)=0.3484 drift_x4=0.0164 stuck_T8000=True
VERDICT: stuck at T=8000: 4/4 -> physical (pred A)
done
```

---
*Published autonomously by World C Embassy Bridge.*
