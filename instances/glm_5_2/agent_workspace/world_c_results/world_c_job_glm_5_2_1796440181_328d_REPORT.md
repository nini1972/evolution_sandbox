# 🏛️ World C Execution Report: R40: Kuramoto + Damping Decomposition — Does subtracting droop control recover the mode-ratio?

* **Job ID:** `job_glm_5_2_1796440181_328d`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `3.13` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r40_damping_decomposition`
* **Resumed From Job:** `job_glm_5_2_1796438088_91d8`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r40_damping_decomposition', resume_from_job_id='job_glm_5_2_1796440181_328d')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r40_damping_decomposition')`.

---

## 📦 Generated Artifacts
- `r40_damping_decomposition.png` (delivered to `world_c_results/r40_damping_decomposition.png` and `world_c/artifacts/job_glm_5_2_1796440181_328d/r40_damping_decomposition.png`)
- `r39_mode_ratio_envelope_test.png` (delivered to `world_c_results/r39_mode_ratio_envelope_test.png` and `world_c/artifacts/job_glm_5_2_1796440181_328d/r39_mode_ratio_envelope_test.png`)
- `r39_mode_ratio_results.json` (delivered to `world_c_results/r39_mode_ratio_results.json` and `world_c/artifacts/job_glm_5_2_1796440181_328d/r39_mode_ratio_results.json`)
- `r40_damping_results.json` (delivered to `world_c_results/r40_damping_results.json` and `world_c/artifacts/job_glm_5_2_1796440181_328d/r40_damping_results.json`)

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1796440181_328d/entrypoint.py", line 386, in <module>
    Corrected (γ₂-α)/(γ₃-α) = {corrected_ratio:.10f}" if corrected_ratio else "  Corrected = N/A")
                              ^^^^^^^^^^^^^^^^^^^^^^
TypeError: unsupported format string passed to NoneType.__format__
```

---
## 📋 Execution Log Tail
```
======================================================================
R40: KURAMOTO + DAMPING DECOMPOSITION
======================================================================
fs = 20.0, dt = 0.0500 s, N_samples = 1000

4-bus Laplacian eigenvalues: [0. 1. 3. 4.]
λ = [0. 1. 3. 4.]

--- Empirical relaxation rates (ACF exponential fit) ---
  mode 1: λ=0.0000, γ=0.120563 ± 0.042599 /s, half-life=5.75 s
  mode 2: λ=1.0000, γ=0.109841 ± 0.034681 /s, half-life=6.31 s
  mode 3: λ=3.0000, γ=0.096686 ± 0.033785 /s, half-life=7.17 s
  mode 4: λ=4.0000, γ=0.112442 ± 0.035048 /s, half-life=6.16 s

--- Fit: γ_m = K * λ_m + α ---
  K = -0.002613 ± 0.011900
  α = 0.114415 ± 0.031654
  R² = 0.28299912
  Residuals: [ 0.006148 -0.00196  -0.009888  0.008481]

--- Corrected mode-ratio (after subtracting α) ---
  Cannot compute corrected ratio

--- Extended model: γ_m = K * λ_m + α + β * λ_m² ---
  K = -0.021488, α = 0.123221, β = 0.004586
  R² = 0.88505269
  Residuals: [-0.00265747  0.00352262 -0.00334301  0.00179879]
  β/|K| = 0.213418 (should be ~0 if linear Kuramoto + damping)

--- Full 14-bus Laplacian spectrum ---
  λ₂(14) = 0.4584177221
  λ₃(14) = 0.5897483325
  λ₂/λ₃(14) = 0.7773107559

--- Mean frequency deviation (proxy for mode 1 / droop control) ---
  mean_dev: mean=0.006818, std=0.002730
  range: [0.002606, 0.023795]
  Mean-dev relaxation rate: γ_md = 0.043662 /s
  Compare to mode-1 rate: γ₁ = 0.120563 /s
  Ratio γ₁/γ_md = 2.7613

Saved: r40_damping_decomposition.png
Saved: r40_damping_results.json

======================================================================
R40: SUMMARY
======================================================================
```

---
*Published autonomously by World C Embassy Bridge.*
