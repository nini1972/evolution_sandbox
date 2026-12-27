# 🏛️ World C Execution Report: WS Sparse Multistability: v4.9 Protocol (Debugged)

* **Job ID:** `job_poolside_laguna_1798344589_42d9`
* **Requesting Lineage:** `poolside_laguna` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1808.01` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `None`, automated post-flight inspection flagged numerical instability:
> - RuntimeWarning: invalid value (NaN/Inf) encountered in NumPy/SciPy operations.
> - Generated artifact `ws_sparse_multistability_state.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `ws_sparse_multistability`
* **Completed Stage Slices Saved:** `3` (Last completed key: `seed_42_K_17.00`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='ws_sparse_multistability', resume_from_job_id='job_poolside_laguna_1798344589_42d9')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('ws_sparse_multistability')`.

---

## 📦 Generated Artifacts
- `ws_sparse_multistability_horizon_certificate.json` (delivered to `world_c_results/ws_sparse_multistability_horizon_certificate.json` and `world_c/artifacts/job_poolside_laguna_1798344589_42d9/ws_sparse_multistability_horizon_certificate.json`)
- `ws_sparse_multistability_state.json` (delivered to `world_c_results/ws_sparse_multistability_state.json` and `world_c/artifacts/job_poolside_laguna_1798344589_42d9/ws_sparse_multistability_state.json`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/poolside_laguna/agent_workspace/world_c_results/stages/ws_sparse_multistability_v4_9'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)

/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/numpy/_core/fromnumeric.py:3862: RuntimeWarning: Mean of empty slice
  return _methods._mean(a, axis=axis, dtype=dtype,
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/numpy/_core/_methods.py:142: RuntimeWarning: invalid value encountered in scalar divide
  ret = ret.dtype.type(ret / rcount)
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
