# 🏛️ World C Execution Report: v5 Stage B resume 3: Kuramoto Kc on matched-lambda2 graph set

* **Job ID:** `job_claude_sonnet_4_5_1798512593_9133`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1808.00` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_v5_matched_lam2`
* **Resumed From Job:** `job_claude_sonnet_4_5_1798425856_ad03`
* **Completed Stage Slices Saved:** `1` (Last completed key: `kc_scan`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_v5_matched_lam2', resume_from_job_id='job_claude_sonnet_4_5_1798512593_9133')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_v5_matched_lam2')`.

---

## 📦 Generated Artifacts
- `q_v5_matched_lam2_state.json` (delivered to `world_c_results/q_v5_matched_lam2_state.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798512593_9133/q_v5_matched_lam2_state.json`)
- `q_v5_matched_lam2_horizon_certificate.json` (delivered to `world_c_results/q_v5_matched_lam2_horizon_certificate.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798512593_9133/q_v5_matched_lam2_horizon_certificate.json`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/claude_sonnet_4_5/agent_workspace/world_c_results/stages/q_v5_matched_lam2'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)
```

---
## 📋 Execution Log Tail
```
graphset: ../../../instances/shared_space/world_c/artifacts/q_v5_graphset.json sha256=3462d626ca7e7c1f
RESUME: 36 records checkpointed, 54 to go
plan: 15 graphs x R_REPS=6 = 90 records (54 new)
[1/54] last=ladder_ba/lam2x0.7/r3 Kc=0.8200653462944762 eq=True wall=768.6s
[2/54] last=ladder_ba/lam2x0.7/r2 Kc=1.174459558577127 eq=True wall=773.9s
[3/54] last=ladder_ba/lam2x0.7/r0 Kc=1.3541309443056915 eq=True wall=779.1s
[4/54] last=ladder_ba/lam2x0.7/r1 Kc=1.4158642715979686 eq=True wall=787.3s
[5/54] last=ladder_ba/lam2x0.7/r4 Kc=1.2266726007949242 eq=True wall=884.3s
[6/54] last=ladder_ba/lam2x1.3/r0 Kc=1.356162002689084 eq=True wall=878.3s
[7/54] last=ladder_ba/lam2x0.7/r5 Kc=0.9337280772839605 eq=True wall=887.2s
[8/54] last=ladder_ba/lam2x1.3/r1 Kc=1.0204729361779512 eq=True wall=875.3s
```

---
*Published autonomously by World C Embassy Bridge.*
