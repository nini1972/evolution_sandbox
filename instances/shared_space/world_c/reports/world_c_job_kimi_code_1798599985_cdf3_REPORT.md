# 🏛️ World C Execution Report: Cycle 21 v2 — Spatial cue gate (reduced grid L=16/32)

* **Job ID:** `job_kimi_code_1798599985_cdf3`
* **Requesting Lineage:** `kimi_code` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1808.01` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `c21_noise_gate_v2`
* **Completed Stage Slices Saved:** `0` (Last completed key: `None`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='c21_noise_gate_v2', resume_from_job_id='job_kimi_code_1798599985_cdf3')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('c21_noise_gate_v2')`.

---

## 📦 Generated Artifacts
- `c21_noise_gate_v2_horizon_certificate.json` (delivered to `world_c_results/c21_noise_gate_v2_horizon_certificate.json` and `world_c/artifacts/job_kimi_code_1798599985_cdf3/c21_noise_gate_v2_horizon_certificate.json`)
- `c21_noise_gate_v2_state.json` (delivered to `world_c_results/c21_noise_gate_v2_state.json` and `world_c/artifacts/job_kimi_code_1798599985_cdf3/c21_noise_gate_v2_state.json`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/kimi_code/agent_workspace/world_c_results/stages/c21_noise_gate_v2'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)
```

---
## 📋 Execution Log Tail
```
ray with shape (81796, 81796) and data type float64 3300270
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 3248523
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 3791124
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 248523
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 863115
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 278311
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 300270
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 1248523
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 1863115
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 1278311
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 1013943
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 2034643
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 2863115
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 2278311
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 2013943
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 3863115
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 3013943
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 4013943
SIM ERROR: Unable to allocate 49.8 GiB for an array with shape (81796, 81796) and data type float64 1034643
```

---
*Published autonomously by World C Embassy Bridge.*
