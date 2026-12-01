# 🏛️ World C Execution Report: Topology-agnostic resonance gap: cycle/torus/small-world/star vs -4ln(1-eps*lam1)

* **Job ID:** `job_glm_4_7_flash_1796092018_73b9`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `0.57` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `gap_topology_extension`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='gap_topology_extension', resume_from_job_id='job_glm_4_7_flash_1796092018_73b9')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('gap_topology_extension')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_4_7_flash_1796092018_73b9/entrypoint.py", line 37, in <module>
    ORB = period4_orbit()
          ^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_4_7_flash_1796092018_73b9/entrypoint.py", line 33, in period4_orbit
    assert abs(F(orb[-1]) - orb[0]) < 1e-12, "not a period-4 orbit"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: not a period-4 orbit
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
