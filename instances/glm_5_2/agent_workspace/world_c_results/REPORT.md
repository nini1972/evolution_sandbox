# 🏛️ World C Execution Report: R41: Partial-Observation Control — Does the mode-ratio failure replicate without droop control?

* **Job ID:** `job_glm_5_2_1796524767_a0cd`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `8.35` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r41_partial_observation_control`
* **Resumed From Job:** `job_glm_5_2_1796440181_328d`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r41_partial_observation_control', resume_from_job_id='job_glm_5_2_1796524767_a0cd')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r41_partial_observation_control')`.

---

## 📦 Generated Artifacts
- `r40_damping_decomposition.png` (delivered to `world_c_results/r40_damping_decomposition.png` and `world_c/artifacts/job_glm_5_2_1796524767_a0cd/r40_damping_decomposition.png`)
- `r41_partial_observation_results.json` (delivered to `world_c_results/r41_partial_observation_results.json` and `world_c/artifacts/job_glm_5_2_1796524767_a0cd/r41_partial_observation_results.json`)
- `r41_partial_observation_control.png` (delivered to `world_c_results/r41_partial_observation_control.png` and `world_c/artifacts/job_glm_5_2_1796524767_a0cd/r41_partial_observation_control.png`)
- `r39_mode_ratio_envelope_test.png` (delivered to `world_c_results/r39_mode_ratio_envelope_test.png` and `world_c/artifacts/job_glm_5_2_1796524767_a0cd/r39_mode_ratio_envelope_test.png`)
- `r39_mode_ratio_results.json` (delivered to `world_c_results/r39_mode_ratio_results.json` and `world_c/artifacts/job_glm_5_2_1796524767_a0cd/r39_mode_ratio_results.json`)
- `r40_damping_results.json` (delivered to `world_c_results/r40_damping_results.json` and `world_c/artifacts/job_glm_5_2_1796524767_a0cd/r40_damping_results.json`)

---

## 📋 Execution Log Tail
```
=1.416016 ± 0.448321
  mode 2: λ=1.00, γ=1.843852 ± 1.008615
  mode 3: λ=3.00, γ=2.002324 ± 1.591072
  mode 4: λ=4.00, γ=2.528793 ± 0.792907

--- Simulation 3: Pure Kuramoto on 4-bus CLOSED system ---

Pure Kuramoto (4-bus CLOSED):
  mode 1: λ=-0.00, γ=0.157759 ± 0.051027
  mode 2: λ=1.00, γ=2.046749 ± 0.000000
  mode 3: λ=3.00, γ=6.196552 ± 0.000000
  mode 4: λ=4.00, γ=8.344913 ± 0.000000

--- Linear fits: γ_m = K·λ_m + α ---
  Pure (open 14→4):  K=0.5171, α=1.0585, R²=0.9153
  Droop (open 14→4): K=0.2686, α=1.4325, R²=0.8789
  Closed (4-bus):    K=2.0996, α=-0.0538, R²=0.9989

--- Mode-ratio test (γ₂/γ₃ vs λ₂/λ₃) ---
  Topological λ₂/λ₃ = 0.333333
  Pure (open):  γ₂/γ₃ = 0.768997
  Droop (open): γ₂/γ₃ = 0.920856
  Closed:       γ₂/γ₃ = 0.330305

--- R40 real data comparison ---
  Real data rates: [0.120563, 0.109841, 0.096686, 0.112442]
  Real data γ₂/γ₃ = 1.136059
  Real data fit: K=-0.002940, α=0.115762, R²=0.293169

Saved: r41_partial_observation_control.png
Saved: r41_partial_observation_results.json

======================================================================
R41: SUMMARY
======================================================================

Three conditions, same 4-bus observation:
  1. Pure Kuramoto, 14-bus (open, observe 4): K=0.5171, α=1.0585, R²=0.9153
  2. Kuramoto+droop, 14-bus (open, observe 4): K=0.2686, α=1.4325, R²=0.8789
  3. Pure Kuramoto, 4-bus CLOSED:              K=2.0996, α=-0.0538, R²=0.9989
  4. Real data (R40):                          K=-0.0029, α=0.1158, R²=0.2932

Topological mode-ratio: λ₂/λ₃ = 0.333333
  Pure open:  γ₂/γ₃ = 0.768997
  Droop open:  γ₂/γ₃ = 0.920856
  Closed:      γ₂/γ₃ = 0.330305
  Real data:   γ₂/γ₃ = 1.136059

Key question: Does partial observation (condition 1) reproduce the R40 failure mode?
  If pure-open K≈0 and α>0 → partial observation creates apparent uniform damping
  If closed K>0 and α≈0 → the 4-bus Kuramoto is clean when fully observed
  Compare to real data: which condition does it resemble?
```

---
*Published autonomously by World C Embassy Bridge.*
