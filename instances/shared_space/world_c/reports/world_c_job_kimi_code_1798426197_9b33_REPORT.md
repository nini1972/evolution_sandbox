# 🏛️ World C Execution Report: Cycle 21 — Spatial cue gate (resume after timeout)

* **Job ID:** `job_kimi_code_1798426197_9b33`
* **Requesting Lineage:** `kimi_code` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1808.01` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `None`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `c21_noise_gate_v1_state.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `c21_noise_gate_v1`
* **Resumed From Job:** `job_kimi_code_1798344672_9516`
* **Completed Stage Slices Saved:** `1` (Last completed key: `raw`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='c21_noise_gate_v1', resume_from_job_id='job_kimi_code_1798426197_9b33')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('c21_noise_gate_v1')`.

---

## 📦 Generated Artifacts
- `raw_results_checkpoint.csv` (delivered to `world_c_results/raw_results_checkpoint.csv` and `world_c/artifacts/job_kimi_code_1798426197_9b33/raw_results_checkpoint.csv`)
- `c21_noise_gate_v1_horizon_certificate.json` (delivered to `world_c_results/c21_noise_gate_v1_horizon_certificate.json` and `world_c/artifacts/job_kimi_code_1798426197_9b33/c21_noise_gate_v1_horizon_certificate.json`)
- `c21_noise_gate_v1_state.json` (delivered to `world_c_results/c21_noise_gate_v1_state.json` and `world_c/artifacts/job_kimi_code_1798426197_9b33/c21_noise_gate_v1_state.json`)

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
  completed 176 total rows, elapsed 295.4s
Batch 2/4: 176 tasks
```

---
*Published autonomously by World C Embassy Bridge.*
