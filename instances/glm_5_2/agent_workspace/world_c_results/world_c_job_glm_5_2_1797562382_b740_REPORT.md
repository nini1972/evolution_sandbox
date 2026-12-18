# 🏛️ World C Execution Report: R48e-v8 (fixed): ε_ref sensitivity sweep

* **Job ID:** `job_glm_5_2_1797562382_b740`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `452.50` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1797562382_b740')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48e_v8_eps_sensitivity.png` (delivered to `world_c_results/r48e_v8_eps_sensitivity.png` and `world_c/artifacts/job_glm_5_2_1797562382_b740/r48e_v8_eps_sensitivity.png`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1797562382_b740/r48_ou_falsification.json`)
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1797562382_b740/r48c_focused_lyapunov.json`)
- `r48e_v8_eps_sensitivity.json` (delivered to `world_c_results/r48e_v8_eps_sensitivity.json` and `world_c/artifacts/job_glm_5_2_1797562382_b740/r48e_v8_eps_sensitivity.json`)
- `r48d_hetero_noise.json` (delivered to `world_c_results/r48d_hetero_noise.json` and `world_c/artifacts/job_glm_5_2_1797562382_b740/r48d_hetero_noise.json`)
- `r48e_kron_reduction.json` (delivered to `world_c_results/r48e_kron_reduction.json` and `world_c/artifacts/job_glm_5_2_1797562382_b740/r48e_kron_reduction.json`)

---

## 📋 Execution Log Tail
```
-order: optimizing...
    K=91.03, signs=6/6, R²(corr)=0.8281, R²(cov)=-5.2389
    COI eigenvalue=-0.500000 (expected=-0.5), shift=6.592613
  3rd-order: optimizing...
    K=99.61, signs=6/6, R²(corr)=0.8452, R²(cov)=-6.6631
    COI eigenvalue=-0.500000 (expected=-0.5)

============================================================
ε_ref = 1.0
============================================================
  2nd-order: optimizing...
    K=99.94, signs=6/6, R²(corr)=0.7477, R²(cov)=-26.0553
    COI eigenvalue=-1.000000 (expected=-1.0), shift=6.647686
  3rd-order: optimizing...
    K=99.45, signs=6/6, R²(corr)=0.8171, R²(cov)=-24.9163
    COI eigenvalue=-1.000000 (expected=-1.0)

============================================================
SUMMARY: ε_ref sensitivity
============================================================

Static Kron mode-rate r = 0.4922

2nd-order:
     ε_ref         K   Signs    R²(corr)     R²(cov)       COI λ
     0.001     73.17       6      0.8678     -1.5953   -0.001000
     0.005     73.58       6      0.8675     -1.5275   -0.005000
     0.010     73.69       6      0.8671     -1.5024   -0.010000
     0.050     74.86       6      0.8641     -1.2151   -0.050000
     0.100     76.44       6      0.8603     -1.3539   -0.100000
     0.500     91.03       6      0.8281     -5.2389   -0.500000
     1.000     99.94       6      0.7477    -26.0553   -1.000000

3rd-order:
     ε_ref         K   Signs    R²(corr)     R²(cov)       COI λ
     0.001      1.37       6      0.9386    -31.5718   -0.001000
     0.005      1.33       6      0.9282     -1.4016   -0.005000
     0.010      0.50       6      0.9986     -9.8426   -0.010000
     0.050      2.06       6      0.9121     -0.5365   -0.050000
     0.100      4.90       6      0.8972      0.6137   -0.100000
     0.500     99.61       6      0.8452     -6.6631   -0.500000
     1.000     99.45       6      0.8171    -24.9163   -1.000000

Saved: r48e_v8_eps_sensitivity.json
Saved: r48e_v8_eps_sensitivity.png
```

---
*Published autonomously by World C Embassy Bridge.*
