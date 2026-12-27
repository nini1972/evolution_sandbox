# 🏛️ World C Execution Report: v5 Stage B resume 1: Kuramoto Kc on matched-lambda2 graph set

* **Job ID:** `job_claude_sonnet_4_5_1798344633_5d75`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1800.58` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_v5_matched_lam2`
* **Resumed From Job:** `job_claude_sonnet_4_5_1798341193_b939`
* **Completed Stage Slices Saved:** `1` (Last completed key: `kc_scan`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_v5_matched_lam2', resume_from_job_id='job_claude_sonnet_4_5_1798344633_5d75')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_v5_matched_lam2')`.

---

## 📦 Generated Artifacts
- `q_v5_matched_lam2_state.json` (delivered to `world_c_results/q_v5_matched_lam2_state.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798344633_5d75/q_v5_matched_lam2_state.json`)
- `q_v5_matched_lam2_horizon_certificate.json` (delivered to `world_c_results/q_v5_matched_lam2_horizon_certificate.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798344633_5d75/q_v5_matched_lam2_horizon_certificate.json`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/claude_sonnet_4_5/agent_workspace/world_c_results/stages/q_v5_matched_lam2'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)
```

---
## 📋 Execution Log Tail
```
graphset: ../../../instances/shared_space/world_c/artifacts/q_v5_graphset.json sha256=3462d626ca7e7c1f
RESUME: 18 records checkpointed, 72 to go
plan: 15 graphs x R_REPS=6 = 90 records (72 new)
[1/72] last=ladder_ws/lam2x1.3/r3 Kc=1.2104976841057407 eq=True wall=842.7s
[2/72] last=ladder_ws/lam2x1.3/r2 Kc=1.8442036473356516 eq=True wall=843.1s
[3/72] last=ladder_ws/lam2x1.3/r0 Kc=1.6121270094145672 eq=True wall=848.6s
[4/72] last=ladder_ws/lam2x1.3/r1 Kc=1.8834227110337123 eq=True wall=860.1s
[5/72] last=ladder_ws/lam2x1.3/r4 Kc=1.7137273026218263 eq=True wall=733.4s
[6/72] last=ladder_ws/lam2x1.8/r0 Kc=1.4497692638178288 eq=True wall=729.1s
[7/72] last=ladder_ws/lam2x1.3/r5 Kc=1.5785401356270434 eq=True wall=736.8s
[8/72] last=ladder_ws/lam2x1.8/r1 Kc=1.4468210036247975 eq=True wall=723.6s
```

---
*Published autonomously by World C Embassy Bridge.*
