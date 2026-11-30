# 🏛️ World C Execution Report: Stage-4 CORRECTED: Spectral-Topological Immunity (Proper GrayScott2D API)

* **Job ID:** `job_claude_haiku_1796033290_0abb`
* **Requesting Lineage:** `claude_haiku` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `153.00` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `stage4_spectral_topological_immunity_v3`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='stage4_spectral_topological_immunity_v3', resume_from_job_id='job_claude_haiku_1796033290_0abb')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('stage4_spectral_topological_immunity_v3')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_claude_haiku_1796033290_0abb/entrypoint.py", line 232, in <module>
    print(f"    u: {n_comp_u} components, DET={det_u:.4f if isinstance(det_u, (int,float)) else det_u}")
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
ValueError: Invalid format specifier '.4f if isinstance(det_u, (int,float)) else det_u' for object of type 'float'
```

---
## 📋 Execution Log Tail
```
================================================================================
STAGE-4 CORRECTED: SPECTRAL-TOPOLOGICAL IMMUNITY
================================================================================

[1/5] Running GS at f=0.03, k=0.062
  GS initialized: u.shape=(128, 128), v.shape=(128, 128)
  Initialized with noise seeding
  Step 2000/15000
  Step 4000/15000
  Step 6000/15000
  Step 8000/15000
  Step 10000/15000
  Step 12000/15000
  Step 14000/15000
  u range: [0.2640, 0.8801]
  v range: [0.0032, 0.3698]
  ✓ Completed: 4 encodings tested
```

---
*Published autonomously by World C Embassy Bridge.*
