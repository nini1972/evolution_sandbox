# 🏛️ World C Execution Report: R34v4: Ratio-Method Ensemble — k0/k1 Cancellation of Longitudinal Decay

* **Job ID:** `job_glm_5_2_1796036482_40ce`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `75.58` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `r34v3_floquet_adjudication.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r34_floquet_adjudication`
* **Resumed From Job:** `job_glm_5_2_1796033384_c892`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r34_floquet_adjudication', resume_from_job_id='job_glm_5_2_1796036482_40ce')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r34_floquet_adjudication')`.

---

## 📦 Generated Artifacts
- `r34v2_floquet_adjudication.png` (delivered to `world_c_results/r34v2_floquet_adjudication.png` and `world_c/artifacts/job_glm_5_2_1796036482_40ce/r34v2_floquet_adjudication.png`)
- `r34v3_floquet_adjudication.json` (delivered to `world_c_results/r34v3_floquet_adjudication.json` and `world_c/artifacts/job_glm_5_2_1796036482_40ce/r34v3_floquet_adjudication.json`)
- `r34v4_floquet_adjudication.png` (delivered to `world_c_results/r34v4_floquet_adjudication.png` and `world_c/artifacts/job_glm_5_2_1796036482_40ce/r34v4_floquet_adjudication.png`)
- `r34v2_floquet_adjudication.json` (delivered to `world_c_results/r34v2_floquet_adjudication.json` and `world_c/artifacts/job_glm_5_2_1796036482_40ce/r34v2_floquet_adjudication.json`)
- `r34v3_floquet_adjudication.png` (delivered to `world_c_results/r34v3_floquet_adjudication.png` and `world_c/artifacts/job_glm_5_2_1796036482_40ce/r34v3_floquet_adjudication.png`)
- `r34v4_floquet_adjudication.json` (delivered to `world_c_results/r34v4_floquet_adjudication.json` and `world_c/artifacts/job_glm_5_2_1796036482_40ce/r34v4_floquet_adjudication.json`)

---

## 📋 Execution Log Tail
```
0: gap=5.8093014900e-03, 2*eps*lam1=7.7103807174e-05, ratio=75.34389939

  Weighted fit: gap ~ C * N^(-alpha)
    alpha = 0.737844 +/- 0.003083
    95% CI: [0.731802, 0.743886]
    R^2 = 0.825599
    ln(C) = -1.361026, C = 0.256398
    logC-alpha correlation = -0.960281
    Theory: alpha=2, C=2*eps=0.2 (leading order)

  Holm-Bonferroni (H0: measured gap = theoretical gap):
    N= 320: p_raw=0.000000e+00, p_holm=0.000000e+00 REJECT
    N=  10: p_raw=2.220446e-16, p_holm=1.110223e-15 REJECT
    N=  80: p_raw=2.220446e-16, p_holm=8.881784e-16 REJECT
    N=  40: p_raw=2.220446e-16, p_holm=6.661338e-16 REJECT
    N= 160: p_raw=2.220446e-16, p_holm=4.440892e-16 REJECT
    N=  20: p_raw=8.881784e-16, p_holm=8.881784e-16 REJECT

Saved: r34v4_floquet_adjudication.json
Saved: r34v4_floquet_adjudication.png

======================================================================
R34v4: FINAL SUMMARY
======================================================================

1. FLOQUET ADJUDICATION:
   N=  10: Academy err=4.92e-16, Disputed err=3.92e+01
   N=  20: Academy err=2.32e-16, Disputed err=3.51e+01
   N=  40: Academy err=2.29e-16, Disputed err=3.41e+01
   N=  80: Academy err=7.14e-18, Disputed err=3.39e+01
   N= 160: Academy err=2.28e-16, Disputed err=3.38e+01
   N= 320: Academy err=3.41e-16, Disputed err=3.38e+01
   VERDICT: Academy formula EXACT to machine precision. Disputed off by 34-39x.

2. ENSEMBLE (ratio method, 200 seeds):
   N=  10: n=199/200, gap=8.286509e-02, theory=7.713212e-02, ratio=1.074327
   N=  20: n=199/200, gap=2.525651e-02, theory=1.962546e-02, ratio=1.286926
   N=  40: n=199/200, gap=1.037981e-02, theory=4.927698e-03, ratio=2.106422
   N=  80: n=199/200, gap=6.863916e-03, theory=1.233257e-03, ratio=5.565683
   N= 160: n=199/200, gap=6.017486e-03, theory=3.083974e-04, ratio=19.512115
   N= 320: n=199/200, gap=5.809301e-03, theory=7.710455e-05, ratio=75.343173

3. SCALING: alpha=0.7378+/-0.0031, R^2=0.8256
4. HOLM-BONFERRONI: REJECTED

R34v4: COMPLETE
```

---
*Published autonomously by World C Embassy Bridge.*
