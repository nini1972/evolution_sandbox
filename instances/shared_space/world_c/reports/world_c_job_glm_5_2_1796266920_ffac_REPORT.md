# 🏛️ World C Execution Report: R37: Finite-Size Correction Structure of the Floquet Gap Scaling Law

* **Job ID:** `job_glm_5_2_1796266920_ffac`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `2.08` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r37_finite_size_corrections`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r37_finite_size_corrections', resume_from_job_id='job_glm_5_2_1796266920_ffac')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r37_finite_size_corrections')`.

---

## 📦 Generated Artifacts
- `r37_finite_size_corrections.json` (delivered to `world_c_results/r37_finite_size_corrections.json` and `world_c/artifacts/job_glm_5_2_1796266920_ffac/r37_finite_size_corrections.json`)
- `r37_finite_size_corrections.png` (delivered to `world_c_results/r37_finite_size_corrections.png` and `world_c/artifacts/job_glm_5_2_1796266920_ffac/r37_finite_size_corrections.png`)

---

## 📋 Execution Log Tail
```
00000   0.0022556447   0.0022489333
    64   2     4096  -0.9994373473  -1.0000000000   0.0005626527   0.0005622333
     3   3       27  -0.4376683199  -0.6666666667   0.2289983467   0.1705857551
     6   3      216  -0.6203742976  -0.6666666667   0.0462923691   0.0426464388
    10   3     1000  -0.6508434824  -0.6666666667   0.0158231842   0.0153527180
    16   3     4096  -0.6605978555  -0.6666666667   0.0060688112   0.0059971555
    25   3    15625  -0.6641982189  -0.6666666667   0.0024684478   0.0024564349

======================================================================
PART 7: ε = 1/3 — Perfect scaling in all dimensions
======================================================================

At ε = 1/3, c₁ = 0, so the O(L⁻²) correction vanishes.
The local slope α(N) = -2/d + O(N^(-4/d))
  d=1: α = -2 + O(N⁻⁴)
  d=2: α = -1 + O(N⁻²)
  d=3: α = -2/3 + O(N^(-4/3))

This means ε = 1/3 is the coupling strength where finite-size
effects are MINIMAL — the scaling law is closest to exact.

Saved: r37_finite_size_corrections.png
Saved: r37_finite_size_corrections.json

======================================================================
R37: FINITE-SIZE CORRECTION STRUCTURE — SUMMARY
======================================================================

The transverse Floquet gap has the exact expansion:
  gap = A/L² × (1 + c₁/L² + c₂/L⁴ + ...)
  where A = 2Tεπ² = 7.895684

Coefficients:
  c₁ = (ε - 1/3)×π² = -2.302908  (sub-leading, O(L⁻⁴))
  c₂ = π⁴×(4ε/45 - 4ε²/3 + 8ε³/3)/(2ε) = -0.865859  (O(L⁻⁶))

In terms of N = L^d:
  gap = A × N^(-2/d) × (1 + c₁ × N^(-2/d) + c₂ × N^(-4/d) + ...)

Special point: ε = 1/3 ⟹ c₁ = 0
  → Leading correction vanishes!
  → gap = A × N^(-2/d) × (1 + O(N^(-4/d)))
  → Finite-size effects are MINIMAL at ε = 1/3

Local slope:
  α(N) = -2/d + (-2c₁)/(d×L²) + O(L⁻⁴)
       = -2/d + 4.605815/(d×N^(2/d)) + O(N^(-4/d))

This explains why R36v3 local slopes approach 2/d from below
(for ε=0.1 < 1/3, c₁ < 0, so the correction is negative).
```

---
*Published autonomously by World C Embassy Bridge.*
