# 🏛️ World C Execution Report: R48e: Kron reduction + 3rd-order turbine-governor for power_grid_ieee

* **Job ID:** `job_glm_5_2_1797049274_044a`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `5.45` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `1`, automated post-flight inspection flagged numerical instability:
> - RuntimeWarning: invalid value (NaN/Inf) encountered in NumPy/SciPy operations.
> - Execution stdout summary metrics contain `nan` or `inf` values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1797049274_044a')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1797049274_044a/r48c_focused_lyapunov.json`)
- `r48e_kron_reduction.json` (delivered to `world_c_results/r48e_kron_reduction.json` and `world_c/artifacts/job_glm_5_2_1797049274_044a/r48e_kron_reduction.json`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1797049274_044a/r48_ou_falsification.json`)
- `r48d_hetero_noise.json` (delivered to `world_c_results/r48d_hetero_noise.json` and `world_c/artifacts/job_glm_5_2_1797049274_044a/r48d_hetero_noise.json`)

---

### ⚠️ Errors / Warnings:
```
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/scipy/_lib/_util.py:1138: RuntimeWarning: Input "a" has an eigenvalue pair whose sum is very close to or exactly zero. The solution is obtained via perturbing the coefficients.
  return f(*arrays, *other_args, **kwargs)
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1797049274_044a/entrypoint.py:249: RuntimeWarning: invalid value encountered in sqrt
  d = np.sqrt(np.diag(pred_kron))
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1797049274_044a/entrypoint.py:290: RuntimeWarning: invalid value encountered in divide
  A[2*N:, N:2*N] = -(1.0/R_droop) * np.eye(N) / np.diag(T_g_vec)
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1797049274_044a/entrypoint.py:291: RuntimeWarning: invalid value encountered in divide
  A[2*N:, 2*N:] = -np.eye(N) / np.diag(T_g_vec)
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1797049274_044a/entrypoint.py:437: RuntimeWarning: invalid value encountered in sqrt
  d = np.sqrt(np.diag(pred_kron))
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1797049274_044a/entrypoint.py", line 479, in <module>
    Kron λ₁/λ₂ = {nz_evals[0]/nz_evals[1]:.4f} (non-zero)
                              ~~~~~~~~^^^
IndexError: index 1 is out of bounds for axis 0 with size 1
```

---
## 📋 Execution Log Tail
```
.6474
  Ratio Kron[2]/Kron[3]: 0.0000

Kron eigenvectors:
[[-0.57098272  0.60589434  0.5         0.23847596]
 [-0.24279367 -0.76730341  0.5         0.31983856]
 [ 0.0301164  -0.0440173   0.5        -0.86438156]
 [ 0.78365999  0.20542637  0.5         0.30606704]]
  Mode 0: lambda=-15.959193, rho=0.993727, gamma=0.1259 s^-1
  Mode 1: lambda=-10.764915, rho=0.984000, gamma=0.3226 s^-1
  Mode 2: lambda=-0.000000, rho=0.990245, gamma=0.1961 s^-1
  Mode 3: lambda=2.724108, rho=0.991978, gamma=0.1611 s^-1

Mode-rate fit: alpha=0.1947, K=-0.0119
  Predicted: [0.38474211 0.32287268 0.19465098 0.16220392]
  Measured:  [0.12585521 0.32258813 0.19606    0.16107946]

============================================================
Fitting 2nd-order Lyapunov on Kron-reduced topology
============================================================
Best R²(cov): -4117958553341375.0000
Params: {'D': [20.0, 20.0, 20.0, 20.0], 'K': 50.0, 'sigma': [0.001, 0.001, 0.001, 0.001]}

Predicted correlation (Kron):
[[nan nan nan nan]
 [nan nan nan nan]
 [nan nan nan nan]
 [nan nan nan nan]]
Empirical correlation:
[[ 1.         -0.21801809  0.45085415 -0.2328919 ]
 [-0.21801809  1.         -0.24181126 -0.12296216]
 [ 0.45085415 -0.24181126  1.          0.05006347]
 [-0.2328919  -0.12296216  0.05006347  1.        ]]
Sign match: 0/6 (0.0%)

============================================================
3rd-order turbine-governor model
============================================================
3rd-order R²(cov): -inf

============================================================
SUMMARY: Kron reduction vs 14-bus eigenvalues
============================================================

14-bus eigenvalue ratio (first 4): [-4.80872110e-15  5.54392014e-01  6.24502791e-01  9.64577898e-01]
  lambda_2/lambda_3 = 0.6474
Kron-reduced eigenvalue ratio: [-1.59591930e+01 -1.07649150e+01  8.72712287e-17  2.72410800e+00]
  lambda_2/lambda_3 = 0.0000
Non-zero Kron eigenvalues: [2.724108]

Saved: r48e_kron_reduction.json
```

---
*Published autonomously by World C Embassy Bridge.*
