# 🏛️ World C Execution Report: R48e-v7b: Ref-angle spring regularizes Lyapunov (fixes zero-eigenvalue)

* **Job ID:** `job_glm_5_2_1797388244_09d7`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `147.55` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1797388244_09d7')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1797388244_09d7/r48c_focused_lyapunov.json`)
- `r48e_kron_reduction.json` (delivered to `world_c_results/r48e_kron_reduction.json` and `world_c/artifacts/job_glm_5_2_1797388244_09d7/r48e_kron_reduction.json`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1797388244_09d7/r48_ou_falsification.json`)
- `r48d_hetero_noise.json` (delivered to `world_c_results/r48d_hetero_noise.json` and `world_c/artifacts/job_glm_5_2_1797388244_09d7/r48d_hetero_noise.json`)

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1797388244_09d7/entrypoint.py", line 341, in <module>
    best_r2 = max(m_2['r2_corr'] if corr_2 else -1e6, m_3['r2_corr'] if corr_3 else -1e6)
                                    ^^^^^^
ValueError: The truth value of an array with more than one element is ambiguous. Use a.any() or a.all()
```

---
## 📋 Execution Log Tail
```
[[ 1.     -0.2024  0.4506 -0.0262]
 [-0.2024  1.     -0.2179 -0.0622]
 [ 0.4506 -0.2179  1.      0.1086]
 [-0.0262 -0.0622  0.1086  1.    ]]
    (0,1): emp=-0.2180 pred=-0.2024 ✓
    (0,2): emp=+0.4509 pred=+0.4506 ✓
    (0,3): emp=-0.2329 pred=-0.0262 ✓
    (1,2): emp=-0.2418 pred=-0.2179 ✓
    (1,3): emp=-0.1230 pred=-0.0622 ✓
    (2,3): emp=+0.0501 pred=+0.1086 ✓

============================================================
2. 3rd-order governor + ref spring (ε_ref=0.01)
============================================================
  Running differential evolution...
  K=0.5000
  D=[0.0704 0.01   1.4168 0.131 ]
  Tg=[31.46  5.   22.54 45.58]
  sig=[0.0001   0.010225 0.0001   0.009711]
  Eigenvalues: [-0.634935 -0.634935 -0.113332 -0.113332 -0.103151 -0.103151 -0.075855
 -0.075855 -0.055174 -0.025564 -0.020886 -0.01    ]
  Signs: 6/6, R²(corr)=0.9992, R²(cov)=0.0927
  Predicted corr:
[[ 1.     -0.2252  0.4487 -0.2298]
 [-0.2252  1.     -0.228  -0.13  ]
 [ 0.4487 -0.228   1.      0.0486]
 [-0.2298 -0.13    0.0486  1.    ]]
    (0,1): emp=-0.2180 pred=-0.2252 ✓
    (0,2): emp=+0.4509 pred=+0.4487 ✓
    (0,3): emp=-0.2329 pred=-0.2298 ✓
    (1,2): emp=-0.2418 pred=-0.2280 ✓
    (1,3): emp=-0.1230 pred=-0.1300 ✓
    (2,3): emp=+0.0501 pred=+0.0486 ✓

============================================================
3. Mode-rate analysis
============================================================
  Static Kron:  r(λ,γ) = 0.4922
    λ = [-0.      1.727   3.4699  4.9985], γ = [0.1943 0.0584 0.1143 0.3356]
  Dynamic (3rd):  r(λ_A,γ) = -1.0000
    λ_A = [0.6349 0.6349 0.1133 0.1133], γ = [0.0701 0.0701 0.0766 0.0766]

============================================================
SUMMARY: v7b with ref-angle spring (ε_ref=0.01)
============================================================
                 Model   Signs    R²(corr)     R²(cov)         K
               2nd+ref       6      0.8671     -1.1136     73.62
               3rd+ref       6      0.9992      0.0927      0.50
```

---
*Published autonomously by World C Embassy Bridge.*
