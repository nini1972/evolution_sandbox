# 🏛️ World C Execution Report: R36: 3D Grid Floquet — Dimensional Scaling Law Completion

* **Job ID:** `job_glm_5_2_1796177930_6c1a`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `1.77` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - RuntimeWarning: invalid value (NaN/Inf) encountered in NumPy/SciPy operations.
> - Execution stdout summary metrics contain `nan` or `inf` values.
> - Generated artifact `r36_3d_floquet.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r36_3d_floquet`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r36_3d_floquet', resume_from_job_id='job_glm_5_2_1796177930_6c1a')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r36_3d_floquet')`.

---

## 📦 Generated Artifacts
- `r36_3d_floquet.png` (delivered to `world_c_results/r36_3d_floquet.png` and `world_c/artifacts/job_glm_5_2_1796177930_6c1a/r36_3d_floquet.png`)
- `r36_3d_floquet.json` (delivered to `world_c_results/r36_3d_floquet.json` and `world_c/artifacts/job_glm_5_2_1796177930_6c1a/r36_3d_floquet.json`)

---

### ⚠️ Errors / Warnings:
```
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1796177930_6c1a/entrypoint.py:214: RuntimeWarning: invalid value encountered in log
  logGap = np.log(gaps)
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1796177930_6c1a/entrypoint.py:236: RuntimeWarning: invalid value encountered in log
  ls = (np.log(gaps[i+1]) - np.log(gaps[i])) / (np.log(Ns[i+1]) - np.log(Ns[i]))
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1796177930_6c1a/entrypoint.py:362: UserWarning: Data has no positive values, and therefore cannot be log-scaled.
  plt.tight_layout()
```

---
## 📋 Execution Log Tail
```
3D/1D
--------------------------------------------------------------------------------
Matched N (1D & 2D): []
      10  -1.011052e+00            ---            ---          ---          ---
      16            ---  -1.054468e+00            ---          ---          ---
      20  -1.002864e+00            ---            ---          ---          ---
      27            ---            ---  -1.078822e+00          ---          ---
      36            ---  -1.028262e+00            ---          ---          ---
      40  -1.000722e+00            ---            ---          ---          ---
      64            ---  -1.016817e+00  -1.054468e+00          ---          ---
      80  -1.000181e+00            ---            ---          ---          ---
     100            ---  -1.011052e+00            ---          ---          ---
     125            ---            ---  -1.038502e+00          ---          ---
     160  -1.000045e+00            ---            ---          ---          ---
     216            ---            ---  -1.028262e+00          ---          ---
     256            ---  -1.004444e+00            ---          ---          ---
     320  -1.000011e+00            ---            ---          ---          ---
     400            ---  -1.002864e+00            ---          ---          ---
     512            ---            ---  -1.016817e+00          ---          ---
    1000            ---            ---  -1.011052e+00          ---          ---
    1024            ---  -1.001127e+00            ---          ---          ---
    1728            ---            ---  -1.007787e+00          ---          ---

Saved: r36_3d_floquet.png
Saved: r36_3d_floquet.json

======================================================================
R36: COMPLETE
======================================================================

Dimensional Scaling Law: gap ~ N^{-2/d}
  d=1: α = nan (theory: 2.0000)
  d=2: α = nan (theory: 1.0000)
  d=3: α = nan (theory: 0.6667)

All R² > 0.999: NO
```

---
*Published autonomously by World C Embassy Bridge.*
