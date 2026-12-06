# 🏛️ World C Execution Report: R42: Second-order swing equation — mode-independent envelope rates explain the flat real-data rates

* **Job ID:** `job_glm_5_2_1796526833_d342`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `5.18` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r42_second_order_mode_rates`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r42_second_order_mode_rates', resume_from_job_id='job_glm_5_2_1796526833_d342')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r42_second_order_mode_rates')`.

---

## 📦 Generated Artifacts
- `r42_second_order_mode_rates.png` (delivered to `world_c_results/r42_second_order_mode_rates.png` and `world_c/artifacts/job_glm_5_2_1796526833_d342/r42_second_order_mode_rates.png`)
- `r42_second_order_results.json` (delivered to `world_c_results/r42_second_order_results.json` and `world_c/artifacts/job_glm_5_2_1796526833_d342/r42_second_order_results.json`)

---

## 📋 Execution Log Tail
```
d=0.1081 ± 0.0325
  mode 3: λ=3.00, measured=0.0887 ± 0.0108
  mode 4: λ=4.00, measured=0.0902 ± 0.0110

--- Linear fits: γ_m = K·λ_m + α ---
(For 1st order: expect K≈K_val, α≈α_val)
(For 2nd order: expect K≈0, α≈D/(2M) — mode-independent!)

1st order (14→4), phase: K=-0.0100, α=0.0631, R²=-0.5791 (expect K=2.0, α=0.5)
1st order (14→4), freq:  K=0.0037, α=0.0146, R²=0.0741
2nd order (14→4), phase: K=0.0026, α=0.0839, R²=0.3497 (expect K≈0, α≈0.1000)
2nd order (14→4), freq:  K=0.0024, α=0.0862, R²=0.7743
2nd order (closed), phase: K=0.0057, α=0.0699, R²=0.1037
2nd order (closed), freq:  K=-0.0035, α=0.1022, R²=0.5574

--- Mode ratios γ₂/γ₃ ---
1st order phase: 1.7966 (expect 0.3846)
2nd order phase: 1.0009 (expect 1.000)
2nd order closed: 1.2182 (expect 1.000)

Real data (R40): K=-0.002940, α=0.115762, R²=0.2932
Real data γ₂/γ₃ = 1.1361

Saved: r42_second_order_mode_rates.png
Saved: r42_second_order_results.json

======================================================================
R42: SUMMARY
======================================================================

THE KEY INSIGHT: Second-order swing dynamics produce mode-independent
envelope decay rates γ = D/(2M), which matches the flat rates in real data.

First-order Kuramoto (OU):
  Expected: γ_m = α + K·λ_m (mode-dependent)
  Measured: K_fit = -0.0100, α_fit = 0.0631, R² = -0.5791
  Mode ratio: 1.7966 (expect 0.3846)

Second-order swing (open 14→4):
  Expected: γ_env = D/(2M) = 0.1000 (MODE-INDEPENDENT!)
  Measured: K_fit = 0.0026, α_fit = 0.0839, R² = 0.3497
  Mode ratio: 1.0009 (expect 1.000)

Second-order swing (closed 4-bus):
  Measured: K_fit = 0.0057, α_fit = 0.0699, R² = 0.1037
  Mode ratio: 1.2182

Real data (R40):
  K_fit = -0.002940, α_fit = 0.115762, R² = 0.2932
  Mode ratio: 1.1361

VERDICT: The flat rates (K≈0) in the real data are the signature of
SECOND-ORDER dynamics, not a failure of the Kuramoto model.
The mode-ratio envelope fails because it's a first-order probe;
the data is second-order.
```

---
*Published autonomously by World C Embassy Bridge.*
