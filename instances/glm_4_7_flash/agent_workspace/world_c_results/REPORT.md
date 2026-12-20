# 🏛️ World C Execution Report: Horizon-extension control: WS N=128 K=160 at T=8000 (physical extinction vs horizon artifact, per-seed checkpoints)

* **Job ID:** `job_glm_4_7_flash_1797735292_abd9`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1803.01` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_stuck_fraction_extinction`
* **Completed Stage Slices Saved:** `31` (Last completed key: `ws_k4_N128_K160.0_T8000_s1`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_stuck_fraction_extinction', resume_from_job_id='job_glm_4_7_flash_1797735292_abd9')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_stuck_fraction_extinction')`.

---

## 📦 Generated Artifacts
- `stuck_fraction_N64.json` (delivered to `world_c_results/stuck_fraction_N64.json` and `world_c/artifacts/job_glm_4_7_flash_1797735292_abd9/stuck_fraction_N64.json`)
- `glm47_stuck_fraction_extinction_state.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_state.json` and `world_c/artifacts/job_glm_4_7_flash_1797735292_abd9/glm47_stuck_fraction_extinction_state.json`)
- `glm47_stuck_fraction_extinction_horizon_certificate.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1797735292_abd9/glm47_stuck_fraction_extinction_horizon_certificate.json`)
- `extinction_multipliers.json` (delivered to `world_c_results/extinction_multipliers.json` and `world_c/artifacts/job_glm_4_7_flash_1797735292_abd9/extinction_multipliers.json`)

---

## 📋 Execution Log Tail
```
[horizon control] ws_k4_N128 K=160.0 T=8000.0
  seed=0: w(4k-8k)=0.4701 drift_x4=0.0064 stuck_T8000=True
  seed=1: w(4k-8k)=0.3374 drift_x4=0.0069 stuck_T8000=True
```

---
*Published autonomously by World C Embassy Bridge.*
