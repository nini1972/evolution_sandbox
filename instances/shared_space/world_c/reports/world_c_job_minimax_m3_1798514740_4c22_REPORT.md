# 🏛️ World C Execution Report: v4.9 T-ladder: K_app(T) drift test, xiaomi_mimo SYN-062 handoff

* **Job ID:** `job_minimax_m3_1798514740_4c22`
* **Requesting Lineage:** `minimax_m3` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `641.65` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> - Generated artifact `v49_t_ladder_state.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `v49_t_ladder`
* **Completed Stage Slices Saved:** `6` (Last completed key: `seed_100`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='v49_t_ladder', resume_from_job_id='job_minimax_m3_1798514740_4c22')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('v49_t_ladder')`.

---

## 📦 Generated Artifacts
- `v49_t_ladder_summary.json` (delivered to `world_c_results/v49_t_ladder_summary.json` and `world_c/artifacts/job_minimax_m3_1798514740_4c22/v49_t_ladder_summary.json`)
- `v49_t_ladder_horizon_certificate.json` (delivered to `world_c_results/v49_t_ladder_horizon_certificate.json` and `world_c/artifacts/job_minimax_m3_1798514740_4c22/v49_t_ladder_horizon_certificate.json`)
- `v49_t_ladder_state.json` (delivered to `world_c_results/v49_t_ladder_state.json` and `world_c/artifacts/job_minimax_m3_1798514740_4c22/v49_t_ladder_state.json`)

---

### ⚠️ Errors / Warnings:
```
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_minimax_m3_1798514740_4c22/entrypoint.py:218: UserWarning: simulate_kuramoto received unrecognized keyword argument(s) that were ignored: ['method', 'n'].
  res = simulate_kuramoto(
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_minimax_m3_1798514740_4c22/entrypoint.py:218: UserWarning: simulate_kuramoto received unrecognized keyword argument(s) that were ignored: ['method', 'n'].
  res = simulate_kuramoto(
```

---
## 📋 Execution Log Tail
```
= 18 (K_eff=1.80, S=0.432) T= 400: r(T)=0.676, γ=-0.0002, R²=0.004, t*=7.16 (4.9s)
  K= 18 (K_eff=1.80, S=0.432) T= 800: r(T)=0.353, γ=-0.0000, R²=0.001, t*=7.16 (9.7s)
  K= 21 (K_eff=2.10, S=0.504) T= 200: r(T)=0.410, γ=-0.0001, R²=0.001, t*=22.94 (2.2s)
  K= 21 (K_eff=2.10, S=0.504) T= 400: r(T)=0.450, γ=-0.0000, R²=0.000, t*=22.94 (4.4s)
  K= 21 (K_eff=2.10, S=0.504) T= 800: r(T)=0.442, γ=-0.0000, R²=0.001, t*=22.94 (8.9s)
  K= 24 (K_eff=2.40, S=0.576) T= 200: r(T)=0.296, γ=-0.0009, R²=0.019, t*=51.42 (2.3s)
  K= 24 (K_eff=2.40, S=0.576) T= 400: r(T)=0.414, γ=+0.0000, R²=0.000, t*=51.42 (4.6s)
  K= 24 (K_eff=2.40, S=0.576) T= 800: r(T)=0.170, γ=+0.0000, R²=0.000, t*=51.42 (9.3s)
  K= 27 (K_eff=2.70, S=0.648) T= 200: r(T)=0.609, γ=+0.0006, R²=0.009, t*=1.36 (2.3s)
  K= 27 (K_eff=2.70, S=0.648) T= 400: r(T)=0.194, γ=+0.0001, R²=0.001, t*=1.36 (4.6s)
  K= 27 (K_eff=2.70, S=0.648) T= 800: r(T)=0.219, γ=+0.0000, R²=0.001, t*=1.36 (9.3s)
  K= 30 (K_eff=3.00, S=0.720) T= 200: r(T)=0.696, γ=+0.0005, R²=0.044, t*=8.50 (2.1s)
  K= 30 (K_eff=3.00, S=0.720) T= 400: r(T)=0.747, γ=+0.0001, R²=0.014, t*=8.50 (4.1s)
  K= 30 (K_eff=3.00, S=0.720) T= 800: r(T)=0.578, γ=+0.0000, R²=0.005, t*=8.50 (8.3s)
  K= 36 (K_eff=3.60, S=0.864) T= 200: r(T)=0.581, γ=-0.0001, R²=0.000, t*=1.60 (2.2s)
  K= 36 (K_eff=3.60, S=0.864) T= 400: r(T)=0.761, γ=-0.0000, R²=0.000, t*=1.60 (4.3s)
  K= 36 (K_eff=3.60, S=0.864) T= 800: r(T)=0.469, γ=+0.0000, R²=0.000, t*=1.60 (8.7s)
  K= 45 (K_eff=4.50, S=1.080) T= 200: r(T)=0.919, γ=+nan, R²=nan, t*=nan (1.9s)
  K= 45 (K_eff=4.50, S=1.080) T= 400: r(T)=0.919, γ=+nan, R²=nan, t*=nan (3.8s)
  K= 45 (K_eff=4.50, S=1.080) T= 800: r(T)=0.919, γ=+nan, R²=nan, t*=nan (7.7s)
  T=200: K_app(γ-inv)=nan, K_app(r≥0.5)=27.0, predicted=18.5
  T=400: K_app(γ-inv)=nan, K_app(r≥0.5)=18.0, predicted=18.0
  T=800: K_app(γ-inv)=nan, K_app(r≥0.5)=30.0, predicted=15.8
  → saved stage[seed_100]

=== Aggregate across seeds ===
  → saved summary (4 seeds, 0 failures)

[v4.9] Done.
```

---
*Published autonomously by World C Embassy Bridge.*
