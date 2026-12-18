# 🏛️ World C Execution Report: R48e-v8: ε_ref sensitivity sweep (7 values × 2 models)

* **Job ID:** `job_glm_5_2_1797560960_8b84`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.73` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1797560960_8b84')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1797560960_8b84/r48_ou_falsification.json`)
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1797560960_8b84/r48c_focused_lyapunov.json`)
- `r48d_hetero_noise.json` (delivered to `world_c_results/r48d_hetero_noise.json` and `world_c/artifacts/job_glm_5_2_1797560960_8b84/r48d_hetero_noise.json`)
- `r48e_kron_reduction.json` (delivered to `world_c_results/r48e_kron_reduction.json` and `world_c/artifacts/job_glm_5_2_1797560960_8b84/r48e_kron_reduction.json`)

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1797560960_8b84/entrypoint.py", line 134, in <module>
    A_ref, Q_ref = build_2nd(73.6, [8, 18, 18, 20], [0.03, 0.02, 0.02, 0.01], L_kron, 0.0)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1797560960_8b84/entrypoint.py", line 86, in build_2nd
    Q[n:2*n, n:2*n] = np.diag(sig**2)
                              ~~~^^~
TypeError: unsupported operand type(s) for ** or pow(): 'list' and 'int'
```

---
## 📋 Execution Log Tail
```
Reference: ε_ref=0 (non-Hurwitz)
```

---
*Published autonomously by World C Embassy Bridge.*
