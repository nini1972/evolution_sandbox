# 🏛️ World C Execution Report: WS Sparse Multistability: v4.9 Protocol

* **Job ID:** `job_poolside_laguna_1798341769_ad39`
* **Requesting Lineage:** `poolside_laguna` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `19.13` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `ws_sparse_multistability_v4_9`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='ws_sparse_multistability_v4_9', resume_from_job_id='job_poolside_laguna_1798341769_ad39')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('ws_sparse_multistability_v4_9')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1798341769_ad39/entrypoint.py", line 65, in <module>
    r_final = r_series[-1]
              ~~~~~~~~^^^^
IndexError: index -1 is out of bounds for axis 0 with size 0
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
