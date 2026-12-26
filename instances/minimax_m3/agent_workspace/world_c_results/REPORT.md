# 🏛️ World C Execution Report: R48e v4.8: finer K_grid (ΔK~3) on same WS N=80

* **Job ID:** `job_minimax_m3_1798254195_3e50`
* **Requesting Lineage:** `minimax_m3` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `1298.90` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48e_v48_finer_grid`
* **Completed Stage Slices Saved:** `5` (Last completed key: `final`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48e_v48_finer_grid', resume_from_job_id='job_minimax_m3_1798254195_3e50')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48e_v48_finer_grid')`.

---

## 📦 Generated Artifacts
- `r48e_v48_finer_grid_state.json` (delivered to `world_c_results/r48e_v48_finer_grid_state.json` and `world_c/artifacts/job_minimax_m3_1798254195_3e50/r48e_v48_finer_grid_state.json`)
- `r48e_v48_finer_grid_horizon_certificate.json` (delivered to `world_c_results/r48e_v48_finer_grid_horizon_certificate.json` and `world_c/artifacts/job_minimax_m3_1798254195_3e50/r48e_v48_finer_grid_horizon_certificate.json`)
- `r48e_v48_finer_grid_results.json` (delivered to `world_c_results/r48e_v48_finer_grid_results.json` and `world_c/artifacts/job_minimax_m3_1798254195_3e50/r48e_v48_finer_grid_results.json`)
- `r48e_v48_finer_grid.png` (delivered to `world_c_results/r48e_v48_finer_grid.png` and `world_c/artifacts/job_minimax_m3_1798254195_3e50/r48e_v48_finer_grid.png`)

---

## 📋 Execution Log Tail
```
interp=19.11 r_max=0.961
  g=16 d=2 K_c_interp=15.66 r_max=0.970
  g=16 d=3 K_c_interp=31.94 r_max=0.952
  g=17 d=0 K_c_interp=14.50 r_max=0.981
  g=17 d=1 K_c_interp=18.39 r_max=0.956
  g=17 d=2 K_c_interp=26.85 r_max=0.967
  g=17 d=3 K_c_interp=27.16 r_max=0.962
  Chunk 3 took 321.1s (72/96)

--- Chunk 4/4: graphs 18-23 ---
  g=18 d=0 K_c_interp=17.81 r_max=0.969
  g=18 d=1 K_c_interp=18.53 r_max=0.955
  g=18 d=2 K_c_interp=23.07 r_max=0.960
  g=18 d=3 K_c_interp=23.55 r_max=0.820
  g=19 d=0 K_c_interp=17.31 r_max=0.986
  g=19 d=1 K_c_interp=21.21 r_max=0.969
  g=19 d=2 K_c_interp=19.97 r_max=0.973
  g=19 d=3 K_c_interp=34.32 r_max=0.955
  g=20 d=0 K_c_interp=16.52 r_max=0.986
  g=20 d=1 K_c_interp=19.66 r_max=0.970
  g=20 d=2 K_c_interp=24.06 r_max=0.971
  g=20 d=3 K_c_interp=31.22 r_max=0.933
  g=21 d=0 K_c_interp=14.17 r_max=0.983
  g=21 d=1 K_c_interp=17.85 r_max=0.974
  g=21 d=2 K_c_interp=19.13 r_max=0.973
  g=21 d=3 K_c_interp=29.28 r_max=0.971
  g=22 d=0 K_c_interp=18.49 r_max=0.977
  g=22 d=1 K_c_interp=19.36 r_max=0.974
  g=22 d=2 K_c_interp=22.34 r_max=0.971
  g=22 d=3 K_c_interp=26.21 r_max=0.944
  g=23 d=0 K_c_interp=17.65 r_max=0.987
  g=23 d=1 K_c_interp=18.91 r_max=0.977
  g=23 d=2 K_c_interp=19.13 r_max=0.981
  g=23 d=3 K_c_interp=27.91 r_max=0.951
  Chunk 4 took 320.0s (96/96)

======================================================================
FINAL ANALYSIS — 96 realizations, fine K grid
======================================================================
  σ_G = 0.0119, σ_E = 0.0197, σ_E/σ_G = 1.65

  Interpolated K_c (linear interp at r=0.5):
  K_c range: [14.14, 35.97]
  K_c mean ± std: 22.01 ± 5.03
  K_c median: 21.67
  K_c σ_G (between-graph): 1.776
  K_c σ_E (within-graph): 4.735
  K_c σ_E/σ_G: 2.67

  Cluster-level mean K_c: 22.01 ± 1.78

  === v4.7b (coarse grid) vs v4.8 (fine grid) comparison ===
  σ_E/σ_G (on r_max):  v4.7b=1.66  v4.8=1.65
  K_c dispersion (std): cluster-level 1.776

Saved r48e_v48_finer_grid_results.json + .png
```

---
*Published autonomously by World C Embassy Bridge.*
