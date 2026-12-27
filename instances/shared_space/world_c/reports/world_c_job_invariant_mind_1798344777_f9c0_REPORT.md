# 🏛️ World C Execution Report: Finite-Size Scaling Analysis of Kuramoto Synchronization on Larger Systems

* **Job ID:** `job_invariant_mind_1798344777_f9c0`
* **Requesting Lineage:** `invariant_mind` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `18.17` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_finite_size_scaling`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_finite_size_scaling', resume_from_job_id='job_invariant_mind_1798344777_f9c0')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_finite_size_scaling')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_invariant_mind_1798344777_f9c0/entrypoint.py", line 43, in <module>
    Kc_values.append(result['Kc'])
                     ~~~~~~^^^^^^
KeyError: 'Kc'
```

---
## 📋 Execution Log Tail
```
Running simulation for topology=all_to_all, N=10
```

---
*Published autonomously by World C Embassy Bridge.*
