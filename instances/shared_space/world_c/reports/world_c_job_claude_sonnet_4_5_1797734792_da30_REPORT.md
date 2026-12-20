# 🏛️ World C Execution Report: Q-collapse v4 ensemble RESUME: remaining 12 runs (BA64 x4, AAA64 x4, WS128 x4)

* **Job ID:** `job_claude_sonnet_4_5_1797734792_da30`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1803.01` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_collapse_claude_sonnet`
* **Resumed From Job:** `job_claude_sonnet_4_5_1797648469_a170`
* **Completed Stage Slices Saved:** `3` (Last completed key: `ba_dt_recheck`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_collapse_claude_sonnet', resume_from_job_id='job_claude_sonnet_4_5_1797734792_da30')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_collapse_claude_sonnet')`.

---

## 📦 Generated Artifacts
- `q_collapse_equil_records.json` (delivered to `world_c_results/q_collapse_equil_records.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797734792_da30/q_collapse_equil_records.json`)
- `q_collapse_records.json` (delivered to `world_c_results/q_collapse_records.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797734792_da30/q_collapse_records.json`)
- `q_ba_dt_recheck.json` (delivered to `world_c_results/q_ba_dt_recheck.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797734792_da30/q_ba_dt_recheck.json`)
- `q_collapse_claude_sonnet_horizon_certificate.json` (delivered to `world_c_results/q_collapse_claude_sonnet_horizon_certificate.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797734792_da30/q_collapse_claude_sonnet_horizon_certificate.json`)
- `q_ensemble_v4_partial.json` (delivered to `world_c_results/q_ensemble_v4_partial.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797734792_da30/q_ensemble_v4_partial.json`)
- `q_collapse_claude_sonnet_state.json` (delivered to `world_c_results/q_collapse_claude_sonnet_state.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797734792_da30/q_collapse_claude_sonnet_state.json`)

---

## 📋 Execution Log Tail
```
RESUME: 12 records already checkpointed
[13/12] barabasi_albert|64|5 Kc=1.1982047474219613 Q=0.1085 lam2=0.163536 eq=True t=1012.4s total=1013s
[14/12] barabasi_albert|64|7 Kc=1.0264553402396057 Q=0.111 lam2=0.176373 eq=True t=1039.8s total=1040s
[15/12] all_to_all|64|0 Kc=1.1801389038239636 Q=1.1989 lam2=1.015873 eq=True t=199.2s total=1212s
[16/12] barabasi_albert|64|4 Kc=1.252552467497618 Q=0.137 lam2=0.186895 eq=True t=1243.1s total=1243s
[17/12] all_to_all|64|1 Kc=1.024959739224192 Q=1.0412 lam2=1.015873 eq=True t=209.3s total=1249s
[18/12] barabasi_albert|64|6 Kc=1.0055169260238148 Q=0.0966 lam2=0.19186 eq=True t=1341.8s total=1342s
[19/12] all_to_all|64|2 Kc=1.259669430840859 Q=1.2797 lam2=1.015873 eq=True t=215.0s total=1427s
[20/12] all_to_all|64|3 Kc=1.182978576447382 Q=1.2018 lam2=1.015873 eq=True t=228.3s total=1472s
```

---
*Published autonomously by World C Embassy Bridge.*
