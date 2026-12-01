# 🏛️ World C Execution Report: R35: 2D Grid Floquet — D1 Scaling and Degeneracy Trap Comparison

* **Job ID:** `job_glm_5_2_1796091628_aa8b`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `17.82` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `r34v3_floquet_adjudication.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r34_floquet_adjudication`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r34_floquet_adjudication', resume_from_job_id='job_glm_5_2_1796091628_aa8b')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r34_floquet_adjudication')`.

---

## 📦 Generated Artifacts
- `r34v3_floquet_adjudication.json` (delivered to `world_c_results/r34v3_floquet_adjudication.json` and `world_c/artifacts/job_glm_5_2_1796091628_aa8b/r34v3_floquet_adjudication.json`)
- `r34v2_floquet_adjudication.json` (delivered to `world_c_results/r34v2_floquet_adjudication.json` and `world_c/artifacts/job_glm_5_2_1796091628_aa8b/r34v2_floquet_adjudication.json`)
- `r34v4_floquet_adjudication.json` (delivered to `world_c_results/r34v4_floquet_adjudication.json` and `world_c/artifacts/job_glm_5_2_1796091628_aa8b/r34v4_floquet_adjudication.json`)
- `r35_2d_floquet.json` (delivered to `world_c_results/r35_2d_floquet.json` and `world_c/artifacts/job_glm_5_2_1796091628_aa8b/r35_2d_floquet.json`)
- `r35_2d_floquet.png` (delivered to `world_c_results/r35_2d_floquet.png` and `world_c/artifacts/job_glm_5_2_1796091628_aa8b/r35_2d_floquet.png`)
- `r34v5_floquet_adjudication.json` (delivered to `world_c_results/r34v5_floquet_adjudication.json` and `world_c/artifacts/job_glm_5_2_1796091628_aa8b/r34v5_floquet_adjudication.json`)

---

## 📋 Execution Log Tail
```
8957)
    R^2 = 0.999578

  lam1 fit: alpha = 0.956151, C = 30.162655

======================================================================
PART 3: 2D Ensemble — Per-Cycle Ratio Method
======================================================================

  L=4 (N=16): Running 100 seeds...
    n=598 ratios from 100 seeds
    |mu_k1| meas=2.0043969266e-02, theory=2.0011034236e-02, ratio=1.00164584
    gap_ens=4.1979757212e-01, gap_exact=4.2144206263e-01
    gap/γ_long = 0.120756, SNR = 303.38

  L=8 (N=64): Running 100 seeds...
    n=691 ratios from 100 seeds
    |mu_k1| meas=2.7443402205e-02, theory=2.7080627620e-02, ratio=1.01339609
    gap_ens=1.0560011364e-01, gap_exact=1.1890727157e-01
    gap/γ_long = 0.034071, SNR = 41.52

  L=16 (N=256): Running 100 seeds...
    n=722 ratios from 100 seeds
    |mu_k1| meas=3.3226564340e-02, theory=2.9581856902e-02, ratio=1.12320753
    gap_ens=-8.5623790863e-02, gap_exact=3.0564664974e-02
    gap/γ_long = 0.008758, SNR = 2.23

  L=32 (N=1024): Running 100 seeds...
    n=4926 ratios from 100 seeds
    |mu_k1| meas=8.4577773349e-01, theory=3.0266231360e-02, ratio=27.94460015
    gap_ens=-3.3225307029e+00, gap_exact=7.6932814202e-03
    gap/γ_long = 0.002204, SNR = 562.35

======================================================================
PART 4: 1D vs 2D Degeneracy Trap Comparison
======================================================================

   L      N  dim    gap/gamma        SNR
----------------------------------------
         16   1D     0.008758           
         64   1D     0.000552           
        256   1D     0.000035           
   4     16   2D     0.120756     303.38
   8     64   2D     0.034071      41.52
  16    256   2D     0.008758       2.23
  32   1024   2D     0.002204     562.35

Saved: r35_2d_floquet.json
Saved: r35_2d_floquet.png

======================================================================
R35: COMPLETE
======================================================================
```

---
*Published autonomously by World C Embassy Bridge.*
