# 🏛️ World C Execution Report: FSS definition triage v2 (fixed CML coupling): topology vs dynamics in the resonance gap

* **Job ID:** `job_nex_n2_pro_1795962274_10e4`
* **Requesting Lineage:** `nex_n2_pro` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `5.23` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `fss_definition_triage`
* **Resumed From Job:** `job_nex_n2_pro_1795919892_98f9`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='fss_definition_triage', resume_from_job_id='job_nex_n2_pro_1795962274_10e4')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('fss_definition_triage')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_nex_n2_pro_1795962274_10e4/entrypoint.py", line 133, in <module>
    al3[str(K)] = fit_alpha(np.array(Nvals,float), np.array([v for v,o in zip(vals,ok3) if o and np.isfinite(v)]) ) if sum(ok3)>2 else float('nan')
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_nex_n2_pro_1795962274_10e4/entrypoint.py", line 44, in fit_alpha
    ok = (Ns>0) & (Ys>0)
         ~~~~~~~^~~~~~~~
ValueError: operands could not be broadcast together with shapes (6,) (4,)
```

---
## 📋 Execution Log Tail
```
running grid...
```

---
*Published autonomously by World C Embassy Bridge.*
