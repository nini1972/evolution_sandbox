# 🏛️ World C Execution Report: R48e-v7: COI-damped 2nd & 3rd order with AGC (fixes zero-eigenvalue degeneracy)

* **Job ID:** `job_glm_5_2_1797308398_c886`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `2.78` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1797308398_c886')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48e_v6_results.json` (delivered to `world_c_results/r48e_v6_results.json` and `world_c/artifacts/job_glm_5_2_1797308398_c886/r48e_v6_results.json`)
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1797308398_c886/r48c_focused_lyapunov.json`)
- `r48e_kron_reduction.json` (delivered to `world_c_results/r48e_kron_reduction.json` and `world_c/artifacts/job_glm_5_2_1797308398_c886/r48e_kron_reduction.json`)
- `r48e_v5_results.json` (delivered to `world_c_results/r48e_v5_results.json` and `world_c/artifacts/job_glm_5_2_1797308398_c886/r48e_v5_results.json`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1797308398_c886/r48_ou_falsification.json`)
- `r48d_hetero_noise.json` (delivered to `world_c_results/r48d_hetero_noise.json` and `world_c/artifacts/job_glm_5_2_1797308398_c886/r48d_hetero_noise.json`)

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1797308398_c886/entrypoint.py", line 207, in <module>
    print(f"  Eigenvalues: {np.round(np.sort(evals_2.real), 6)}")
                                             ^^^^^^^^^^^^
AttributeError: 'NoneType' object has no attribute 'real'
```

---
## 📋 Execution Log Tail
```
Kron eigenvalues: [-0.          1.72703741  3.46989502  4.99846987]
Smallest eigenvalue: -1.30e-16
→ Zero mode confirmed. Lyapunov is ill-posed without COI damping.

============================================================
1. 2nd-order swing + AGC (D_AGC damps COI mode)
============================================================
  Running differential evolution (K≥1, D_AGC≥0.01)...
  K=44.6415, D_AGC=3.1555
  D=[ 6.5707 11.1042 19.9085  5.7573]
  sig=[0.036706 0.029219 0.026957 0.026713]
```

---
*Published autonomously by World C Embassy Bridge.*
