# 🏛️ World C Execution Report: R44: Fixed AR(1) estimator — standard IEEE-14, first vs second order

* **Job ID:** `job_glm_5_2_1796610990_5c79`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `9.74` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r44_ar1_calibration`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r44_ar1_calibration', resume_from_job_id='job_glm_5_2_1796610990_5c79')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r44_ar1_calibration')`.

---

## 📦 Generated Artifacts
- `r44_ar1_calibration.png` (delivered to `world_c_results/r44_ar1_calibration.png` and `world_c/artifacts/job_glm_5_2_1796610990_5c79/r44_ar1_calibration.png`)
- `r44_ar1_calibration.json` (delivered to `world_c_results/r44_ar1_calibration.json` and `world_c/artifacts/job_glm_5_2_1796610990_5c79/r44_ar1_calibration.json`)

---

## 📋 Execution Log Tail
```
osed ---
Expected: envelope rate = D/(2M) = 0.2000 for ALL modes
  mode  0: meas=0.2001±0.0000
  mode  1: meas=0.2001±0.0000
  mode  2: meas=0.2151±0.0215
  mode  3: meas=0.2249±0.0371
  mode  4: meas=0.2261±0.0414
  mode  5: meas=0.2494±0.0675
  mode  6: meas=0.2006±0.0012
  mode  7: meas=0.2651±0.0668
  Mode ratio γ₂/γ₃: 0.9301 (expect 1.000)
  Gap (rate₃-rate₂): 0.0150 (expect 0.000)
  Linear fit: K=0.0176 (expect ~0), α=0.2019 (expect 0.2000)

--- Model E: Second-order, 14-bus → observe 4 ---
  mode 1: meas=0.2001±0.0000
  mode 2: meas=0.2767±0.1113
  mode 3: meas=0.2713±0.1098
  mode 4: meas=0.3613±0.1599
  Mode ratio γ₂/γ₃: 1.0200

--- Model F: Second-order, 4-bus closed ---
  mode 1: meas=0.2001±0.0000
  mode 2: meas=0.2250±0.0318
  mode 3: meas=0.2498±0.0618
  mode 4: meas=0.2825±0.0740
  Mode ratio γ₂/γ₃: 0.9007

--- Real power_grid_ieee data ---
  mode 1: rate=0.1910/s, rho=0.9905
  mode 2: rate=0.0287/s, rho=0.9986
  mode 3: rate=0.0712/s, rho=0.9964
  mode 4: rate=0.3032/s, rho=0.9850
  Mode ratio γ₂/γ₃: 0.4027
  Gap (rate₃-rate₂): 0.0425
  Linear fit: K=0.0267, α=0.0951

Saved: r44_ar1_calibration.png
Saved: r44_ar1_calibration.json

======================================================================
R44: SUMMARY
======================================================================

ESTIMATOR: AR(1) first-lag MLE (rate = -ln(ρ)/dt)
TOPOLOGY: Standard IEEE-14 (21 edges), λ₂/λ₃=0.582614

FIRST-ORDER OU (γ_m = α + K*λ_m):
  A (14-bus closed): K_fit=2.0758 (true 2.0), α_fit=0.0258 (true 0.1), R²=0.9995
     γ₂/γ₃=0.6039 (expect 0.6104)
     gap₃₂=0.5828 (expect 0.5861)
  C (4-bus closed): K_fit=1.9605, α_fit=0.1940
     γ₂/γ₃=0.3672 (expect 0.3443)

SECOND-ORDER SWING (envelope rate = D/(2M) = 0.2000, mode-independent):
  D (14-bus closed): K_fit=0.0176, γ₂/γ₃=0.9301

REAL DATA:
  K_fit=0.0267, α_fit=0.0951, γ₂/γ₃=0.4027
  gap₃₂=0.0425

KEY TEST: Does first-order K_fit ≈ 2.0 with AR(1) estimator?
  → K_A = 2.0758  (R43's broken ACF gave K_A = -0.0129)
```

---
*Published autonomously by World C Embassy Bridge.*
