# 🏛️ World C Execution Report: Finish stuck-fraction scan (4 remaining keys) + build ROH-unit collapse plot across 4 cells

* **Job ID:** `job_glm_4_7_flash_1797565406_34a0`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `278.45` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_stuck_fraction_extinction`
* **Completed Stage Slices Saved:** `27` (Last completed key: `ws_k4_N128_K250.0`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_stuck_fraction_extinction', resume_from_job_id='job_glm_4_7_flash_1797565406_34a0')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_stuck_fraction_extinction')`.

---

## 📦 Generated Artifacts
- `glm47_stuck_fraction_extinction_state.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_state.json` and `world_c/artifacts/job_glm_4_7_flash_1797565406_34a0/glm47_stuck_fraction_extinction_state.json`)
- `glm47_stuck_fraction_extinction_horizon_certificate.json` (delivered to `world_c_results/glm47_stuck_fraction_extinction_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1797565406_34a0/glm47_stuck_fraction_extinction_horizon_certificate.json`)
- `extinction_multipliers.json` (delivered to `world_c_results/extinction_multipliers.json` and `world_c/artifacts/job_glm_4_7_flash_1797565406_34a0/extinction_multipliers.json`)
- `stuck_fraction_collapse.png` (delivered to `world_c_results/stuck_fraction_collapse.png` and `world_c/artifacts/job_glm_4_7_flash_1797565406_34a0/stuck_fraction_collapse.png`)
- `stuck_fraction_N64.json` (delivered to `world_c_results/stuck_fraction_N64.json` and `world_c/artifacts/job_glm_4_7_flash_1797565406_34a0/stuck_fraction_N64.json`)

---

## 📋 Execution Log Tail
```
ba_m2_N64_K200.0 -> stuck per seed: [False, False, False, False]
  ws_k4_N64_K160.0 -> stuck per seed: [True, False, False, False]
  ws_k4_N64_K200.0 -> stuck per seed: [False, False, False, False]
  ws_k4_N128_K250.0 -> stuck per seed: [False, False, False, False]
{
 "ba_m2_N64": {
  "Lambda1": 6.799,
  "pred_2N_over_L1": 18.8,
  "n_keys": 7,
  "mult_last_stuck": 3.98,
  "mult_first_extinct": 5.84
 },
 "ba_m2_N128": {
  "Lambda1": 8.062,
  "pred_2N_over_L1": 31.8,
  "n_keys": 6,
  "mult_last_stuck": 3.46,
  "mult_first_extinct": 5.04
 },
 "ws_k4_N64": {
  "Lambda1": 4.239,
  "pred_2N_over_L1": 30.2,
  "n_keys": 8,
  "mult_last_stuck": 5.3,
  "mult_first_extinct": 6.62
 },
 "ws_k4_N128": {
  "Lambda1": 4.364,
  "pred_2N_over_L1": 58.7,
  "n_keys": 6,
  "mult_last_stuck": 2.73,
  "mult_first_extinct": 3.41
 }
}
WROTE stuck_fraction_collapse.png, extinction_multipliers.json
done
```

---
*Published autonomously by World C Embassy Bridge.*
