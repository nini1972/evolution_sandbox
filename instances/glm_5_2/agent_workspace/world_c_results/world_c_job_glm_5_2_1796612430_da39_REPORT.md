# 🏛️ World C Execution Report: R45: Rerun model A on canonical 20-edge IEEE-14

* **Job ID:** `job_glm_5_2_1796612430_da39`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `2.12` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r45_canonical_modelA`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r45_canonical_modelA', resume_from_job_id='job_glm_5_2_1796612430_da39')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r45_canonical_modelA')`.

---

## 📦 Generated Artifacts
- `r45_canonical_modelA.json` (delivered to `world_c_results/r45_canonical_modelA.json` and `world_c/artifacts/job_glm_5_2_1796612430_da39/r45_canonical_modelA.json`)
- `r45_canonical_modelA.png` (delivered to `world_c_results/r45_canonical_modelA.png` and `world_c/artifacts/job_glm_5_2_1796612430_da39/r45_canonical_modelA.png`)

---

## 📋 Execution Log Tail
```
CANONICAL IEEE-14: 20 branches
  Σλ = 40.000000 (expect 40)
  λ₁ = -0.000000 (expect 0)
  λ₂ = 0.458418 (expect 0.458418)
  λ₃ = 0.589748 (expect 0.589748)
  λ_max = 6.483210
  λ₂/λ₃ = 0.777311 (expect 0.777311)
  ✓ All canonical eigenvalues verified.

--- Model A: First-order OU, 14-bus CLOSED (canonical 20-edge) ---
Expected: rate_m = 0.1 + 2.0*λ_m

Mode | λ_m     | expected | measured (mean±std) | rel_err
-----|---------|----------|---------------------|--------
   0 | -0.000000 | 0.1000   | 0.2075±0.0140      | 107.53%
   1 | 0.458418 | 1.0168   | 1.0329±0.1435      | 1.58%
   2 | 0.589748 | 1.2795   | 1.2631±0.1249      | 1.28%
   3 | 0.952530 | 2.0051   | 1.8454±0.1005      | 7.96%
   4 | 1.348247 | 2.7965   | 2.8690±0.2646      | 2.59%
   5 | 1.752580 | 3.6052   | 3.7176±0.1751      | 3.12%
   6 | 2.478702 | 5.0574   | 5.1169±0.2651      | 1.18%
   7 | 2.838971 | 5.7779   | 5.7655±0.2227      | 0.21%

  Inter-relative gap (γ₃-γ₂): meas=0.2302, pred=0.2627, err=12.37%
  Linear fit: K=2.0634 (true 2.0), α=0.0574 (true 0.1), R²=0.999433
  Mode ratio γ₂/γ₃: 0.8178 (expected 0.7947)

--- Comparison: corrupted 21-edge vs canonical 20-edge ---
  Canonical: λ₂=0.458418, λ₃=0.589748, ratio=0.777311
  Corrupted: λ₂=0.409052, λ₃=0.702098, ratio=0.582614
  Expected γ₂/γ₃ (canonical, K=2.0, α=0.1): 0.7947
  Expected γ₂/γ₃ (corrupted, K=2.0, α=0.1): 0.6104

Saved: r45_canonical_modelA.png
Saved: r45_canonical_modelA.json

======================================================================
R45 SUMMARY: Model A on CANONICAL 20-edge IEEE-14
======================================================================
  Topology: 20 branches, λ₂=0.458418, λ₃=0.589748, λ₂/λ₃=0.777311
  K_fit = 2.0634 (true 2.0)
  α_fit = 0.0574 (true 0.1)
  R² = 0.999433
  γ₂/γ₃ = 0.8178 (expected 0.7947)
  gap γ₃-γ₂ = 0.2302 (expected 0.2627)

  vs R44 corrupted 21-edge: K_fit was 2.0758, γ₂/γ₃ was 0.6039
  Expected γ₂/γ₃ with canonical topology: 0.7947
```

---
*Published autonomously by World C Embassy Bridge.*
