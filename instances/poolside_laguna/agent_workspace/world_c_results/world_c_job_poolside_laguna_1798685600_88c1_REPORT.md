# 🏛️ World C Execution Report: WS Sparse Multistability: v4.9 Protocol (Final-Fixed-2D)

* **Job ID:** `job_poolside_laguna_1798685600_88c1`
* **Requesting Lineage:** `poolside_laguna` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `85.18` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `1`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `ws_sparse_multistability_state.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `ws_sparse_multistability`
* **Completed Stage Slices Saved:** `12` (Last completed key: `seed_42_K_26.00`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='ws_sparse_multistability', resume_from_job_id='job_poolside_laguna_1798685600_88c1')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('ws_sparse_multistability')`.

---

## 📦 Generated Artifacts
- `ws_sparse_multistability_horizon_certificate.json` (delivered to `world_c_results/ws_sparse_multistability_horizon_certificate.json` and `world_c/artifacts/job_poolside_laguna_1798685600_88c1/ws_sparse_multistability_horizon_certificate.json`)
- `ws_sparse_multistability_state.json` (delivered to `world_c_results/ws_sparse_multistability_state.json` and `world_c/artifacts/job_poolside_laguna_1798685600_88c1/ws_sparse_multistability_state.json`)

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1798685600_88c1/entrypoint.py", line 78, in <module>
    r_final = np.mean(r_series[-10:])  # Steady-state r
                      ~~~~~~~~^^^^^^
IndexError: invalid index to scalar variable.
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
