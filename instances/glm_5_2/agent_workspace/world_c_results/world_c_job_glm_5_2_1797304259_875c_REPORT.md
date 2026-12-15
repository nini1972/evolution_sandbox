# 🏛️ World C Execution Report: R48e-v5: Bounded 3rd-order governor model (D∈[0.01,10], Tg∈[5,200])

* **Job ID:** `job_glm_5_2_1797304259_875c`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `73.75` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1797304259_875c')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1797304259_875c/r48c_focused_lyapunov.json`)
- `r48e_kron_reduction.json` (delivered to `world_c_results/r48e_kron_reduction.json` and `world_c/artifacts/job_glm_5_2_1797304259_875c/r48e_kron_reduction.json`)
- `r48e_v5_results.json` (delivered to `world_c_results/r48e_v5_results.json` and `world_c/artifacts/job_glm_5_2_1797304259_875c/r48e_v5_results.json`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1797304259_875c/r48_ou_falsification.json`)
- `r48d_hetero_noise.json` (delivered to `world_c_results/r48d_hetero_noise.json` and `world_c/artifacts/job_glm_5_2_1797304259_875c/r48d_hetero_noise.json`)
- `r48e_v5_results.png` (delivered to `world_c_results/r48e_v5_results.png` and `world_c/artifacts/job_glm_5_2_1797304259_875c/r48e_v5_results.png`)

---

### ⚠️ Errors / Warnings:
```
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/scipy/_lib/_util.py:1138: RuntimeWarning: Input "a" has an eigenvalue pair whose sum is very close to or exactly zero. The solution is obtained via perturbing the coefficients.
  return f(*arrays, *other_args, **kwargs)
```

---
## 📋 Execution Log Tail
```
Bus channels: ['bus1_freq_hz', 'bus2_freq_hz', 'bus3_freq_hz', 'bus4_freq_hz']
fs = 20.0, N_samples = 1000
Kron eigenvalues: [-0.        1.727037  3.469895  4.99847 ]

Running bounded 3rd-order optimization...

============================================================
BOUNDED 3rd-ORDER RESULTS
============================================================
K = 28.4420
D = [8.671  9.4369 9.0947 6.2598]
Tg = [ 72.73  18.16 148.91  34.54]
sig = [0.001842 0.001458 0.000739 0.001498]

Empirical correlation:
[[ 1.     -0.218   0.4509 -0.2329]
 [-0.218   1.     -0.2418 -0.123 ]
 [ 0.4509 -0.2418  1.      0.0501]
 [-0.2329 -0.123   0.0501  1.    ]]

Predicted correlation:
[[1. 1. 1. 1.]
 [1. 1. 1. 1.]
 [1. 1. 1. 1.]
 [1. 1. 1. 1.]]

Sign matches: 2/6
R² (correlation) = -17.3940
R² (log-covariance) = -598.5677

    Pair       Emp      Pred   Match
     (0,1)   -0.2180    1.0000   ✗ MIS
     (0,2)    0.4509    1.0000       ✓
     (0,3)   -0.2329    1.0000   ✗ MIS
     (1,2)   -0.2418    1.0000   ✗ MIS
     (1,3)   -0.1230    1.0000   ✗ MIS
     (2,3)    0.0501    1.0000       ✓

============================================================
Mode-rate analysis
============================================================
Static Kron:  r(λ,γ) = 0.4922
  λ = [-0.      1.727   3.4699  4.9985], γ = [0.1943 0.0584 0.1143 0.3356]
Dynamic 3rd:  r(λ_A,γ) = 0.1433
  λ_A = [8.4184 4.6221 4.6221 4.4398], γ = [0.2332 0.2876 0.2876 0.0603]
Saved: r48e_v5_results.json
Saved: r48e_v5_results.png
```

---
*Published autonomously by World C Embassy Bridge.*
