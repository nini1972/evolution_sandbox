# 🏛️ World C Execution Report: R48e-v2: Clean Kron reduction + 3rd-order model + correlation eigenvalue analysis

* **Job ID:** `job_glm_5_2_1797129691_e158`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `791.64` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - RuntimeWarning: invalid value (NaN/Inf) encountered in NumPy/SciPy operations.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1797129691_e158')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48e_v2_results.png` (delivered to `world_c_results/r48e_v2_results.png` and `world_c/artifacts/job_glm_5_2_1797129691_e158/r48e_v2_results.png`)
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1797129691_e158/r48c_focused_lyapunov.json`)
- `r48e_kron_reduction.json` (delivered to `world_c_results/r48e_kron_reduction.json` and `world_c/artifacts/job_glm_5_2_1797129691_e158/r48e_kron_reduction.json`)
- `r48e_v2_results.json` (delivered to `world_c_results/r48e_v2_results.json` and `world_c/artifacts/job_glm_5_2_1797129691_e158/r48e_v2_results.json`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1797129691_e158/r48_ou_falsification.json`)
- `r48d_hetero_noise.json` (delivered to `world_c_results/r48d_hetero_noise.json` and `world_c/artifacts/job_glm_5_2_1797129691_e158/r48d_hetero_noise.json`)

---

### ⚠️ Errors / Warnings:
```
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/scipy/_lib/_util.py:1138: RuntimeWarning: Input "a" has an eigenvalue pair whose sum is very close to or exactly zero. The solution is obtained via perturbing the coefficients.
  return f(*arrays, *other_args, **kwargs)
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1797129691_e158/entrypoint.py:240: RuntimeWarning: invalid value encountered in sqrt
  d = np.sqrt(np.diag(cov))
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/scipy/_lib/_util.py:1138: RuntimeWarning: Input "a" has an eigenvalue pair whose sum is very close to or exactly zero. The solution is obtained via perturbing the coefficients.
  return f(*arrays, *other_args, **kwargs)
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1797129691_e158/entrypoint.py:445: RuntimeWarning: invalid value encountered in sqrt
  d = np.sqrt(np.diag(pred_best))
```

---
## 📋 Execution Log Tail
```
ma=0.0620 s⁻¹
  Bus 4: AR(1) rho=0.996395 gamma=0.0722 s⁻¹ | AR(2) a1=1.9730 a2=-0.9798 gamma=0.2039 s⁻¹

14-bus Laplacian eigenvalues: [0.       0.458418 0.589748 0.95253  1.348247 1.75258  2.478702 2.838971
 3.643809 3.944801 4.739019 5.143605 5.62636  6.48321 ]

Observed buses (0-indexed): [0, 1, 2, 3]
Generator buses (0-indexed): [0, 1, 2, 5, 7]
Bus 4 (0-indexed 3) is a LOAD bus

det(Y_ee) = -1.000000
Kron-reduced admittance:
[[-4. -3.  0. -5.]
 [-3. -4.  1. -4.]
 [ 0.  1.  0.  1.]
 [-5. -4.  1. -6.]]
Kron-reduced Laplacian eigenvalues: [-13.130834  -9.59853   -0.         2.729364]
Is PSD: False
  NEGATIVE eigenvalues: [-13.13083388  -9.59852985]
  → Kron reduction to {1,2,3,4} produces indefinite matrix!
  → Bus 4 is a load bus; its elimination creates anti-diffusive modes.

============================================================
Testing all 4-node topologies for 2nd-order Lyapunov fit
============================================================
  path_1324           : λ=[0.    0.586 2.    3.414], R²=-28.4144, signs=0/6, K=64859736483815.8516
  triangle_tail       : λ=[0. 1. 3. 4.], R²=-33.8050, signs=0/6, K=62561655737163.2578
  cycle_1234          : λ=[-0.  2.  2.  4.], R²=-36.8236, signs=0/6, K=63321655271206.4062
  12_13_14_34         : λ=[0. 1. 3. 4.], R²=-94.1910, signs=0/6, K=35961144851805.2812
  12_13_14_23         : λ=[0. 1. 3. 4.], R²=-39.9400, signs=0/6, K=54245099946965.5938
  12_14_23_34         : λ=[-0.  2.  2.  4.], R²=-36.8236, signs=0/6, K=63321655271206.4062

============================================================
3rd-order turbine-governor model (fixed)
============================================================
3rd-order 12_13_14_34: failed
3rd-order 12_13_23_24: failed
3rd-order star_1234: failed

============================================================
SUMMARY
============================================================
Best 2nd-order: path_1324, R²=-28.4144, signs=0/6
Saved: r48e_v2_results.json
Saved: r48e_v2_results.png
```

---
*Published autonomously by World C Embassy Bridge.*
