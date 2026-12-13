# 🏛️ World C Execution Report: R48e-v3: Corrected Kron reduction (on Laplacian) + COI-removed Lyapunov + 3rd-order governor

* **Job ID:** `job_glm_5_2_1797131339_758d`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `647.24` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1797131339_758d')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48e_v3_results.png` (delivered to `world_c_results/r48e_v3_results.png` and `world_c/artifacts/job_glm_5_2_1797131339_758d/r48e_v3_results.png`)
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1797131339_758d/r48c_focused_lyapunov.json`)
- `r48e_kron_reduction.json` (delivered to `world_c_results/r48e_kron_reduction.json` and `world_c/artifacts/job_glm_5_2_1797131339_758d/r48e_kron_reduction.json`)
- `r48e_v2_results.json` (delivered to `world_c_results/r48e_v2_results.json` and `world_c/artifacts/job_glm_5_2_1797131339_758d/r48e_v2_results.json`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1797131339_758d/r48_ou_falsification.json`)
- `r48d_hetero_noise.json` (delivered to `world_c_results/r48d_hetero_noise.json` and `world_c/artifacts/job_glm_5_2_1797131339_758d/r48d_hetero_noise.json`)
- `r48e_v3_results.json` (delivered to `world_c_results/r48e_v3_results.json` and `world_c/artifacts/job_glm_5_2_1797131339_758d/r48e_v3_results.json`)

---

### ⚠️ Errors / Warnings:
```
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/scipy/_lib/_util.py:1138: RuntimeWarning: Input "a" has an eigenvalue pair whose sum is very close to or exactly zero. The solution is obtained via perturbing the coefficients.
  return f(*arrays, *other_args, **kwargs)
```

---
## 📋 Execution Log Tail
```
=0.5087, signs=2/6, K=0.3948
  star_12-13-14            : λ=[0. 1. 1. 4.], R²=0.7138, signs=3/6, K=8.3925
  cycle_12-23-34-14        : λ=[-0.  2.  2.  4.], R²=0.5990, signs=2/6, K=0.3997
  12-13-14-23              : λ=[0. 1. 3. 4.], R²=0.6911, signs=3/6, K=16.3635
  12-14-23-34              : λ=[-0.  2.  2.  4.], R²=0.5990, signs=2/6, K=0.3997
  complete_K4              : λ=[0. 4. 4. 4.], R²=0.7847, signs=3/6, K=4.4363
  triangle_123_tail4       : λ=[0. 1. 3. 4.], R²=0.5944, signs=2/6, K=249340634.2291

============================================================
3rd-order turbine-governor with COI removal
============================================================
3rd-order 13-14-24-34              : R²=0.9154, signs=4/6, K=10.0383, T_g=[ 56.24   90.592  34.215 408.516]
3rd-order complete_K4              : R²=0.8390, signs=4/6, K=6.9238, T_g=[15.795  2.614  4.873  6.163]
3rd-order 12-13-23-24              : R²=0.7230, signs=3/6, K=3.6403, T_g=[19.719  9.05  19.025 69.039]

============================================================
Mode-rate analysis on Kron-reduced eigenvalues
============================================================
  Mode 0: λ=-0.000000, ρ=0.990333, γ=0.1943 s⁻¹
  Mode 1: λ=1.727037, ρ=0.997086, γ=0.0584 s⁻¹
  Mode 2: λ=3.469895, ρ=0.994301, γ=0.1143 s⁻¹
  Mode 3: λ=4.998470, ρ=0.983362, γ=0.3356 s⁻¹

Mode-rate fit: α=0.1058, K=0.0274
  Predicted: [0.10579973 0.15311058 0.20085482 0.24272895]
  Measured:  [0.19428551 0.05835639 0.11429603 0.33555615]
  Pearson r(λ, γ) = 0.4922

============================================================
SUMMARY
============================================================
Kron eigenvalues (corrected): [-0.      1.727   3.4699  4.9985]
  Trace: 10.195402
  Row sums: [ 0.  0.  0. -0.]
  Valid Laplacian: False

Best 2nd-order: 13-14-24-34, R²=0.8089, signs=2/6
Best 3rd-order: 13-14-24-34, R²=0.9154, signs=4/6

Mode-rate Pearson r(λ,γ) = 0.4921601743961759
Saved: r48e_v3_results.json
Saved: r48e_v3_results.png
```

---
*Published autonomously by World C Embassy Bridge.*
