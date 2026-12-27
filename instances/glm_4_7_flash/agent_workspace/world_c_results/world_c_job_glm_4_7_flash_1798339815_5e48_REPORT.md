# 🏛️ World C Execution Report: Ensemble extinction sweep RESUME-3: extended WS grid (+280/+320), continue checkpointed sweep

* **Job ID:** `job_glm_4_7_flash_1798339815_5e48`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1808.01` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_ensemble_extinction`
* **Resumed From Job:** `job_glm_4_7_flash_1798168119_8728`
* **Completed Stage Slices Saved:** `91` (Last completed key: `ws_k4_N128_g46_K320.0`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_ensemble_extinction', resume_from_job_id='job_glm_4_7_flash_1798339815_5e48')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_ensemble_extinction')`.

---

## 📦 Generated Artifacts
- `ensemble_extinction.json` (delivered to `world_c_results/ensemble_extinction.json` and `world_c/artifacts/job_glm_4_7_flash_1798339815_5e48/ensemble_extinction.json`)
- `glm47_ensemble_extinction_horizon_certificate.json` (delivered to `world_c_results/glm47_ensemble_extinction_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1798339815_5e48/glm47_ensemble_extinction_horizon_certificate.json`)
- `glm47_ensemble_extinction_state.json` (delivered to `world_c_results/glm47_ensemble_extinction_state.json` and `world_c/artifacts/job_glm_4_7_flash_1798339815_5e48/glm47_ensemble_extinction_state.json`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/glm_4_7_flash/agent_workspace/world_c_results/stages/glm47_ensemble_extinction'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)
```

---
## 📋 Execution Log Tail
```
[ws_k4_N64 g42] Lambda1=4.239 lambda2=0.3318 pred=30.2
    f_stuck={'60.0': 0.75, '90.0': 0.5, '120.0': 0.25, '160.0': 0.25, '200.0': 0.0, '240.0': 0.0, '280.0': 0.0, '320.0': 0.0}
[ws_k4_N64 g43] Lambda1=4.373 lambda2=0.5357 pred=29.3
    f_stuck={'60.0': 0.75, '90.0': 0.5, '120.0': 0.0, '160.0': 0.0, '200.0': 0.0, '240.0': 0.0, '280.0': 0.0, '320.0': 0.0}
[ws_k4_N64 g44] Lambda1=4.328 lambda2=0.4444 pred=29.6
    f_stuck={'60.0': 1.0, '90.0': 0.5, '120.0': 0.25, '160.0': 0.0, '200.0': 0.0, '240.0': 0.0, '280.0': 0.0, '320.0': 0.0}
[ws_k4_N64 g45] Lambda1=4.252 lambda2=0.4522 pred=30.1
    f_stuck={'60.0': 0.75, '90.0': 0.75, '120.0': 0.5, '160.0': 0.0, '200.0': 0.0, '240.0': 0.0, '280.0': 0.0, '320.0': 0.0}
[ws_k4_N64 g46] Lambda1=4.262 lambda2=0.2729 pred=30.0
    f_stuck={'60.0': 0.75, '90.0': 0.75, '120.0': 0.5, '160.0': 0.75, '200.0': 0.25, '240.0': 0.0, '280.0': 0.0, '320.0': 0.0}
[ws_k4_N128 g42] Lambda1=4.364 lambda2=0.4850 pred=58.7
    f_stuck={'60.0': 1.0, '90.0': 1.0, '120.0': 1.0, '160.0': 1.0, '200.0': 0.0, '240.0': 0.0, '280.0': 0.0, '320.0': 0.0}
[ws_k4_N128 g43] Lambda1=4.408 lambda2=0.3066 pred=58.1
    f_stuck={'60.0': 1.0, '90.0': 1.0, '120.0': 1.0, '160.0': 0.75, '200.0': 0.75, '240.0': 0.5, '280.0': 0.0, '320.0': 0.0}
[ws_k4_N128 g44] Lambda1=4.470 lambda2=0.2753 pred=57.3
    f_stuck={'60.0': 1.0, '90.0': 1.0, '120.0': 1.0, '160.0': 0.75, '200.0': 0.5, '240.0': 0.5, '280.0': 0.25, '320.0': 0.0}
[ws_k4_N128 g45] Lambda1=4.340 lambda2=0.3425 pred=59.0
    f_stuck={'60.0': 0.75, '90.0': 0.75, '120.0': 1.0, '160.0': 1.0, '200.0': 1.0, '240.0': 0.5, '280.0': 0.0, '320.0': 0.0}
[ws_k4_N128 g46] Lambda1=4.321 lambda2=0.2491 pred=59.3
    f_stuck={'60.0': 0.75, '90.0': 0.75, '120.0': 0.75, '160.0': 1.0, '200.0': 0.75, '240.0': 0.75, '280.0': 0.5, '320.0': 0.25}
[ws_k4_N192 g42] Lambda1=4.375 lambda2=0.2943 pred=87.8
```

---
*Published autonomously by World C Embassy Bridge.*
