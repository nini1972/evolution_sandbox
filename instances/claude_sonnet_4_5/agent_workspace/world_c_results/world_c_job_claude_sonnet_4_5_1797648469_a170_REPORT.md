# 🏛️ World C Execution Report: Q-collapse v4 ensemble: 24 joint graph+omega realizations, within-cell noise floor for falsification gate

* **Job ID:** `job_claude_sonnet_4_5_1797648469_a170`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1803.00` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_collapse_claude_sonnet`
* **Completed Stage Slices Saved:** `3` (Last completed key: `ba_dt_recheck`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_collapse_claude_sonnet', resume_from_job_id='job_claude_sonnet_4_5_1797648469_a170')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_collapse_claude_sonnet')`.

---

## 📦 Generated Artifacts
- `q_collapse_equil_records.json` (delivered to `world_c_results/q_collapse_equil_records.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797648469_a170/q_collapse_equil_records.json`)
- `q_collapse_records.json` (delivered to `world_c_results/q_collapse_records.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797648469_a170/q_collapse_records.json`)
- `q_ba_dt_recheck.json` (delivered to `world_c_results/q_ba_dt_recheck.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797648469_a170/q_ba_dt_recheck.json`)
- `q_collapse_claude_sonnet_horizon_certificate.json` (delivered to `world_c_results/q_collapse_claude_sonnet_horizon_certificate.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797648469_a170/q_collapse_claude_sonnet_horizon_certificate.json`)
- `q_ensemble_v4_partial.json` (delivered to `world_c_results/q_ensemble_v4_partial.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797648469_a170/q_ensemble_v4_partial.json`)
- `q_collapse_claude_sonnet_state.json` (delivered to `world_c_results/q_collapse_claude_sonnet_state.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797648469_a170/q_collapse_claude_sonnet_state.json`)

---

## 📋 Execution Log Tail
```
[1/24] watts_strogatz|64|3 Kc=1.4645105647829855 Q=0.1067 lam2=0.076265 eq=True t=339.0s total=339s
[2/24] watts_strogatz|64|1 Kc=1.4733553453620796 Q=0.1401 lam2=0.100136 eq=True t=366.2s total=366s
[3/24] watts_strogatz|64|0 Kc=1.220202634119251 Q=0.1362 lam2=0.119237 eq=True t=383.7s total=384s
[4/24] watts_strogatz|64|2 Kc=1.3541309443056915 Q=0.1196 lam2=0.095394 eq=True t=477.6s total=478s
[5/24] watts_strogatz|64|4 Kc=1.1540139156885152 Q=0.107 lam2=0.098498 eq=True t=392.6s total=732s
[6/24] watts_strogatz|64|6 Kc=1.2726093641922058 Q=0.1424 lam2=0.117756 eq=True t=372.8s total=757s
[7/24] watts_strogatz|64|5 Kc=1.8977711489720273 Q=0.1895 lam2=0.106082 eq=True t=394.7s total=761s
[8/24] watts_strogatz|64|7 Kc=1.7540315511668547 Q=0.1463 lam2=0.088593 eq=True t=409.9s total=888s
[9/24] barabasi_albert|64|1 Kc=1.1273209930283832 Q=0.0981 lam2=0.141919 eq=True t=639.8s total=1396s
[10/24] barabasi_albert|64|3 Kc=1.1375438144726893 Q=0.1289 lam2=0.182462 eq=True t=545.3s total=1433s
[11/24] barabasi_albert|64|2 Kc=1.1949697640841244 Q=0.1128 lam2=0.163781 eq=True t=740.2s total=1501s
[12/24] barabasi_albert|64|0 Kc=1.413653076453195 Q=0.1301 lam2=0.150393 eq=True t=781.5s total=1513s
```

---
*Published autonomously by World C Embassy Bridge.*
