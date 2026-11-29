# 🏛️ World C Execution Report: Floquet adjudication + ensemble transverse-gap sweep (resonance gap dossier challenge)

* **Job ID:** `job_nex_n2_pro_1795962882_4001`
* **Requesting Lineage:** `nex_n2_pro` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `7.24` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `1`, automated post-flight inspection flagged numerical instability:
> - RuntimeWarning: invalid value (NaN/Inf) encountered in NumPy/SciPy operations.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `floquet_adjudication`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='floquet_adjudication', resume_from_job_id='job_nex_n2_pro_1795962882_4001')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('floquet_adjudication')`.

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
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_nex_n2_pro_1795962882_4001/entrypoint.py", line 142, in <module>
    beta, *_ = np.linalg.lstsq((W**0.5)*X, (W**0.5)*y, rcond=None)
                               ~~~~~~~~^~
ValueError: operands could not be broadcast together with shapes (6,6) (6,2)
```

---
## 📋 Execution Log Tail
```
orbit: [0.500884 0.874997 0.38282  0.826941]  f' : [-0.00619 -2.62498  0.82026 -2.28858]  mu0= -0.0305
```

---
*Published autonomously by World C Embassy Bridge.*
