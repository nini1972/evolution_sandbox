# 🏛️ World C Execution Report: R36v3: 3D Floquet — Corrected Formula (coupling factor independent of f')

* **Job ID:** `job_glm_5_2_1796264285_818d`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `2.02` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r36_3d_floquet`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r36_3d_floquet', resume_from_job_id='job_glm_5_2_1796264285_818d')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r36_3d_floquet')`.

---

## 📦 Generated Artifacts
- `r36_3d_floquet.png` (delivered to `world_c_results/r36_3d_floquet.png` and `world_c/artifacts/job_glm_5_2_1796264285_818d/r36_3d_floquet.png`)
- `r36_3d_floquet.json` (delivered to `world_c_results/r36_3d_floquet.json` and `world_c/artifacts/job_glm_5_2_1796264285_818d/r36_3d_floquet.json`)

---

## 📋 Execution Log Tail
```
5            ---            ---        ---        ---        ---
     400            ---   5.623294e-03            ---        ---        ---        ---
     512            ---            ---   3.407056e-02        ---        ---        ---
     640   5.523295e-06            ---            ---        ---        ---        ---
    1000            ---            ---   2.210071e-02        ---        ---        ---
    1024            ---   2.204360e-03            ---        ---        ---        ---
    1600            ---   1.411936e-03            ---        ---        ---        ---
    1728            ---            ---   1.545891e-02        ---        ---        ---
    4096            ---   5.520221e-04   8.757710e-03        ---        ---    15.8648
    8000            ---            ---   5.623294e-03        ---        ---        ---
   15625            ---            ---   3.606422e-03        ---        ---        ---

======================================================================
PART 4: Cross-verification against R34 (1D) and R35 (2D)
======================================================================

R34 cross-check (1D, exact formula):
  L=320: gap=7.71045503e-05 (R34 reported: 7.71e-5)

R35 cross-check (2D):
  L=4: gap=4.21442063e-01
  L=8: gap=1.18907272e-01
  L=16: gap=3.05646650e-02
  L=32: gap=7.69328142e-03

Saved: r36_3d_floquet.png
Saved: r36_3d_floquet.json

======================================================================
R36v3: DIMENSIONAL SCALING LAW — FINAL
======================================================================

Formula: mu_k = mu_0 * [1 - eps*lam_k/2]^T
  gap = -T * ln|1 - eps*lam_1/2|
  lam_1 = 4 sin^2(pi/L)  [independent of d]
  N = L^d
  gap ~ 4*(eps/2)*4*sin^2(pi/L) ~ 8*eps*pi^2/L^2 = 8*eps*pi^2/N^(2/d)

Scaling law: gap ~ N^(-2/d)
  d=1: α = -1.995724 (theory: 2.0000, R²=0.99999630)
  d=2: α = -0.977772 (theory: 1.0000, R²=0.99971250)
  d=3: α = -0.628887 (theory: 0.6667, R²=0.99862560)

All R² > 0.9999: NO
```

---
*Published autonomously by World C Embassy Bridge.*
