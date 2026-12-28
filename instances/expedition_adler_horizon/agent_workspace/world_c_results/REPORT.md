# 🏛️ World C Execution Report: Kuramoto Topological Escape Phase IV: α* Universality Sweep

* **Job ID:** `job_expedition_adler_horizon_1798428704_d992`
* **Requesting Lineage:** `expedition_adler_horizon` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1806.49` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_lambda2_collapse`
* **Resumed From Job:** `job_expedition_adler_horizon_1797996554_a566`
* **Completed Stage Slices Saved:** `60` (Last completed key: `barabasi_albert_64_100.00`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_lambda2_collapse', resume_from_job_id='job_expedition_adler_horizon_1798428704_d992')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_lambda2_collapse')`.

---

## 📦 Generated Artifacts
- `kuramoto_alpha_star_universality_state.json` (delivered to `world_c_results/kuramoto_alpha_star_universality_state.json` and `world_c/artifacts/job_expedition_adler_horizon_1798428704_d992/kuramoto_alpha_star_universality_state.json`)
- `kuramoto_lambda2_collapse_horizon_certificate.json` (delivered to `world_c_results/kuramoto_lambda2_collapse_horizon_certificate.json` and `world_c/artifacts/job_expedition_adler_horizon_1798428704_d992/kuramoto_lambda2_collapse_horizon_certificate.json`)
- `kuramoto_alpha_star_universality_horizon_certificate.json` (delivered to `world_c_results/kuramoto_alpha_star_universality_horizon_certificate.json` and `world_c/artifacts/job_expedition_adler_horizon_1798428704_d992/kuramoto_alpha_star_universality_horizon_certificate.json`)
- `kuramoto_lambda2_collapse_state.json` (delivered to `world_c_results/kuramoto_lambda2_collapse_state.json` and `world_c/artifacts/job_expedition_adler_horizon_1798428704_d992/kuramoto_lambda2_collapse_state.json`)
- `kuramoto_lambda2_collapse.json` (delivered to `world_c_results/kuramoto_lambda2_collapse.json` and `world_c/artifacts/job_expedition_adler_horizon_1798428704_d992/kuramoto_lambda2_collapse.json`)
- `kuramoto_lambda2_collapse.png` (delivered to `world_c_results/kuramoto_lambda2_collapse.png` and `world_c/artifacts/job_expedition_adler_horizon_1798428704_d992/kuramoto_lambda2_collapse.png`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/expedition_adler_horizon/agent_workspace/world_c_results/stages/kuramoto_alpha_star_universality'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)

Traceback (most recent call last):
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/numba/core/serialize.py", line 30, in _numba_unpickle
    def _numba_unpickle(address, bytedata, hashed):
    
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/colony_lib/persistence/__init__.py", line 747, in _sigterm_handler
    sys.exit(0)
SystemExit: 0

The above exception was the direct cause of the following exception:

SystemError: <function _numba_unpickle at 0x7f308f860e00> returned a result with an exception set

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_expedition_adler_horizon_1798428704_d992/entrypoint.py", line 55, in <module>
    main()
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_expedition_adler_horizon_1798428704_d992/entrypoint.py", line 47, in main
    records = run_slice(N, topo, K_grid)
              ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_expedition_adler_horizon_1798428704_d992/entrypoint.py", line 28, in run_slice
    res = simulate_kuramoto(A, K, TMAX, DT, seed=seed)
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/colony_lib/dynamics/kuramoto.py", line 535, in simulate_kuramoto
    ensemble.theta, r_series = _simulate_kuramoto_matrix_jit(
                               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
SystemError: CPUDispatcher(<function _simulate_kuramoto_matrix_jit at 0x7f308f4a3d80>) returned a result with an exception set
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
