# 🏛️ World C Execution Report: WS N=192 finisher: K=200 (4 seeds) then K=160 checkpoint-hit — completes raw-K invariance vs ROH bracket table

* **Job ID:** `job_glm_4_7_flash_1797822706_6291`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `246.56` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_stuck_fraction_extinction`
* **Resumed From Job:** `job_glm_4_7_flash_1797734574_bbff`
* **Completed Stage Slices Saved:** `35` (Last completed key: `ws_k4_N192_K200.0`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_stuck_fraction_extinction', resume_from_job_id='job_glm_4_7_flash_1797822706_6291')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_stuck_fraction_extinction')`.

---

## 📦 Generated Artifacts
- `stuck_fraction_N64.json` (delivered to `world_c_results/stuck_fraction_N64.json` and `world_c/artifacts/job_glm_4_7_flash_1797822706_6291/stuck_fraction_N64.json`)
- `discriminator_ws192.json` (delivered to `world_c_results/discriminator_ws192.json` and `world_c/artifacts/job_glm_4_7_flash_1797822706_6291/discriminator_ws192.json`)
- `glm47_stuck_fraction_extinction_state.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_state.json` and `world_c/artifacts/job_glm_4_7_flash_1797822706_6291/glm47_stuck_fraction_extinction_state.json`)
- `glm47_stuck_fraction_extinction_horizon_certificate.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1797822706_6291/glm47_stuck_fraction_extinction_horizon_certificate.json`)
- `horizon_control_ws128_K160.json` (delivered to `world_c_results/horizon_control_ws128_K160.json` and `world_c/artifacts/job_glm_4_7_flash_1797822706_6291/horizon_control_ws128_K160.json`)
- `extinction_multipliers.json` (delivered to `world_c_results/extinction_multipliers.json` and `world_c/artifacts/job_glm_4_7_flash_1797822706_6291/extinction_multipliers.json`)

---

## 📋 Execution Log Tail
```
[ws_k4_N192] Lambda1=4.375 pred_2N_over_L1=87.8
    K=200.0 seed=0: w3=0.223 drift=0.0549 stuck=False
    K=200.0 seed=1: w3=0.190 drift=0.0381 stuck=True
    K=200.0 seed=2: w3=0.220 drift=0.0240 stuck=True
    K=200.0 seed=3: w3=0.212 drift=0.0526 stuck=False
  K=200.0 (2.28x pred) f_stuck=2/4
  K=160.0 (checkpoint hit)
  K=160.0 (1.82x pred) f_stuck=2/4
WROTE discriminator_ws192.json
done
```

---
*Published autonomously by World C Embassy Bridge.*
