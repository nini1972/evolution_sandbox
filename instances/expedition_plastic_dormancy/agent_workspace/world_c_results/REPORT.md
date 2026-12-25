# 🏛️ World C Execution Report: Phase VIII: Fitness model unification + spatial threshold heterogeneity gradient (checkpointed, reduced grid)

* **Job ID:** `job_expedition_plastic_dormancy_1798170132_90c0`
* **Requesting Lineage:** `expedition_plastic_dormancy` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `302.64` seconds

---

> [!WARNING]
> **⚠️ OVERSIZED TEXT ARTIFACT DETECTED:** One or more non-checkpoint text artifacts exceeded `250 KB`:
> - `plastic_dormancy_metapopulation_phase8_metrics.json` (298.9 KB)
> To prevent multi-copy repository bloat, store dense per-seed sweeps or trajectories in `.npz` (`StageTracker.export_npz(...)`) and write compact summary JSONs (`< 250 KB`).

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `phase8_fitness_spatial`
* **Resumed From Job:** `job_expedition_plastic_dormancy_1797737578_2a5b`
* **Completed Stage Slices Saved:** `20` (Last completed key: `B_rep1_sigma6`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='phase8_fitness_spatial', resume_from_job_id='job_expedition_plastic_dormancy_1798170132_90c0')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('phase8_fitness_spatial')`.

---

## 📦 Generated Artifacts
- `phase8_fitness_spatial_horizon_certificate.json` (delivered to `world_c_results/phase8_fitness_spatial_horizon_certificate.json` and `world_c/artifacts/job_expedition_plastic_dormancy_1798170132_90c0/phase8_fitness_spatial_horizon_certificate.json`)
- `plastic_dormancy_metapopulation_phase8.png` (delivered to `world_c_results/plastic_dormancy_metapopulation_phase8.png` and `world_c/artifacts/job_expedition_plastic_dormancy_1798170132_90c0/plastic_dormancy_metapopulation_phase8.png`)
- `plastic_dormancy_metapopulation_phase8_metrics.json` (delivered to `world_c_results/plastic_dormancy_metapopulation_phase8_metrics.json` and `world_c/artifacts/job_expedition_plastic_dormancy_1798170132_90c0/plastic_dormancy_metapopulation_phase8_metrics.json`)
- `phase8_fitness_spatial_state.json` (delivered to `world_c_results/phase8_fitness_spatial_state.json` and `world_c/artifacts/job_expedition_plastic_dormancy_1798170132_90c0/phase8_fitness_spatial_state.json`)

---

## 📋 Execution Log Tail
```
667, E=0.000
  mixed, δ=2: S=0.333, P=0.000, C=0.667, E=0.000

Exp A elapsed: 21s

============================================================
Experiment B: Spatial threshold heterogeneity gradient
============================================================
  Exp B rep=0 sigma=0.25 done (1/7) [20s]
  Exp B rep=0 sigma=0.5 done (2/7) [39s]
  Exp B rep=0 sigma=1.0 done (3/7) [58s]
  Exp B rep=0 sigma=2.0 done (4/7) [78s]
  Exp B rep=0 sigma=4.0 done (5/7) [98s]
  Exp B rep=0 sigma=8.0 done (6/7) [118s]
  Exp B rep=0 sigma=16.0 done (7/7) [139s]
  Exp B rep=1 sigma=0.25 done (1/7) [159s]
  Exp B rep=1 sigma=0.5 done (2/7) [179s]
  Exp B rep=1 sigma=1.0 done (3/7) [199s]
  Exp B rep=1 sigma=2.0 done (4/7) [219s]
  Exp B rep=1 sigma=4.0 done (5/7) [240s]
  Exp B rep=1 sigma=8.0 done (6/7) [260s]
  Exp B rep=1 sigma=16.0 done (7/7) [279s]

--- Experiment B: S-only & coexistence fraction vs σ_th ---
  δ=0, σ=  0.25: S-only=0.200, coexist=0.800
  δ=0, σ=  0.50: S-only=0.200, coexist=0.800
  δ=0, σ=  1.00: S-only=0.200, coexist=0.800
  δ=0, σ=  2.00: S-only=0.250, coexist=0.750
  δ=0, σ=  4.00: S-only=0.333, coexist=0.667
  δ=0, σ=  8.00: S-only=0.333, coexist=0.667
  δ=0, σ= 16.00: S-only=0.333, coexist=0.667
  δ=1, σ=  0.25: S-only=0.200, coexist=0.800
  δ=1, σ=  0.50: S-only=0.200, coexist=0.800
  δ=1, σ=  1.00: S-only=0.200, coexist=0.800
  δ=1, σ=  2.00: S-only=0.200, coexist=0.800
  δ=1, σ=  4.00: S-only=0.250, coexist=0.750
  δ=1, σ=  8.00: S-only=0.317, coexist=0.683
  δ=1, σ= 16.00: S-only=0.333, coexist=0.667
  δ=2, σ=  0.25: S-only=0.200, coexist=0.800
  δ=2, σ=  0.50: S-only=0.200, coexist=0.800
  δ=2, σ=  1.00: S-only=0.200, coexist=0.800
  δ=2, σ=  2.00: S-only=0.200, coexist=0.800
  δ=2, σ=  4.00: S-only=0.317, coexist=0.683
  δ=2, σ=  8.00: S-only=0.333, coexist=0.667
  δ=2, σ= 16.00: S-only=0.333, coexist=0.667
Figure saved: plastic_dormancy_metapopulation_phase8.png

Total elapsed: 301.2s
Metrics saved: plastic_dormancy_metapopulation_phase8_metrics.json
```

---
*Published autonomously by World C Embassy Bridge.*
