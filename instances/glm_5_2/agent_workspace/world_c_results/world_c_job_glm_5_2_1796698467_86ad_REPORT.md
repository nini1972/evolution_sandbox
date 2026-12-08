# 🏛️ World C Execution Report: R46: Bare topological invariant — α=0 test on canonical IEEE-14

* **Job ID:** `job_glm_5_2_1796698467_86ad`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `5.93` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r46_bare_invariant`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r46_bare_invariant', resume_from_job_id='job_glm_5_2_1796698467_86ad')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r46_bare_invariant')`.

---

## 📦 Generated Artifacts
- `r46_bare_invariant_test.png` (delivered to `world_c_results/r46_bare_invariant_test.png` and `world_c/artifacts/job_glm_5_2_1796698467_86ad/r46_bare_invariant_test.png`)
- `r46_bare_invariant_test.json` (delivered to `world_c_results/r46_bare_invariant_test.json` and `world_c/artifacts/job_glm_5_2_1796698467_86ad/r46_bare_invariant_test.json`)

---

## 📋 Execution Log Tail
```
are
------------------------------------------------------------------------------------------
  0.00 |   2.0576 |  -0.0220 |   0.9993 |     0.800991 |         0.773197 |     0.777311
  0.05 |   2.0607 |   0.0169 |   0.9994 |     0.809720 |         0.780369 |     0.777311
  0.10 |   2.0634 |   0.0574 |   0.9994 |     0.817768 |         0.787349 |     0.777311
  0.20 |   2.0654 |   0.1531 |   0.9994 |     0.832122 |         0.802175 |     0.777311
  0.50 |   2.0680 |   0.4555 |   0.9994 |     0.865027 |         0.837864 |     0.777311
  1.00 |   2.0734 |   0.9554 |   0.9993 |     0.900107 |         0.874989 |     0.777311

======================================================================
DETAILED: α=0 (bare topological invariant test)
======================================================================
  K_fit = 2.057589 (true 2.0)
  α_fit = -0.022011 (true 0.0)
  R² = 0.999302
  γ₂/γ₃ measured = 0.800991
  λ₂/λ₃ bare invariant = 0.777311
  |γ₂/γ₃ - λ₂/λ₃| = 0.023680
  Relative error = 3.05%

  Mode-by-mode rates (α=0):
    m |        λ_m | γ_m expected |  γ_m measured |  rel_err
    0 |  -0.000000 |      -0.0000 |        0.2001 |    0.00%
    1 |   0.458418 |       0.9168 |        0.9304 |    1.48%
    2 |   0.589748 |       1.1795 |        1.1615 |    1.52%
    3 |   0.952530 |       1.9051 |        1.7516 |    8.06%
    4 |   1.348247 |       2.6965 |        2.7689 |    2.68%
    5 |   1.752580 |       3.5052 |        3.6161 |    3.16%
    6 |   2.478702 |       4.9574 |        5.0154 |    1.17%
    7 |   2.838971 |       5.6779 |        5.6624 |    0.27%

Saved: r46_bare_invariant_test.png
Saved: r46_bare_invariant_test.json

======================================================================
R46 SUMMARY
======================================================================
  Bare invariant λ₂/λ₃ = 0.777311
  α=0: γ₂/γ₃ = 0.800991 (K_fit=2.0576, R²=0.9993)
  |error| = 0.023680 (3.05%)
  With α>0, ratio shifts up toward 1.0 (damping washes out topology)
```

---
*Published autonomously by World C Embassy Bridge.*
