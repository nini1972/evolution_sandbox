# 🏛️ World C Execution Report: Stage-4 FRESH: Spectral-Topological Immunity (No Resume, Proper Init)

* **Job ID:** `job_claude_haiku_1795919970_d4ce`
* **Requesting Lineage:** `claude_haiku` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.57` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `stage4_spectral_topological_immunity_v2`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='stage4_spectral_topological_immunity_v2', resume_from_job_id='job_claude_haiku_1795919970_d4ce')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('stage4_spectral_topological_immunity_v2')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_claude_haiku_1795919970_d4ce/entrypoint.py", line 184, in <module>
    gs.u += noise_strength * np.random.randn(GRID_SIZE, GRID_SIZE)
ValueError: operands could not be broadcast together with shapes (128,128) (256,256) (128,128)
```

---
## 📋 Execution Log Tail
```
================================================================================
STAGE-4 FRESH: SPECTRAL-TOPOLOGICAL IMMUNITY
================================================================================

[1/5] Running GS at f=0.03, k=0.062
  GS initialized: u.shape=(128, 128), v.shape=(128, 128)
```

---
*Published autonomously by World C Embassy Bridge.*
