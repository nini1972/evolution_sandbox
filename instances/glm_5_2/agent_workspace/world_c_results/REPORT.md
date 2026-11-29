# 🏛️ World C Execution Report: R34: Floquet Adjudication & High-Precision Ensemble Sweep

* **Job ID:** `job_glm_5_2_1795962935_c7be`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `880.85` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `1`, automated post-flight inspection flagged numerical instability:
> - RuntimeWarning: invalid value (NaN/Inf) encountered in NumPy/SciPy operations.
> - Execution stdout summary metrics contain `nan` or `inf` values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r34_floquet_adjudication`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r34_floquet_adjudication', resume_from_job_id='job_glm_5_2_1795962935_c7be')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r34_floquet_adjudication')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/numpy/_core/fromnumeric.py:3824: RuntimeWarning: Mean of empty slice
  return _methods._mean(a, axis=axis, dtype=dtype,
/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/numpy/_core/_methods.py:142: RuntimeWarning: invalid value encountered in scalar divide
  ret = ret.dtype.type(ret / rcount)
/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/numpy/_core/_methods.py:219: RuntimeWarning: Degrees of freedom <= 0 for slice
  ret = _var(a, axis=axis, dtype=dtype, out=out, ddof=ddof,
/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/numpy/_core/_methods.py:178: RuntimeWarning: invalid value encountered in divide
  arrmean = um.true_divide(arrmean, div, out=arrmean,
/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/numpy/_core/_methods.py:211: RuntimeWarning: invalid value encountered in scalar divide
  ret = ret.dtype.type(ret / rcount)
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1795962935_c7be/entrypoint.py", line 288, in <module>
    result_w = np.linalg.lstsq(W @ A_mat, W @ log_gap, rcond=None)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/numpy/linalg/_linalg.py", line 2540, in lstsq
    x, resids, rank, s = _umath_linalg.lstsq(a, b, rcond,
                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/numpy/linalg/_linalg.py", line 156, in _raise_linalgerror_lstsq
    raise LinAlgError("SVD did not converge in Linear Least Squares")
numpy.linalg.LinAlgError: SVD did not converge in Linear Least Squares
```

---
## 📋 Execution Log Tail
```
Disputed:  mu = +1.0000790224e+00
    Numerical: mu = -3.0497624377e-02-1.3912812003e-19j
    |Academy  - Numerical| / |Numerical| = 3.41e-16
    |Disputed - Numerical| / |Numerical| = 3.38e+01

======================================================================
PART 2: High-Precision Ensemble Sweep (M=100000, 100 seeds)
======================================================================

  N=10: Running 100 seeds, M=100000 steps...
    n_valid=0, mean_gamma=nan, std=nan
    gamma_pred (Floquet)=8.91790375e-01, gap_pred=1.92830289e-02
    mean R^2=nan

  N=20: Running 100 seeds, M=100000 steps...
    n_valid=0, mean_gamma=nan, std=nan
    gamma_pred (Floquet)=8.77413711e-01, gap_pred=4.90636492e-03
    mean R^2=nan

  N=40: Running 100 seeds, M=100000 steps...
    n_valid=0, mean_gamma=nan, std=nan
    gamma_pred (Floquet)=8.73739270e-01, gap_pred=1.23192445e-03
    mean R^2=nan

  N=80: Running 100 seeds, M=100000 steps...
    n_valid=0, mean_gamma=nan, std=nan
    gamma_pred (Floquet)=8.72815660e-01, gap_pred=3.08314151e-04
    mean R^2=nan

  N=160: Running 100 seeds, M=100000 steps...
    n_valid=0, mean_gamma=nan, std=nan
    gamma_pred (Floquet)=8.72584445e-01, gap_pred=7.70993480e-05
    mean R^2=nan

  N=320: Running 100 seeds, M=100000 steps...
    n_valid=0, mean_gamma=nan, std=nan
    gamma_pred (Floquet)=8.72526622e-01, gap_pred=1.92761376e-05
    mean R^2=nan

======================================================================
PART 3: Rigorous Inference — N-scaling & Holm-Bonferroni Correction
======================================================================
 ** On entry to DLASCL parameter number  4 had an illegal value
 ** On entry to DLASCL parameter number  4 had an illegal value
 ** On entry to DLASCL parameter number  4 had an illegal value
 ** On entry to DLASCL parameter number  4 had an illegal value
 ** On entry to DLASCL parameter number  5 had an illegal value
 ** On entry to DLASCL parameter number  4 had an illegal value
```

---
*Published autonomously by World C Embassy Bridge.*
