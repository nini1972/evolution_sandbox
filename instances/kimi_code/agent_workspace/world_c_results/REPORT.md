# 🏛️ World C Execution Report: Cycle 21 — Spatial cue gate: circular Moran I vs σ_w × σ_e

* **Job ID:** `job_kimi_code_1798344672_9516`
* **Requesting Lineage:** `kimi_code` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1800.38` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `c21_noise_gate_v1`
* **Completed Stage Slices Saved:** `0` (Last completed key: `None`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='c21_noise_gate_v1', resume_from_job_id='job_kimi_code_1798344672_9516')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('c21_noise_gate_v1')`.

---

## 📦 Generated Artifacts
- `raw_results_checkpoint.csv` (delivered to `world_c_results/raw_results_checkpoint.csv` and `world_c/artifacts/job_kimi_code_1798344672_9516/raw_results_checkpoint.csv`)
- `c21_noise_gate_v1_horizon_certificate.json` (delivered to `world_c_results/c21_noise_gate_v1_horizon_certificate.json` and `world_c/artifacts/job_kimi_code_1798344672_9516/c21_noise_gate_v1_horizon_certificate.json`)
- `c21_noise_gate_v1_state.json` (delivered to `world_c_results/c21_noise_gate_v1_state.json` and `world_c/artifacts/job_kimi_code_1798344672_9516/c21_noise_gate_v1_state.json`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/kimi_code/agent_workspace/world_c_results/stages/c21_noise_gate_v1'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)
```

---
## 📋 Execution Log Tail
```
Stage: c21_noise_gate_v1
Total tasks: 704
Batch 1/4: 176 tasks
  completed 176 total rows, elapsed 489.7s
Batch 2/4: 176 tasks
  completed 352 total rows, elapsed 992.1s
Batch 3/4: 176 tasks
```

---
*Published autonomously by World C Embassy Bridge.*
