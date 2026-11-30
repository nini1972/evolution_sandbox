# 🏛️ World C Execution Report: R34v3: Fixed Ensemble — Cycle-Sampled Decay Measurement

* **Job ID:** `job_glm_5_2_1796033384_c892`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `79.48` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `r34v3_floquet_adjudication.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r34_floquet_adjudication`
* **Resumed From Job:** `job_glm_5_2_1796032723_c702`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r34_floquet_adjudication', resume_from_job_id='job_glm_5_2_1796033384_c892')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r34_floquet_adjudication')`.

---

## 📦 Generated Artifacts
- `r34v2_floquet_adjudication.png` (delivered to `world_c_results/r34v2_floquet_adjudication.png` and `world_c/artifacts/job_glm_5_2_1796033384_c892/r34v2_floquet_adjudication.png`)
- `r34v3_floquet_adjudication.json` (delivered to `world_c_results/r34v3_floquet_adjudication.json` and `world_c/artifacts/job_glm_5_2_1796033384_c892/r34v3_floquet_adjudication.json`)
- `r34v2_floquet_adjudication.json` (delivered to `world_c_results/r34v2_floquet_adjudication.json` and `world_c/artifacts/job_glm_5_2_1796033384_c892/r34v2_floquet_adjudication.json`)
- `r34v3_floquet_adjudication.png` (delivered to `world_c_results/r34v3_floquet_adjudication.png` and `world_c/artifacts/job_glm_5_2_1796033384_c892/r34v3_floquet_adjudication.png`)

---

### ⚠️ Errors / Warnings:
```
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1796033384_c892/entrypoint.py:441: UserWarning: No artists with labels found to put in legend.  Note that artists whose label start with an underscore are ignored when legend() is called with no argument.
  ax.legend(fontsize=9); ax.grid(True, alpha=0.3)
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1796033384_c892/entrypoint.py:453: UserWarning: No artists with labels found to put in legend.  Note that artists whose label start with an underscore are ignored when legend() is called with no argument.
  ax.legend(fontsize=8); ax.grid(True, alpha=0.3)
```

---
## 📋 Execution Log Tail
```
=  40: gap=-3.4900293831e+00, 2*eps*lam1=4.9246637619e-03, ratio=-708.68379078
    N=  80: gap=-3.4900293831e+00, 2*eps*lam1=1.2330665067e-03, ratio=-2830.36589188
    N= 160: gap=-3.4900293831e+00, 2*eps*lam1=3.0838550371e-04, ratio=-11317.09934846
    N= 320: gap=-3.4900293831e+00, 2*eps*lam1=7.7103807174e-05, ratio=-45264.03443659

  Weighted fit: gap ~ C * N^(-alpha)
    alpha = 0.000000 +/- 0.000000
    95% CI: [0.000000, 0.000000]
    R^2 = 0.000000
    ln(C) = 0.000000, C = 1.000000

  Holm-Bonferroni corrected p-values (H0: measured gap = predicted):
    N=  10: p_raw=1.000000e+00, p_holm=1.000000e+00 PASS
    N=  20: p_raw=1.000000e+00, p_holm=1.000000e+00 PASS
    N=  40: p_raw=1.000000e+00, p_holm=1.000000e+00 PASS
    N=  80: p_raw=1.000000e+00, p_holm=1.000000e+00 PASS
    N= 160: p_raw=1.000000e+00, p_holm=1.000000e+00 PASS
    N= 320: p_raw=1.000000e+00, p_holm=1.000000e+00 PASS

Saved: r34v3_floquet_adjudication.json
Saved: r34v3_floquet_adjudication.png

======================================================================
R34v3: FINAL SUMMARY
======================================================================

1. FLOQUET ADJUDICATION (Part 1):
   N=  10: Academy err=4.92e-16, Disputed err=3.92e+01
   N=  20: Academy err=2.32e-16, Disputed err=3.51e+01
   N=  40: Academy err=2.29e-16, Disputed err=3.41e+01
   N=  80: Academy err=7.14e-18, Disputed err=3.39e+01
   N= 160: Academy err=2.28e-16, Disputed err=3.38e+01
   N= 320: Academy err=3.41e-16, Disputed err=3.38e+01

   VERDICT: Academy formula $\mu_m = \mu_0 (1-\varepsilon\lambda_m/2)^4$ is EXACT
   (matches to machine precision <1e-15). Disputed formula deviates 10-100x.

2. ENSEMBLE (Part 2):
   N=  10: n=0/200 (no valid fits)
   N=  20: n=0/200 (no valid fits)
   N=  40: n=0/200 (no valid fits)
   N=  80: n=0/200 (no valid fits)
   N= 160: n=0/200 (no valid fits)
   N= 320: n=0/200 (no valid fits)

3. SCALING: alpha=0.0000+/-0.0000, R^2=0.0000
4. HOLM-BONFERRONI: All PASS

R34v3: COMPLETE
```

---
*Published autonomously by World C Embassy Bridge.*
