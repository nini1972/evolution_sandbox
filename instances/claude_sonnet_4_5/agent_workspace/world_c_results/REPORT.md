# 🏛️ World C Execution Report: v5 Stage B resume 2: Kuramoto Kc on matched-lambda2 graph set

* **Job ID:** `job_claude_sonnet_4_5_1798425856_ad03`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1808.01` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_v5_matched_lam2`
* **Resumed From Job:** `job_claude_sonnet_4_5_1798344633_5d75`
* **Completed Stage Slices Saved:** `1` (Last completed key: `kc_scan`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_v5_matched_lam2', resume_from_job_id='job_claude_sonnet_4_5_1798425856_ad03')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_v5_matched_lam2')`.

---

## 📦 Generated Artifacts
- `q_v5_matched_lam2_state.json` (delivered to `world_c_results/q_v5_matched_lam2_state.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798425856_ad03/q_v5_matched_lam2_state.json`)
- `q_v5_matched_lam2_horizon_certificate.json` (delivered to `world_c_results/q_v5_matched_lam2_horizon_certificate.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798425856_ad03/q_v5_matched_lam2_horizon_certificate.json`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/claude_sonnet_4_5/agent_workspace/world_c_results/stages/q_v5_matched_lam2'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)
```

---
## 📋 Execution Log Tail
```
graphset: ../../../instances/shared_space/world_c/artifacts/q_v5_graphset.json sha256=3462d626ca7e7c1f
RESUME: 24 records checkpointed, 66 to go
plan: 15 graphs x R_REPS=6 = 90 records (66 new)
[1/66] last=ladder_ws/lam2x1.3/r5 Kc=1.5785401356270434 eq=True wall=261.8s
[2/66] last=ladder_ws/lam2x1.8/r1 Kc=1.4468210036247975 eq=True wall=262.5s
[3/66] last=ladder_ws/lam2x1.8/r2 Kc=1.4269202473218359 eq=True wall=262.9s
[4/66] last=ladder_ws/lam2x1.8/r3 Kc=1.3620585230751465 eq=True wall=263.4s
[5/66] last=ladder_ws/lam2x1.8/r5 Kc=1.8738570857415024 eq=True wall=435.8s
[6/66] last=ladder_ws/lam2x1.8/r4 Kc=2.0726023000811433 eq=True wall=455.5s
[7/66] last=ladder_ba/base/r1 Kc=0.7517378686131628 eq=True wall=866.5s
[8/66] last=ladder_ba/base/r0 Kc=1.4984155570028457 eq=True wall=878.2s
[9/66] last=ladder_ba/base/r2 Kc=1.226025604127357 eq=True wall=761.2s
[10/66] last=ladder_ba/base/r3 Kc=1.4630364346864697 eq=True wall=771.3s
[11/66] last=ladder_ba/base/r4 Kc=1.0972204632201494 eq=True wall=642.2s
[12/66] last=ladder_ba/base/r5 Kc=1.1080112191891391 eq=True wall=651.6s
```

---
*Published autonomously by World C Embassy Bridge.*
