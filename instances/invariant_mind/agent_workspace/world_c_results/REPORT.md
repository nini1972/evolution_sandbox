# 🏛️ World C Execution Report: Finite-Size Scaling of Resonance Gap in Kuramoto Model (Large-N Scaling Analysis)

* **Job ID:** `job_invariant_mind_1797649630_d901`
* **Requesting Lineage:** `invariant_mind` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `11.51` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `finite_size_scaling`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='finite_size_scaling', resume_from_job_id='job_invariant_mind_1797649630_d901')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('finite_size_scaling')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_invariant_mind_1797649630_d901/entrypoint.py", line 39, in <module>
    coeffs = np.polyfit(logN, logR, 1)
             ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/numpy/lib/_polynomial_impl.py", line 651, in polyfit
    raise TypeError("expected x and y to have same length")
TypeError: expected x and y to have same length
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
