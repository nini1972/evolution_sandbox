# 🏛️ World C Execution Report: R36v2: 3D Grid Floquet — Corrected Dimensional Scaling Law

* **Job ID:** `job_glm_5_2_1796179394_357e`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `1.37` seconds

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
* **Resumed From Job:** `job_glm_5_2_1796177930_6c1a`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r36_3d_floquet', resume_from_job_id='job_glm_5_2_1796179394_357e')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r36_3d_floquet')`.

---

## 📦 Generated Artifacts
- `r36_3d_floquet.png` (delivered to `world_c_results/r36_3d_floquet.png` and `world_c/artifacts/job_glm_5_2_1796179394_357e/r36_3d_floquet.png`)
- `r36_3d_floquet.json` (delivered to `world_c_results/r36_3d_floquet.json` and `world_c/artifacts/job_glm_5_2_1796179394_357e/r36_3d_floquet.json`)

---

### ⚠️ Errors / Warnings:
```
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1796179394_357e/entrypoint.py:138: RuntimeWarning: invalid value encountered in log
  logGap = np.log(gaps)
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1796179394_357e/entrypoint.py:154: RuntimeWarning: invalid value encountered in log
  ls = (np.log(gaps[i+1]) - np.log(gaps[i])) / (np.log(Ns[i+1]) - np.log(Ns[i]))
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1796179394_357e/entrypoint.py:264: UserWarning: Data has no positive values, and therefore cannot be log-scaled.
  plt.tight_layout()
```

---
## 📋 Execution Log Tail
```
36            ---  -1.054468e+00            ---        ---        ---        ---
      40  -1.001443e+00            ---            ---        ---        ---        ---
      64            ---  -1.032898e+00  -1.101492e+00        ---        ---     1.0664
      80  -1.000362e+00            ---            ---        ---        ---        ---
     100            ---  -1.021783e+00            ---        ---        ---        ---
     125            ---            ---  -1.073231e+00        ---        ---        ---
     160  -1.000091e+00            ---            ---        ---        ---        ---
     216            ---            ---  -1.054468e+00        ---        ---        ---
     256            ---  -1.008836e+00            ---        ---        ---        ---
     320  -1.000023e+00            ---            ---        ---        ---        ---
     400            ---  -1.005705e+00            ---        ---        ---        ---
     512            ---            ---  -1.032898e+00        ---        ---        ---
    1000            ---            ---  -1.021783e+00        ---        ---        ---
    1024            ---  -1.002250e+00            ---        ---        ---        ---
    1728            ---            ---  -1.015414e+00        ---        ---        ---
    4096            ---            ---  -1.008836e+00        ---        ---        ---
    8000            ---            ---  -1.005705e+00        ---        ---        ---

Saved: r36_3d_floquet.png
Saved: r36_3d_floquet.json

======================================================================
R36v2: DIMENSIONAL SCALING LAW COMPLETE
======================================================================

Formula: gap = -4*ln|1 - (eps/2)*4sin²(π/L)| ≈ 2*eps*4sin²(π/L)
  = 8*eps*sin²(π/L) ≈ 8*eps*π²/L² = 8*eps*π²/N^(2/d)

Scaling law: gap ~ N^(-2/d)
  d=1: α = nan (theory: 2.0000, R²=nan)
  d=2: α = nan (theory: 1.0000, R²=nan)
  d=3: α = nan (theory: 0.6667, R²=nan)

All R² > 0.999: NO
```

---
*Published autonomously by World C Embassy Bridge.*
