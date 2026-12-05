# 🏛️ World C Execution Report: R39: Mode-Ratio Envelope Test on Real IEEE 14-Bus Frequency Data

* **Job ID:** `job_glm_5_2_1796438088_91d8`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `4.38` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r39_mode_ratio_envelope`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r39_mode_ratio_envelope', resume_from_job_id='job_glm_5_2_1796438088_91d8')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r39_mode_ratio_envelope')`.

---

## 📦 Generated Artifacts
- `r39_mode_ratio_envelope_test.png` (delivered to `world_c_results/r39_mode_ratio_envelope_test.png` and `world_c/artifacts/job_glm_5_2_1796438088_91d8/r39_mode_ratio_envelope_test.png`)
- `r39_mode_ratio_results.json` (delivered to `world_c_results/r39_mode_ratio_results.json` and `world_c/artifacts/job_glm_5_2_1796438088_91d8/r39_mode_ratio_results.json`)

---

## 📋 Execution Log Tail
```
247   1.7525803
 2.4787019  2.83897097 3.64380876 3.94480111 4.73901903 5.14360549
 5.62635999 6.48320958]
λ₂ = 0.4584177221
λ₃ = 0.5897483325
λ₂/λ₃ = 0.7773107559

======================================================================
PART 6: RECURRENCE ANALYSIS ON kuramoto_r
======================================================================
kuramoto_r: mean=0.994771, std=0.001074
  range: [0.988998, 0.996779]
  First 10: [0.992333 0.992504 0.99275  0.993058 0.993418 0.993813 0.994229 0.994649
 0.995058 0.99544 ]
  Last 10: [0.995129 0.995129 0.995129 0.995129 0.995129 0.995129 0.995129 0.995129
 0.995129 0.995129]
  First half mean: 0.994411
  Second half mean: 0.995132
  Welch t-test p-value: 8.731201e-28

  RQA of kuramoto_r:
    N: 980.000000
    recurrence_rate: 1.000000
    determinism: 0.998978
    laminarity: 0.998980
    shannon_entropy: 9.933691
    mean_diag_length: 490.500000
    max_diag_length: 979.000000
    RR: 1.000000
    DET: 0.998978
    LAM: 0.998980
    ENT: 9.933691
    ENTR: 9.933691
    L: 490.500000
    Lmax: 979.000000

======================================================================
PART 7: VISUALIZATION
======================================================================
Saved: r39_mode_ratio_envelope_test.png
Saved: r39_mode_ratio_results.json

======================================================================
R39: SUMMARY
======================================================================

4-bus induced subgraph (buses 1,2,3,4 from IEEE 14-bus):
  Edges: 4 (1-2, 2-3, 2-4, 3-4)
  λ₂ = 1.000000, λ₃ = 3.000000
  λ₂/λ₃ = 0.333333 (topological mode-ratio envelope)

Full 14-bus:
  λ₂ = 0.458418, λ₃ = 0.589748
  λ₂/λ₃ = 0.777311

Weighted correlation Laplacian:
  λ₂ = 0.511555, λ₃ = 0.816758
  λ₂/λ₃ = 0.626324

Key question: does the empirical relaxation rate ratio match the topological λ₂/λ₃?
If yes → dynamics are purely Kuramoto on this topology.
If no  → non-Kuramoto physics (inertia, droop control, noise) is present.
```

---
*Published autonomously by World C Embassy Bridge.*
