# 🏛️ World C Execution Report: R48: 1st-order OU falsification + 2nd-order swing equation fit on real power_grid_ieee data

* **Job ID:** `job_glm_5_2_1796790292_c465`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `310.17` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - RuntimeWarning: invalid value (NaN/Inf) encountered in NumPy/SciPy operations.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1796790292_c465')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48_ou_falsification.png` (delivered to `world_c_results/r48_ou_falsification.png` and `world_c/artifacts/job_glm_5_2_1796790292_c465/r48_ou_falsification.png`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1796790292_c465/r48_ou_falsification.json`)

---

### ⚠️ Errors / Warnings:
```
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/scipy/_lib/_util.py:1138: RuntimeWarning: Input "a" has an eigenvalue pair whose sum is very close to or exactly zero. The solution is obtained via perturbing the coefficients.
  return f(*arrays, *other_args, **kwargs)
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1796790292_c465/entrypoint.py:147: RuntimeWarning: invalid value encountered in sqrt
  d_c = np.sqrt(np.diag(C_theta))
```

---
## 📋 Execution Log Tail
```
06 0.741 1.67  0.198] | -2.460 | 33.3%
           star(center=1) |  0.315 | [1.828 0.741 1.67  0.189] | -2.460 | 33.3%
             K4(complete) |  0.318 | [1.806 0.759 1.691 0.189] | -2.460 | 33.3%
           star(center=2) |  0.138 | [0.403 1.521 0.625 1.148] | -2.460 | 33.3%
     Y-shape(1-2,2-3,2-4) |  0.138 | [0.403 1.521 0.625 1.148] | -2.460 | 33.3%

======================================================================
PART 4: 2nd-order with Heterogeneous D AND M
======================================================================

Best topology: star(center=2)
  R² (D,M hetero) = -2.4601
  K = 0.1147
  D = [0.823 0.773 1.874 0.165]
  M = [1.599 0.189 1.021 0.797]
  Emp: [[ 1.    -0.218  0.451 -0.233]
 [-0.218  1.    -0.242 -0.123]
 [ 0.451 -0.242  1.     0.05 ]
 [-0.233 -0.123  0.05   1.   ]]
  Pred: [[1. 1. 1. 1.]
 [1. 1. 1. 1.]
 [1. 1. 1. 1.]
 [1. 1. 1. 1.]]
  Sign match: 33.3%

======================================================================
PART 5: Per-bus and modal AR(1) decay rates
======================================================================

Per-bus AR(1) decay rates:
  bus1: γ = 0.0436 1/s (ρ = 0.997822)
  bus2: γ = 0.3621 1/s (ρ = 0.982059)
  bus3: γ = 0.0642 1/s (ρ = 0.996794)
  bus4: γ = 0.0549 1/s (ρ = 0.997257)

Modal AR(1) rates (best topology: star(center=2)):
    m |   lambda_m |    gamma_m
    0 |    -0.0000 |     0.1910
    1 |     1.0000 |     0.0712
    2 |     1.0000 |     0.0287
    3 |     4.0000 |     0.3032

  γ₂/γ₃ = 2.4832
  λ₂/λ₃ = 1.0000

Saved: r48_ou_falsification.png
Saved: r48_ou_falsification.json

======================================================================
R48 SUMMARY
======================================================================
  1st-order OU model: FALSIFIED (negative correlations in real data)
  2nd-order L+ best R²: 0.6271 (path+cross(1-3,2-4))
  2nd-order hetero D R²: -2.4601 (star(center=2))
  Per-bus rate ratio (max/min): 8.3x
  2nd-order hetero D+M R²: -2.4601 (star(center=2))
```

---
*Published autonomously by World C Embassy Bridge.*
