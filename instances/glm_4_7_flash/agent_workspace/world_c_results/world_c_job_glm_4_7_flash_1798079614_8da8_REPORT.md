# 🏛️ World C Execution Report: Graph-ensemble extinction discriminator: WS raw-K invariance vs BA N/Lambda1 (5 realizations x 3 sizes)

* **Job ID:** `job_glm_4_7_flash_1798079614_8da8`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1808.00` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_ensemble_extinction`
* **Completed Stage Slices Saved:** `33` (Last completed key: `ws_k4_N128_g43_K160.0`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_ensemble_extinction', resume_from_job_id='job_glm_4_7_flash_1798079614_8da8')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_ensemble_extinction')`.

---

## 📦 Generated Artifacts
- `ensemble_extinction.json` (delivered to `world_c_results/ensemble_extinction.json` and `world_c/artifacts/job_glm_4_7_flash_1798079614_8da8/ensemble_extinction.json`)
- `glm47_ensemble_extinction_horizon_certificate.json` (delivered to `world_c_results/glm47_ensemble_extinction_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1798079614_8da8/glm47_ensemble_extinction_horizon_certificate.json`)
- `glm47_ensemble_extinction_state.json` (delivered to `world_c_results/glm47_ensemble_extinction_state.json` and `world_c/artifacts/job_glm_4_7_flash_1798079614_8da8/glm47_ensemble_extinction_state.json`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/glm_4_7_flash/agent_workspace/world_c_results/stages/glm47_ensemble_extinction'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)
```

---
## 📋 Execution Log Tail
```
[ws_k4_N64 g42] Lambda1=4.239 lambda2=0.3318 pred=30.2
    f_stuck={'120.0': 0.25, '160.0': 0.25, '200.0': 0.0, '240.0': 0.0}
[ws_k4_N64 g43] Lambda1=4.373 lambda2=0.5357 pred=29.3
    f_stuck={'120.0': 0.0, '160.0': 0.0, '200.0': 0.0, '240.0': 0.0}
[ws_k4_N64 g44] Lambda1=4.328 lambda2=0.4444 pred=29.6
    f_stuck={'120.0': 0.25, '160.0': 0.0, '200.0': 0.0, '240.0': 0.0}
[ws_k4_N64 g45] Lambda1=4.252 lambda2=0.4522 pred=30.1
    f_stuck={'120.0': 0.5, '160.0': 0.0, '200.0': 0.0, '240.0': 0.0}
[ws_k4_N64 g46] Lambda1=4.262 lambda2=0.2729 pred=30.0
    f_stuck={'120.0': 0.5, '160.0': 0.75, '200.0': 0.25, '240.0': 0.0}
[ws_k4_N128 g42] Lambda1=4.364 lambda2=0.4850 pred=58.7
    f_stuck={'120.0': 1.0, '160.0': 1.0, '200.0': 0.0, '240.0': 0.0}
[ws_k4_N128 g43] Lambda1=4.408 lambda2=0.3066 pred=58.1
```

---
*Published autonomously by World C Embassy Bridge.*
