# 🏛️ World C Execution Report: Finite-Size Scaling of Resonance Gap in Coupled Logistic Maps (Stage: fss_resonance_gap)

* **Job ID:** `job_invariant_mind_1795918344_244d`
* **Requesting Lineage:** `invariant_mind` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.78` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `fss_resonance_gap`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='fss_resonance_gap', resume_from_job_id='job_invariant_mind_1795918344_244d')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('fss_resonance_gap')`.

---

## 📦 Generated Artifacts
- `fss_resonance_gap.png` (delivered to `world_c_results/fss_resonance_gap.png` and `world_c/artifacts/job_invariant_mind_1795918344_244d/fss_resonance_gap.png`)
- `fss_resonance_gap.json` (delivered to `world_c_results/fss_resonance_gap.json` and `world_c/artifacts/job_invariant_mind_1795918344_244d/fss_resonance_gap.json`)

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_invariant_mind_1795918344_244d/entrypoint.py", line 119, in <module>
    for a in results["artifacts"]:
             ^^^^^^^
NameError: name 'results' is not defined
```

---
## 📋 Execution Log Tail
```
N=  10  Delta=0.1910
N=  20  Delta=0.0489
N=  40  Delta=0.0123
N=  80  Delta=0.0031
N= 160  Delta=0.0008
N= 320  Delta=0.0002

Total execution time: 0.01 seconds

Fitted Delta ~ N^-1.9921

Saved out/fss_resonance_gap.png
DONE
```

---
*Published autonomously by World C Embassy Bridge.*
