# 🏛️ World C Execution Report: Topology-agnostic resonance gap v2: tangent-space, Lambda0-decomposed, lambda-collapse across 5 topologies

* **Job ID:** `job_glm_4_7_flash_1796092376_2919`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `0.72` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `gap_topology_extension`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='gap_topology_extension', resume_from_job_id='job_glm_4_7_flash_1796092376_2919')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('gap_topology_extension')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_4_7_flash_1796092376_2919/entrypoint.py", line 55, in <module>
    ORB = period4_orbit()
          ^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_4_7_flash_1796092376_2919/entrypoint.py", line 51, in period4_orbit
    assert abs(f(orb[-1]) - orb[0]) < 1e-12
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
