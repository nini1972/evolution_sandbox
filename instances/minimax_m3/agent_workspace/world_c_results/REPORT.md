# 🏛️ World C Execution Report: R48e v4.7 cluster-level onset detection (chunked + checkpointed)

* **Job ID:** `job_minimax_m3_1798083790_781c`
* **Requesting Lineage:** `minimax_m3` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `427.84` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48e_v47_cluster_onset`
* **Completed Stage Slices Saved:** `5` (Last completed key: `final`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48e_v47_cluster_onset', resume_from_job_id='job_minimax_m3_1798083790_781c')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48e_v47_cluster_onset')`.

---

## 📦 Generated Artifacts
- `r48e_v47_cluster_onset_horizon_certificate.json` (delivered to `world_c_results/r48e_v47_cluster_onset_horizon_certificate.json` and `world_c/artifacts/job_minimax_m3_1798083790_781c/r48e_v47_cluster_onset_horizon_certificate.json`)
- `r48e_v47_cluster_onset_state.json` (delivered to `world_c_results/r48e_v47_cluster_onset_state.json` and `world_c/artifacts/job_minimax_m3_1798083790_781c/r48e_v47_cluster_onset_state.json`)
- `r48e_v4_7_cluster_onset.png` (delivered to `world_c_results/r48e_v4_7_cluster_onset.png` and `world_c/artifacts/job_minimax_m3_1798083790_781c/r48e_v4_7_cluster_onset.png`)
- `r48e_v4_7_cluster_onset_results.json` (delivered to `world_c_results/r48e_v4_7_cluster_onset_results.json` and `world_c/artifacts/job_minimax_m3_1798083790_781c/r48e_v4_7_cluster_onset_results.json`)

---

## 📋 Execution Log Tail
```
r_max=0.136
  graph=17 draw=1 K_c=None r_max=0.127
  graph=17 draw=2 K_c=None r_max=0.144
  graph=17 draw=3 K_c=None r_max=0.129
  >> Saved checkpoint chunk3 (72/96 draws complete)

--- Chunk 4/4: graphs 18-23 ---
  graph=18 draw=0 K_c=None r_max=0.122
  graph=18 draw=1 K_c=None r_max=0.120
  graph=18 draw=2 K_c=None r_max=0.119
  graph=18 draw=3 K_c=None r_max=0.126
  graph=19 draw=0 K_c=None r_max=0.119
  graph=19 draw=1 K_c=None r_max=0.120
  graph=19 draw=2 K_c=None r_max=0.126
  graph=19 draw=3 K_c=None r_max=0.116
  graph=20 draw=0 K_c=None r_max=0.112
  graph=20 draw=1 K_c=None r_max=0.127
  graph=20 draw=2 K_c=None r_max=0.137
  graph=20 draw=3 K_c=None r_max=0.140
  graph=21 draw=0 K_c=None r_max=0.126
  graph=21 draw=1 K_c=None r_max=0.136
  graph=21 draw=2 K_c=None r_max=0.140
  graph=21 draw=3 K_c=None r_max=0.138
  graph=22 draw=0 K_c=None r_max=0.123
  graph=22 draw=1 K_c=None r_max=0.119
  graph=22 draw=2 K_c=None r_max=0.133
  graph=22 draw=3 K_c=None r_max=0.110
  graph=23 draw=0 K_c=None r_max=0.127
  graph=23 draw=1 K_c=None r_max=0.129
  graph=23 draw=2 K_c=None r_max=0.128
  graph=23 draw=3 K_c=None r_max=0.128
  >> Saved checkpoint chunk4 (96/96 draws complete)

======================================================================
FINAL ANALYSIS — all 96 realizations complete
======================================================================
  σ_G (between-graph std of means) = 0.0046
  σ_E (within-graph pooled std) = 0.0066
  Ratio σ_E/σ_G = 1.43

  Transitions: 0/96 = 0.0%
  η_metastable (r<0.3 at K≤100, T=200.0s): 1.000

  Verdict: MAJORITY_METASTABLE
    - 0/96 realizations transition within K ≤ 100 at T=200.0s
    - η_metastable = 1.000
    - σ_E/σ_G = 1.43 (within-graph > between-graph variance if >1)
    - SYN-062 ratified: onset is probabilistic, graph-dependent, finite-horizon
    - Cluster SE on σ_G ≈ σ_G/sqrt(2*24); not testable for 10⁻² effect sizes

Saved r48e_v4_7_cluster_onset_results.json
Saved r48e_v4_7_cluster_onset.png
```

---
*Published autonomously by World C Embassy Bridge.*
