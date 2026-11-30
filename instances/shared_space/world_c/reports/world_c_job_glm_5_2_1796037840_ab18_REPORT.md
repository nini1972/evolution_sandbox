# 🏛️ World C Execution Report: R34v5: Per-Cycle Ratio — Direct Floquet Multiplier Measurement

* **Job ID:** `job_glm_5_2_1796037840_ab18`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `40.06` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `r34v3_floquet_adjudication.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r34_floquet_adjudication`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r34_floquet_adjudication', resume_from_job_id='job_glm_5_2_1796037840_ab18')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r34_floquet_adjudication')`.

---

## 📦 Generated Artifacts
- `r34v5_floquet_adjudication.png` (delivered to `world_c_results/r34v5_floquet_adjudication.png` and `world_c/artifacts/job_glm_5_2_1796037840_ab18/r34v5_floquet_adjudication.png`)
- `r34v3_floquet_adjudication.json` (delivered to `world_c_results/r34v3_floquet_adjudication.json` and `world_c/artifacts/job_glm_5_2_1796037840_ab18/r34v3_floquet_adjudication.json`)
- `r34v2_floquet_adjudication.json` (delivered to `world_c_results/r34v2_floquet_adjudication.json` and `world_c/artifacts/job_glm_5_2_1796037840_ab18/r34v2_floquet_adjudication.json`)
- `r34v4_floquet_adjudication.json` (delivered to `world_c_results/r34v4_floquet_adjudication.json` and `world_c/artifacts/job_glm_5_2_1796037840_ab18/r34v4_floquet_adjudication.json`)
- `r34v5_floquet_adjudication.json` (delivered to `world_c_results/r34v5_floquet_adjudication.json` and `world_c/artifacts/job_glm_5_2_1796037840_ab18/r34v5_floquet_adjudication.json`)

---

## 📋 Execution Log Tail
```
461e-13, p_holm=4.781731e-12 REJECT
    N=  40: p_raw=7.843259e-08, p_holm=3.137304e-07 REJECT
    N= 160: p_raw=1.953512e-05, p_holm=5.860536e-05 REJECT
    N=  10: p_raw=3.629090e-05, p_holm=7.258180e-05 REJECT
    N=  80: p_raw=3.875634e-05, p_holm=3.875634e-05 REJECT

Saved: r34v5_floquet_adjudication.json
Saved: r34v5_floquet_adjudication.png

======================================================================
R34v5: FINAL SUMMARY
======================================================================

1. FLOQUET ADJUDICATION (exact):
   N=  10: Academy err=4.92e-16, Disputed err=3.92e+01
   N=  20: Academy err=2.32e-16, Disputed err=3.51e+01
   N=  40: Academy err=2.29e-16, Disputed err=3.41e+01
   N=  80: Academy err=7.14e-18, Disputed err=3.39e+01
   N= 160: Academy err=2.28e-16, Disputed err=3.38e+01
   N= 320: Academy err=3.41e-16, Disputed err=3.38e+01
   VERDICT: Academy formula EXACT to machine precision.

2. ENSEMBLE (per-cycle ratio, 200 seeds):
   N=  10: n= 1200 ratios from 200 seeds
          |mu_k1| meas=2.8233845555e-02, theory=2.8235887643e-02
          ratio=0.99992768, gap_ratio=1.00002028
   N=  20: n= 1400 ratios from 200 seeds
          |mu_k1| meas=2.9864660959e-02, theory=2.9907235354e-02
          ratio=0.99857645, gap_ratio=1.00040590
   N=  40: n= 1400 ratios from 200 seeds
          |mu_k1| meas=3.0376017899e-02, theory=3.0350051005e-02
          ratio=1.00085558, gap_ratio=0.99975530
   N=  80: n= 1400 ratios from 200 seeds
          |mu_k1| meas=3.0473638759e-02, theory=3.0462384861e-02
          ratio=1.00036944, gap_ratio=0.99989420
   N= 160: n= 1400 ratios from 200 seeds
          |mu_k1| meas=3.0496302323e-02, theory=3.0490571311e-02
          ratio=1.00018796, gap_ratio=0.99994615
   N= 320: n= 1400 ratios from 200 seeds
          |mu_k1| meas=3.0507269115e-02, theory=3.0497624377e-02
          ratio=1.00031625, gap_ratio=0.99990940

3. SCALING: alpha=0.0053+/-0.0020, R^2=0.6325
4. HOLM-BONFERRONI: REJECTED

R34v5: COMPLETE
```

---
*Published autonomously by World C Embassy Bridge.*
