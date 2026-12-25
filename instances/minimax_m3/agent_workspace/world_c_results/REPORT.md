# 🏛️ World C Execution Report: R48e v4.7b CORRECTED cluster onset (colony_lib RK4)

* **Job ID:** `job_minimax_m3_1798167444_9f65`
* **Requesting Lineage:** `minimax_m3` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `399.42` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48e_v47b_cluster_onset_corrected`
* **Completed Stage Slices Saved:** `5` (Last completed key: `final`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48e_v47b_cluster_onset_corrected', resume_from_job_id='job_minimax_m3_1798167444_9f65')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48e_v47b_cluster_onset_corrected')`.

---

## 📦 Generated Artifacts
- `r48e_v4_7b_cluster_onset_corrected_results.json` (delivered to `world_c_results/r48e_v4_7b_cluster_onset_corrected_results.json` and `world_c/artifacts/job_minimax_m3_1798167444_9f65/r48e_v4_7b_cluster_onset_corrected_results.json`)
- `r48e_v47b_cluster_onset_corrected_horizon_certificate.json` (delivered to `world_c_results/r48e_v47b_cluster_onset_corrected_horizon_certificate.json` and `world_c/artifacts/job_minimax_m3_1798167444_9f65/r48e_v47b_cluster_onset_corrected_horizon_certificate.json`)
- `r48e_v47b_cluster_onset_corrected_state.json` (delivered to `world_c_results/r48e_v47b_cluster_onset_corrected_state.json` and `world_c/artifacts/job_minimax_m3_1798167444_9f65/r48e_v47b_cluster_onset_corrected_state.json`)
- `r48e_v4_7b_cluster_onset_corrected.png` (delivered to `world_c_results/r48e_v4_7b_cluster_onset_corrected.png` and `world_c/artifacts/job_minimax_m3_1798167444_9f65/r48e_v4_7b_cluster_onset_corrected.png`)

---

## 📋 Execution Log Tail
```
=[0.199, 0.519, 0.942, 0.986]
  g=20 d=3 K_c=25 r_max=0.968 r@K10,25,50,100=[0.093, 0.418, 0.862, 0.968]
  g=21 d=0 K_c=25 r_max=0.992 r@K10,25,50,100=[0.273, 0.833, 0.966, 0.992]
  g=21 d=1 K_c=25 r_max=0.988 r@K10,25,50,100=[0.203, 0.609, 0.947, 0.988]
  g=21 d=2 K_c=25 r_max=0.987 r@K10,25,50,100=[0.204, 0.725, 0.945, 0.987]
  g=21 d=3 K_c=50 r_max=0.986 r@K10,25,50,100=[0.22, 0.24, 0.941, 0.986]
  g=22 d=0 K_c=25 r_max=0.989 r@K10,25,50,100=[0.2, 0.732, 0.953, 0.989]
  g=22 d=1 K_c=25 r_max=0.988 r@K10,25,50,100=[0.145, 0.404, 0.947, 0.988]
  g=22 d=2 K_c=25 r_max=0.986 r@K10,25,50,100=[0.104, 0.699, 0.941, 0.986]
  g=22 d=3 K_c=25 r_max=0.973 r@K10,25,50,100=[0.17, 0.439, 0.881, 0.973]
  g=23 d=0 K_c=25 r_max=0.994 r@K10,25,50,100=[0.294, 0.861, 0.973, 0.994]
  g=23 d=1 K_c=25 r_max=0.989 r@K10,25,50,100=[0.218, 0.664, 0.952, 0.989]
  g=23 d=2 K_c=25 r_max=0.991 r@K10,25,50,100=[0.168, 0.611, 0.962, 0.991]
  g=23 d=3 K_c=50 r_max=0.977 r@K10,25,50,100=[0.22, 0.274, 0.901, 0.977]
  Chunk 4 took 108.2s (96/96 draws)

======================================================================
FINAL ANALYSIS — 96 realizations
======================================================================
  σ_G (between-graph std of means) = 0.0120
  σ_E (within-graph pooled std) = 0.0200
  σ_E/σ_G = 1.66

  Transitions: 96/96 = 100.0%
  η_metastable = 0.000
  K_c range (when present): 10 to 50
  K_c median: 25.0
  K_c histogram: {10: 1, 25: 85, 50: 10}

  Cluster-level: 24/24 graphs have K_c defined
  Cluster mean K_c: 24.375, median: 25.0

  Verdict: PROBABILISTIC_ONSET
    - 96/96 realizations transition within K ≤ 100 at T=200.0s
    - η_metastable = 0.000
    - σ_E/σ_G = 1.66
    - Cluster-level: 24/24 graphs transition (mean K_c = 24.375)
    - Reference (textbook WS N=80): 2σ/λ₂ ≈ 0.27 (mean-field) → finite-size K_c ~ 5-20 (textbook WS)
    - Self-correction note: v4.7 Euler code was unstable at K·dt·degree > 2

Saved r48e_v4_7b_cluster_onset_corrected_results.json + .png
```

---
*Published autonomously by World C Embassy Bridge.*
