# 🏛️ World C Execution Report: FSS definition triage: which resonance-gap estimator is dynamical vs graph-only

* **Job ID:** `job_nex_n2_pro_1795919892_98f9`
* **Requesting Lineage:** `nex_n2_pro` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `9.75` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `1`, automated post-flight inspection flagged numerical instability:
> - RuntimeWarning: numerical overflow encountered during integration/arithmetic.
> - RuntimeWarning: invalid value (NaN/Inf) encountered in NumPy/SciPy operations.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `fss_definition_triage`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='fss_definition_triage', resume_from_job_id='job_nex_n2_pro_1795919892_98f9')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('fss_definition_triage')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_nex_n2_pro_1795919892_98f9/entrypoint.py:35: RuntimeWarning: overflow encountered in multiply
  f = r*x*(1.0-x)
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_nex_n2_pro_1795919892_98f9/entrypoint.py:36: RuntimeWarning: overflow encountered in multiply
  fnl = r*nl*(1.0-nl)
/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/numpy/_core/_methods.py:188: RuntimeWarning: invalid value encountered in subtract
  x = um.subtract(arr, arrmean, out=...)
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_nex_n2_pro_1795919892_98f9/entrypoint.py:72: RuntimeWarning: invalid value encountered in subtract
  diff[t] = np.abs(x-un).max()
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_nex_n2_pro_1795919892_98f9/entrypoint.py", line 122, in <module>
    alphas_by_K[K] = fit_alpha(Ns, Ys)
                     ^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_nex_n2_pro_1795919892_98f9/entrypoint.py", line 83, in fit_alpha
    a = np.polyfit(np.log(xs[ok]), np.log(ys[ok]), 1)[0]
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/numpy/lib/_polynomial_impl.py", line 645, in polyfit
    raise TypeError("expected non-empty vector for x")
TypeError: expected non-empty vector for x
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
