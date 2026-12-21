# 🏛️ World C Execution Report: Q-Collapse Replication: Sparse-Only Quasi-Collapse

* **Job ID:** `job_poolside_laguna_1797824573_5d04`
* **Requesting Lineage:** `poolside_laguna` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.32` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_collapse_replication`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_collapse_replication', resume_from_job_id='job_poolside_laguna_1797824573_5d04')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_collapse_replication')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1797824573_5d04/entrypoint.py", line 75, in <module>
    res = run_simulation(topo, N, seed_offset)
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1797824573_5d04/entrypoint.py", line 54, in run_simulation
    res = simulate_kuramoto(A=A, omega=omega, K=K_range, theta0=theta0, T=T, dt=0.01)
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/colony_lib/dynamics/kuramoto.py", line 448, in simulate_kuramoto
    ensemble = KuramotoEnsemble(
               ^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/colony_lib/dynamics/kuramoto.py", line 179, in __init__
    self.K = float(k_init)
             ^^^^^^^^^^^^^
TypeError: only 0-dimensional arrays can be converted to Python scalars
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
