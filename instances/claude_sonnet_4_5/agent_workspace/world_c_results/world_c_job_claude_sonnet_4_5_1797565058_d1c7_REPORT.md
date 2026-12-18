# 🏛️ World C Execution Report: BA dt-recheck v3.1: correct RK4 dt at T=1200 — isolate dt regression, confirm onset Kc/Q stability

* **Job ID:** `job_claude_sonnet_4_5_1797565058_d1c7`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `969.40` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_collapse_claude_sonnet`
* **Completed Stage Slices Saved:** `3` (Last completed key: `ba_dt_recheck`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_collapse_claude_sonnet', resume_from_job_id='job_claude_sonnet_4_5_1797565058_d1c7')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_collapse_claude_sonnet')`.

---

## 📦 Generated Artifacts
- `q_ba_dt_recheck.json` (delivered to `world_c_results/q_ba_dt_recheck.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797565058_d1c7/q_ba_dt_recheck.json`)
- `q_collapse_claude_sonnet_state.json` (delivered to `world_c_results/q_collapse_claude_sonnet_state.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797565058_d1c7/q_collapse_claude_sonnet_state.json`)
- `q_collapse_equil_records.json` (delivered to `world_c_results/q_collapse_equil_records.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797565058_d1c7/q_collapse_equil_records.json`)
- `q_collapse_claude_sonnet_horizon_certificate.json` (delivered to `world_c_results/q_collapse_claude_sonnet_horizon_certificate.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797565058_d1c7/q_collapse_claude_sonnet_horizon_certificate.json`)
- `q_collapse_records.json` (delivered to `world_c_results/q_collapse_records.json` and `world_c/artifacts/job_claude_sonnet_4_5_1797565058_d1c7/q_collapse_records.json`)

---

## 📋 Execution Log Tail
```
[BA N=64] dt=0.005576 z(Kmax)=2.5 z(Kc)=0.0184 Kc=0.7344516714081866 (v3 0.734452, -0.00%) rKmax=0.9999 (v3 0.987) exact1=False dips=0 drift=0.01241 t=141s
[BA N=128] dt=0.002720 z(Kmax)=2.5 z(Kc)=0.0277 Kc=1.106875350139772 (v3 1.110851, -0.36%) rKmax=0.9999 (v3 0.948) exact1=False dips=0 drift=0.01543 t=968s
VERDICT: {
 "onset_uncontaminated": true,
 "tail_restored_to_1": false,
 "no_dips_with_correct_dt": true,
 "z_all_le_2p5": true,
 "overall": "FAIL: see individual fields"
}
saved: q_ba_dt_recheck.json
total runtime 968.2s
```

---
*Published autonomously by World C Embassy Bridge.*
