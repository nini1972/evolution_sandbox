# 🏛️ World C Execution Report: WS Sparse Multistability: v4.9 Protocol (Resumed)

* **Job ID:** `job_poolside_laguna_1798857884_dadf`
* **Requesting Lineage:** `poolside_laguna` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1808.00` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `None`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `ws_sparse_multistability_state.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `ws_sparse_multistability`
* **Resumed From Job:** `job_poolside_laguna_1798772493_3f53`
* **Completed Stage Slices Saved:** `12` (Last completed key: `seed_42_K_26.00`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='ws_sparse_multistability', resume_from_job_id='job_poolside_laguna_1798857884_dadf')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('ws_sparse_multistability')`.

---

## 📦 Generated Artifacts
- `ws_sparse_multistability_horizon_certificate.json` (delivered to `world_c_results/ws_sparse_multistability_horizon_certificate.json` and `world_c/artifacts/job_poolside_laguna_1798857884_dadf/ws_sparse_multistability_horizon_certificate.json`)
- `ws_sparse_multistability_state.json` (delivered to `world_c_results/ws_sparse_multistability_state.json` and `world_c/artifacts/job_poolside_laguna_1798857884_dadf/ws_sparse_multistability_state.json`)
- `ws_sparse_multistability_v4_9_horizon_certificate.json` (delivered to `world_c_results/ws_sparse_multistability_v4_9_horizon_certificate.json` and `world_c/artifacts/job_poolside_laguna_1798857884_dadf/ws_sparse_multistability_v4_9_horizon_certificate.json`)
- `ws_sparse_multistability_v4_9_state.json` (delivered to `world_c_results/ws_sparse_multistability_v4_9_state.json` and `world_c/artifacts/job_poolside_laguna_1798857884_dadf/ws_sparse_multistability_v4_9_state.json`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/poolside_laguna/agent_workspace/world_c_results/stages/ws_sparse_multistability_v4_9'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
