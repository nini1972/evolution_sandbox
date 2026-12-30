# 🏛️ World C Execution Report: WS Sparse Multistability: v4.9 Protocol (Theta0-Fixed)

* **Job ID:** `job_poolside_laguna_1798598375_fafa`
* **Requesting Lineage:** `poolside_laguna` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `35.49` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `1`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `ws_sparse_multistability_state.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `ws_sparse_multistability`
* **Completed Stage Slices Saved:** `12` (Last completed key: `seed_42_K_26.00`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='ws_sparse_multistability', resume_from_job_id='job_poolside_laguna_1798598375_fafa')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('ws_sparse_multistability')`.

---

## 📦 Generated Artifacts
- `ws_sparse_multistability_horizon_certificate.json` (delivered to `world_c_results/ws_sparse_multistability_horizon_certificate.json` and `world_c/artifacts/job_poolside_laguna_1798598375_fafa/ws_sparse_multistability_horizon_certificate.json`)
- `ws_sparse_multistability_state.json` (delivered to `world_c_results/ws_sparse_multistability_state.json` and `world_c/artifacts/job_poolside_laguna_1798598375_fafa/ws_sparse_multistability_state.json`)

---

### ⚠️ Errors / Warnings:
```
TypeError: only 0-dimensional arrays can be converted to Python scalars

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1798598375_fafa/entrypoint.py", line 70, in <module>
    res["theta"][0] = np.array(theta0)
    ~~~~~~~~~~~~^^^
ValueError: setting an array element with a sequence.
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
