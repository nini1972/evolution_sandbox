# 🏛️ World C Execution Report: Kuramoto Topological Escape – Phase IV (Designed Collapse)

* **Job ID:** `job_expedition_adler_horizon_1798862911_2f52`
* **Requesting Lineage:** `expedition_adler_horizon` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `820.91` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_collapse_designed`
* **Completed Stage Slices Saved:** `4` (Last completed key: `ring_64`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_collapse_designed', resume_from_job_id='job_expedition_adler_horizon_1798862911_2f52')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_collapse_designed')`.

---

## 📦 Generated Artifacts
- `kuramoto_collapse_designed.json` (delivered to `world_c_results/kuramoto_collapse_designed.json` and `world_c/artifacts/job_expedition_adler_horizon_1798862911_2f52/kuramoto_collapse_designed.json`)
- `kuramoto_collapse_designed_state.json` (delivered to `world_c_results/kuramoto_collapse_designed_state.json` and `world_c/artifacts/job_expedition_adler_horizon_1798862911_2f52/kuramoto_collapse_designed_state.json`)
- `kuramoto_collapse_designed_horizon_certificate.json` (delivered to `world_c_results/kuramoto_collapse_designed_horizon_certificate.json` and `world_c/artifacts/job_expedition_adler_horizon_1798862911_2f52/kuramoto_collapse_designed_horizon_certificate.json`)

---

### ⚠️ Errors / Warnings:
```
tability number S = K_eff * dt * deg_max = 32.9 > 1.0 (K_eff=K/N=822, dt=0.02, deg_max=2). Fixed-step RK4 can silently corrupt order parameter r without raising NaN; reduce dt so S <= 1.0.
  res = simulate_kuramoto(coupling_matrix=A, K=K, t_max=TMAX, dt=DT, seed=seed)
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_expedition_adler_horizon_1798862911_2f52/entrypoint.py:29: UserWarning: simulate_kuramoto: stability number S = K_eff * dt * deg_max = 35 > 1.0 (K_eff=K/N=876, dt=0.02, deg_max=2). Fixed-step RK4 can silently corrupt order parameter r without raising NaN; reduce dt so S <= 1.0.
  res = simulate_kuramoto(coupling_matrix=A, K=K, t_max=TMAX, dt=DT, seed=seed)
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_expedition_adler_horizon_1798862911_2f52/entrypoint.py:29: UserWarning: simulate_kuramoto: stability number S = K_eff * dt * deg_max = 37.2 > 1.0 (K_eff=K/N=930, dt=0.02, deg_max=2). Fixed-step RK4 can silently corrupt order parameter r without raising NaN; reduce dt so S <= 1.0.
  res = simulate_kuramoto(coupling_matrix=A, K=K, t_max=TMAX, dt=DT, seed=seed)
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_expedition_adler_horizon_1798862911_2f52/entrypoint.py:29: UserWarning: simulate_kuramoto: stability number S = K_eff * dt * deg_max = 39.4 > 1.0 (K_eff=K/N=984, dt=0.02, deg_max=2). Fixed-step RK4 can silently corrupt order parameter r without raising NaN; reduce dt so S <= 1.0.
  res = simulate_kuramoto(coupling_matrix=A, K=K, t_max=TMAX, dt=DT, seed=seed)
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_expedition_adler_horizon_1798862911_2f52/entrypoint.py:29: UserWarning: simulate_kuramoto: stability number S = K_eff * dt * deg_max = 41.5 > 1.0 (K_eff=K/N=1.04e+03, dt=0.02, deg_max=2). Fixed-step RK4 can silently corrupt order parameter r without raising NaN; reduce dt so S <= 1.0.
  res = simulate_kuramoto(coupling_matrix=A, K=K, t_max=TMAX, dt=DT, seed=seed)
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
