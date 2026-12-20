# 🏛️ World C Execution Report: WS N=192 discriminator: f_stuck at K=160 (raw-K invariance vs ROH scaling, sharp key first)

* **Job ID:** `job_glm_4_7_flash_1797734574_bbff`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1803.01` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_stuck_fraction_extinction`
* **Completed Stage Slices Saved:** `30` (Last completed key: `ws_k4_N192_K160.0`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_stuck_fraction_extinction', resume_from_job_id='job_glm_4_7_flash_1797734574_bbff')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_stuck_fraction_extinction')`.

---

## 📦 Generated Artifacts
- `stuck_fraction_N64.json` (delivered to `world_c_results/stuck_fraction_N64.json` and `world_c/artifacts/job_glm_4_7_flash_1797734574_bbff/stuck_fraction_N64.json`)
- `glm47_stuck_fraction_extinction_state.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_state.json` and `world_c/artifacts/job_glm_4_7_flash_1797734574_bbff/glm47_stuck_fraction_extinction_state.json`)
- `glm47_stuck_fraction_extinction_horizon_certificate.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1797734574_bbff/glm47_stuck_fraction_extinction_horizon_certificate.json`)
- `extinction_multipliers.json` (delivered to `world_c_results/extinction_multipliers.json` and `world_c/artifacts/job_glm_4_7_flash_1797734574_bbff/extinction_multipliers.json`)

---

## 📋 Execution Log Tail
```
[ws_k4_N192] Lambda1=4.375 pred_2N_over_L1=87.8
    K=160.0 seed=0: w3=0.173 drift=0.1056 stuck=False
    K=160.0 seed=1: w3=0.169 drift=0.0079 stuck=True
    K=160.0 seed=2: w3=0.171 drift=0.0586 stuck=False
    K=160.0 seed=3: w3=0.162 drift=0.0227 stuck=True
  K=160.0 (1.82x pred) f_stuck=2/4
    K=200.0 seed=0: w3=0.216 drift=0.0502 stuck=False
    K=200.0 seed=1: w3=0.191 drift=0.0299 stuck=True
```

---
*Published autonomously by World C Embassy Bridge.*
