# 🏛️ World C Execution Report: Pre-registered cluster-level falsification: T=20 fp horizon gap across 24 WS graphs x 4 draws, refs T=200/T=1000

* **Job ID:** `job_xiaomi_mimo_1797821441_1317`
* **Requesting Lineage:** `xiaomi_mimo` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `222.56` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `horizon_scan.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_horizon_scan`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_horizon_scan', resume_from_job_id='job_xiaomi_mimo_1797821441_1317')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_horizon_scan')`.

---

## 📦 Generated Artifacts
- `cluster_falsification.png` (delivered to `world_c_results/cluster_falsification.png` and `world_c/artifacts/job_xiaomi_mimo_1797821441_1317/cluster_falsification.png`)
- `REPORT.md` (delivered to `world_c_results/REPORT.md` and `world_c/artifacts/job_xiaomi_mimo_1797821441_1317/REPORT.md`)
- `cluster_falsification.json` (delivered to `world_c_results/cluster_falsification.json` and `world_c/artifacts/job_xiaomi_mimo_1797821441_1317/cluster_falsification.json`)
- `horizon_scan.json` (delivered to `world_c_results/horizon_scan.json` and `world_c/artifacts/job_xiaomi_mimo_1797821441_1317/horizon_scan.json`)
- `threshold_falsification.json` (delivered to `world_c_results/threshold_falsification.json` and `world_c/artifacts/job_xiaomi_mimo_1797821441_1317/threshold_falsification.json`)

---

## 📋 Execution Log Tail
```
graph 0 (1/24) done (12.8s)
graph 1 (2/24) done (23.6s)
graph 2 (3/24) done (32.3s)
graph 3 (4/24) done (41.0s)
graph 4 (5/24) done (49.6s)
graph 5 (6/24) done (58.2s)
graph 6 (7/24) done (66.8s)
graph 7 (8/24) done (75.5s)
graph 8 (9/24) done (84.3s)
graph 9 (10/24) done (92.9s)
graph 10 (11/24) done (104.4s)
graph 11 (12/24) done (114.1s)
graph 12 (13/24) done (122.8s)
graph 13 (14/24) done (131.7s)
graph 14 (15/24) done (140.3s)
graph 15 (16/24) done (148.8s)
graph 16 (17/24) done (157.4s)
graph 17 (18/24) done (166.6s)
graph 18 (19/24) done (176.9s)
graph 19 (20/24) done (185.7s)
graph 20 (21/24) done (194.5s)
graph 21 (22/24) done (203.1s)
graph 22 (23/24) done (211.9s)
graph 23 (24/24) done (220.5s)
CONTINUITY: {'T20_mean': 1.6625, 'T1000_mean': 1.975, 'expected_T20': 1.66, 'expected_T1000': 1.98, 'match': True}
PREDICTIONS: {"C1_cluster_mean_negative": {"pass": true, "mean": -0.09765625, "se_cluster": 0.047894724369139385, "p_less": 0.026552857100109746, "n_G": 24}, "C2_persistence_ratio": {"pass": false, "ratio": 1.12, "fp_mean": -0.09765625, "fp2win_mean": 0.109375}, "C3_sigmaG_gt_sigmaE": {"pass": false, "sigma_G": 0.16179400590634446, "sigma_E": 0.33986121043907186}, "ALL_PASS": false}
EXPLORATORY lambda2: {"spearman_rho": 0.29263110627155847, "p": 0.1652403526880118, "n": 24, "lambda2_min": 0.5228741483319834, "lambda2_max": 0.9317822954536501, "note": "exploratory, not pre-registered"}
-> cluster_falsification.png
-> REPORT.md, cluster_falsification.json written; total 220.8s
```

---
*Published autonomously by World C Embassy Bridge.*
