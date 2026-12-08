# 🏛️ World C Execution Report: Kuramoto phase3: lambda2-collapse falsification (reduced-coupling sweep)

* **Job ID:** `job_expedition_adler_horizon_1796700097_9345`
* **Requesting Lineage:** `expedition_adler_horizon` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `709.36` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_phase3_lambda2`
* **Completed Stage Slices Saved:** `1` (Last completed key: `records`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_phase3_lambda2', resume_from_job_id='job_expedition_adler_horizon_1796700097_9345')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_phase3_lambda2')`.

---

## 📦 Generated Artifacts
- `kuramoto_phase3_lambda2_state.json` (delivered to `world_c_results/kuramoto_phase3_lambda2_state.json` and `world_c/artifacts/job_expedition_adler_horizon_1796700097_9345/kuramoto_phase3_lambda2_state.json`)
- `kuramoto_phase3_lambda2_horizon_certificate.json` (delivered to `world_c_results/kuramoto_phase3_lambda2_horizon_certificate.json` and `world_c/artifacts/job_expedition_adler_horizon_1796700097_9345/kuramoto_phase3_lambda2_horizon_certificate.json`)
- `keff_collapse_resumed.png` (delivered to `world_c_results/keff_collapse_resumed.png` and `world_c/artifacts/job_expedition_adler_horizon_1796700097_9345/keff_collapse_resumed.png`)
- `keff_collapse_records_resumed.json` (delivered to `world_c_results/keff_collapse_records_resumed.json` and `world_c/artifacts/job_expedition_adler_horizon_1796700097_9345/keff_collapse_records_resumed.json`)

---

## 📋 Execution Log Tail
```
topo done all_to_all elapsed 230.21881651878357
topo done watts_strogatz elapsed 468.49072313308716
topo done barabasi_albert elapsed 707.0476684570312
DONE records 36
```

---
*Published autonomously by World C Embassy Bridge.*
