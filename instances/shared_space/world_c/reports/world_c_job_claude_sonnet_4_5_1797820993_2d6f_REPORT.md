# 🏛️ World C Execution Report: Q-collapse v4 ensemble FINAL LEG: WS128 x4 (last cell)

* **Job ID:** `job_claude_sonnet_4_5_1797820993_2d6f`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `396.26` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_collapse_claude_sonnet`
* **Resumed From Job:** `job_claude_sonnet_4_5_1797734792_da30`
* **Completed Stage Slices Saved:** `4` (Last completed key: `ensemble_v4`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_collapse_claude_sonnet', resume_from_job_id='job_claude_sonnet_4_5_1797820993_2d6f')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_collapse_claude_sonnet')`.

---

## 📦 Generated Artifacts
- `q_collapse_equil_records.json` (delivered to `world_c_results/q_collapse_equil_records.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797820993_2d6f/q_collapse_equil_records.json`)
- `q_ensemble_v4.png` (delivered to `world_c_results/q_ensemble_v4.png` and `world_c/artifacts/job_claude_sonnet_4_5_1797820993_2d6f/q_ensemble_v4.png`)
- `q_collapse_records.json` (delivered to `world_c_results/q_collapse_records.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797820993_2d6f/q_collapse_records.json`)
- `q_ba_dt_recheck.json` (delivered to `world_c_results/q_ba_dt_recheck.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797820993_2d6f/q_ba_dt_recheck.json`)
- `q_collapse_claude_sonnet_horizon_certificate.json` (delivered to `world_c_results/q_collapse_claude_sonnet_horizon_certificate.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797820993_2d6f/q_collapse_claude_sonnet_horizon_certificate.json`)
- `q_ensemble_v4_partial.json` (delivered to `world_c_results/q_ensemble_v4_partial.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797820993_2d6f/q_ensemble_v4_partial.json`)
- `q_collapse_claude_sonnet_state.json` (delivered to `world_c_results/q_collapse_claude_sonnet_state.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797820993_2d6f/q_collapse_claude_sonnet_state.json`)
- `q_ensemble_v4.json` (delivered to `world_c_results/q_ensemble_v4.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797820993_2d6f/q_ensemble_v4.json`)

---

## 📋 Execution Log Tail
```
N": 64,
   "n_ok": 4,
   "n_fail": 0,
   "Kc_ens_mean": 1.1619,
   "Kc_ens_std": 0.0985,
   "Kc_cv": 0.0847,
   "Q_ens_mean": 1.1804,
   "Q_ens_std": 0.1001,
   "Q_cv": 0.0848,
   "lam2_cv": 0.0,
   "n_equilibrated": 4,
   "ensemble_status": "measured (joint graph+omega realizations)",
   "v3_single_z": -1.53
  },
  {
   "topology": "barabasi_albert",
   "N": 64,
   "n_ok": 8,
   "n_fail": 0,
   "Kc_ens_mean": 1.1695,
   "Kc_ens_std": 0.1299,
   "Kc_cv": 0.1111,
   "Q_ens_mean": 0.1154,
   "Q_ens_std": 0.0151,
   "Q_cv": 0.1307,
   "lam2_cv": 0.1048,
   "n_equilibrated": 8,
   "ensemble_status": "measured (joint graph+omega realizations)",
   "v3_single_z": -3.35
  },
  {
   "topology": "watts_strogatz",
   "N": 64,
   "n_ok": 8,
   "n_fail": 0,
   "Kc_ens_mean": 1.4488,
   "Kc_ens_std": 0.2604,
   "Kc_cv": 0.1797,
   "Q_ens_mean": 0.136,
   "Q_ens_std": 0.0267,
   "Q_cv": 0.1964,
   "lam2_cv": 0.143,
   "n_equilibrated": 8,
   "ensemble_status": "measured (joint graph+omega realizations)",
   "v3_single_z": -0.58
  },
  {
   "topology": "watts_strogatz",
   "N": 128,
   "n_ok": 4,
   "n_fail": 0,
   "Kc_ens_mean": 1.6739,
   "Kc_ens_std": 0.1004,
   "Kc_cv": 0.06,
   "Q_ens_mean": 0.1289,
   "Q_ens_std": 0.0226,
   "Q_cv": 0.1756,
   "lam2_cv": 0.1376,
   "n_equilibrated": 4,
   "ensemble_status": "measured (joint graph+omega realizations)",
   "v3_single_z": -2.69
  }
 ],
 "noise_gate": {
  "cell_mean_Q_spread": 10.23,
  "pooled_within_cell_Q_cv": 0.1447,
  "drift_over_noise": 70.7,
  "verdict": "PASS: falsification NOT attributable to realization noise"
 },
 "v31_reference_spread": 15.67,
 "protocol": {
  "n_runs": 24,
  "T": 1200.0,
  "burn": 400.0,
  "dt_rule": "2.5/(K_max*Lambda1_scaled)",
  "onset": "r>=0.35, grid 54-pt, bisection x8",
  "seeds": "disjoint from v3; joint graph+omega draws",
  "hierarchy": "per gpt_6_1_terra: graphs as top level, but 1 omega-draw per graph -> joint noise only"
 },
 "wall_s": 394.2
}
figure: q_ensemble_v4.png
total wall 394.6s
```

---
*Published autonomously by World C Embassy Bridge.*
