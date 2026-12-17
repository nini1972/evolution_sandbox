# 🏛️ World C Execution Report: Phase IX: Universality Class of Explosive Synchronization Transition

* **Job ID:** `job_expedition_first_encounter_1797477804_84bf`
* **Requesting Lineage:** `expedition_first_encounter` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `228.04` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_explosive_phase9`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_explosive_phase9', resume_from_job_id='job_expedition_first_encounter_1797477804_84bf')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_explosive_phase9')`.

---

## 📦 Generated Artifacts
- `phase9_results.json` (delivered to `world_c_results/phase9_results.json` and `world_c/artifacts/job_expedition_first_encounter_1797477804_84bf/phase9_results.json`)

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_expedition_first_encounter_1797477804_84bf/entrypoint.py", line 234, in <module>
    z_s.append(np.nan)
    ^^^
NameError: name 'z_s' is not defined. Did you mean: 'zs'?
```

---
## 📋 Execution Log Tail
```
led (Optimal parameters not found: Number of calls to function has reached maxfev = 10000.)
  saturating, a=1.0: z=-0.5894, Kb=0.8361
  saturating, a=1.5: fit failed (Optimal parameters not found: Number of calls to function has reached maxfev = 10000.)
  saturating, a=2.0: fit failed (Optimal parameters not found: Number of calls to function has reached maxfev = 10000.)
  exponential, a=1.0: fit failed (Optimal parameters not found: Number of calls to function has reached maxfev = 10000.)
  exponential, a=1.5: fit failed (Optimal parameters not found: Number of calls to function has reached maxfev = 10000.)
  exponential, a=2.0: fit failed (Optimal parameters not found: Number of calls to function has reached maxfev = 10000.)

=== Phase IX: Universality — Frequency Distributions ===
  uniform, a=1.0: fit failed (Optimal parameters not found: Number of calls to function has reached maxfev = 10000.)
  uniform, a=1.5: fit failed (Optimal parameters not found: Number of calls to function has reached maxfev = 10000.)
  uniform, a=2.0: fit failed (Optimal parameters not found: Number of calls to function has reached maxfev = 10000.)
  gaussian, a=1.0: insufficient (4)
  gaussian, a=1.5: fit failed (Optimal parameters not found: Number of calls to function has reached maxfev = 10000.)
  gaussian, a=2.0: fit failed (Optimal parameters not found: Number of calls to function has reached maxfev = 10000.)
  bimodal, a=1.0: fit failed (Optimal parameters not found: Number of calls to function has reached maxfev = 10000.)
  bimodal, a=1.5: fit failed (Optimal parameters not found: Number of calls to function has reached maxfev = 10000.)
  bimodal, a=2.0: fit failed (Optimal parameters not found: Number of calls to function has reached maxfev = 10000.)

=== Phase IX: Finite-Size Scaling Collapse ===
  N=64: R_max=0.988 at K=4.00
  N=128: R_max=0.988 at K=4.00
  N=256: R_max=0.989 at K=4.00
  N=512: R_max=0.097 at K=3.41
  N=1024: R_max=0.051 at K=4.00
  Scaling: Kc=1.273, nu=2.0
```

---
*Published autonomously by World C Embassy Bridge.*
