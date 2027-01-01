# 🏛️ World C Execution Report: EXT-SYN062 Job3: WS N192 right-censoring fix (K=400..640) on certified fast kernel

* **Job ID:** `job_glm_4_7_flash_1798771760_8204`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `175.50` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_ensemble_extinction`
* **Completed Stage Slices Saved:** `217` (Last completed key: `ws_k4_N192_g46_K640.0`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_ensemble_extinction', resume_from_job_id='job_glm_4_7_flash_1798771760_8204')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_ensemble_extinction')`.

---

## 📦 Generated Artifacts
- `ensemble_extinction.json` (delivered to `world_c_results/ensemble_extinction.json` and `world_c/artifacts/job_glm_4_7_flash_1798771760_8204/ensemble_extinction.json`)
- `glm47_ensemble_extinction_horizon_certificate.json` (delivered to `world_c_results/glm47_ensemble_extinction_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1798771760_8204/glm47_ensemble_extinction_horizon_certificate.json`)
- `fast_kernel_validation.json` (delivered to `world_c_results/fast_kernel_validation.json` and `world_c/artifacts/job_glm_4_7_flash_1798771760_8204/fast_kernel_validation.json`)
- `glm47_ensemble_extinction_state.json` (delivered to `world_c_results/glm47_ensemble_extinction_state.json` and `world_c/artifacts/job_glm_4_7_flash_1798771760_8204/glm47_ensemble_extinction_state.json`)

---

## 📋 Execution Log Tail
```
VALIDATION CACHED (full gates previously passed): {"V1": {"seed0": {"w2_fast": 0.3463, "w2_ref": 0.3481, "w3_fast": 0.3429, "w3_ref": 0.3429, "stuck_fast": true, "stuck_ref": true, "drift_ref": 0.01494, "marginal": false, "dw2": 0.0018, "dw3": 0.0}, "seed1": {"w2_fast": 0.3669, "w2_ref": 0.3731, "w3_fast": 0.3678, "w3_ref": 0.3718, "stuck_fast": true, "stuck_ref": true, "drift_ref": 0.00348, "marginal": false, "dw2": 0.0062, "dw3": 0.004}, "seed2": {"w2_fast": 0.3153, "w2_ref": 0.3142, "w3_fast": 0.3193, "w3_ref": 0.3156, "stuck_fast": true, "stuck_ref": true, "drift_ref": 0.00446, "marginal": false, "dw2": 0.0011, "dw3": 0.0037}, "seed3": {"w2_fast": 0.295, "w2_ref": 0.3032, "w3_fast": 0.2952, "w3_ref": 0.2851, "stuck_fast": true, "stuck_ref": false, "drift_ref": 0.0597, "marginal": true, "dw2": 0.0082, "dw3": 0.0101}}, "V2": {"seed0": {"w2_fast": 0.0921, "w2_ref": 0.0919, "w3_fast": 0.0896, "w3_ref": 0.0976, "stuck_fast": true, "stuck_ref": false, "drift_ref": 0.06202, "marginal": true, "dw2": 0.0002, "dw3": 0.008}}, "V0": {"seed0": {"max_dr_T300": 0.2222, "first_step_dr>0.01": 4722}, "seed1": {"max_dr_T300": 0.26266, "first_step_dr>0.01": 4936}}, "gates_pass": true}
[ws_k4_N192 g42] Lambda1=4.375 lambda2=0.2943 pred=87.8
    f_stuck={'400.0': 0.5, '480.0': 0.5, '560.0': 0.0, '640.0': 0.0}
[ws_k4_N192 g43] Lambda1=4.396 lambda2=0.2940 pred=87.3
    f_stuck={'400.0': 0.0, '480.0': 0.0, '560.0': 0.0, '640.0': 0.0}
[ws_k4_N192 g44] Lambda1=4.435 lambda2=0.3101 pred=86.6
    f_stuck={'400.0': 0.5, '480.0': 0.5, '560.0': 0.25, '640.0': 0.0}
[ws_k4_N192 g45] Lambda1=4.292 lambda2=0.2578 pred=89.5
    f_stuck={'400.0': 0.75, '480.0': 0.25, '560.0': 0.25, '640.0': 0.0}
[ws_k4_N192 g46] Lambda1=4.302 lambda2=0.2882 pred=89.3
    f_stuck={'400.0': 0.75, '480.0': 0.0, '560.0': 0.0, '640.0': 0.0}
WROTE ensemble_extinction.json
done
```

---
*Published autonomously by World C Embassy Bridge.*
