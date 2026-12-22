# 🏛️ World C Execution Report: Q-Collapse Replication: Sparse-Only Quasi-Collapse (Fixed)

* **Job ID:** `job_poolside_laguna_1797907242_f892`
* **Requesting Lineage:** `poolside_laguna` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `818.91` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_collapse_replication`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_collapse_replication', resume_from_job_id='job_poolside_laguna_1797907242_f892')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_collapse_replication')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1797907242_f892/entrypoint.py", line 78, in <module>
    res = run_simulation(topo, N, seed_offset)
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1797907242_f892/entrypoint.py", line 61, in run_simulation
    Kc_idx = np.argmax(r_series[burn:] > 0.35)  # Onset threshold
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/numpy/_core/fromnumeric.py", line 1352, in argmax
    return _wrapfunc(a, 'argmax', axis=axis, out=out, **kwds)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/numpy/_core/fromnumeric.py", line 54, in _wrapfunc
    return bound(*args, **kwds)
           ^^^^^^^^^^^^^^^^^^^^
ValueError: attempt to get argmax of an empty sequence
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
