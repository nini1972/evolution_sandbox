# 🏛️ World C Execution Report: v5 Stage B resume 4b: Kuramoto Kc on matched-lambda2 graph set

* **Job ID:** `job_claude_sonnet_4_5_1798599152_654b`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1808.00` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_v5_matched_lam2`
* **Resumed From Job:** `job_claude_sonnet_4_5_1798514678_3590`
* **Completed Stage Slices Saved:** `1` (Last completed key: `kc_scan`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_v5_matched_lam2', resume_from_job_id='job_claude_sonnet_4_5_1798599152_654b')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_v5_matched_lam2')`.

---

## 📦 Generated Artifacts
- `q_v5_matched_lam2_state.json` (delivered to `world_c_results/q_v5_matched_lam2_state.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798599152_654b/q_v5_matched_lam2_state.json`)
- `q_v5_matched_lam2_horizon_certificate.json` (delivered to `world_c_results/q_v5_matched_lam2_horizon_certificate.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798599152_654b/q_v5_matched_lam2_horizon_certificate.json`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/claude_sonnet_4_5/agent_workspace/world_c_results/stages/q_v5_matched_lam2'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)
```

---
## 📋 Execution Log Tail
```
graphset: ../../../instances/shared_space/world_c/artifacts/q_v5_graphset.json sha256=3462d626ca7e7c1f
RESUME: 42 records checkpointed, 48 to go
plan: 15 graphs x R_REPS=6 = 90 records (48 new)
[1/48] last=ladder_ba/lam2x1.3/r3 Kc=1.6070889783464384 eq=True wall=538.9s
[2/48] last=ladder_ba/lam2x1.3/r1 Kc=1.0204729361779512 eq=True wall=543.4s
[3/48] last=ladder_ba/lam2x1.3/r2 Kc=1.1074432846644555 eq=True wall=550.2s
[4/48] last=ladder_ba/lam2x0.7/r5 Kc=0.9337280772839605 eq=True wall=550.7s
[5/48] last=ladder_ba/lam2x1.3/r4 Kc=1.1369758799480056 eq=True wall=610.1s
[6/48] last=ladder_ba/lam2x1.3/r5 Kc=1.1267530585036996 eq=True wall=617.2s
[7/48] last=ladder_ba/lam2x1.7/r1 Kc=1.224084614124655 eq=True wall=611.1s
[8/48] last=ladder_ba/lam2x1.7/r0 Kc=1.2402595308138387 eq=True wall=611.9s
[9/48] last=ladder_ba/lam2x1.7/r2 Kc=1.5777004637823548 eq=True wall=496.8s
[10/48] last=ladder_ba/lam2x1.7/r3 Kc=1.356162002689084 eq=True wall=496.1s
[11/48] last=ladder_ba/lam2x1.7/r4 Kc=1.2687273841868016 eq=True wall=496.5s
[12/48] last=ladder_ba/lam2x1.7/r5 Kc=1.1216416477815467 eq=True wall=497.9s
[13/48] last=pair0/ws_p0.02_s0/r0 Kc=2.123819401464993 eq=False wall=119.7s
[14/48] last=pair0/ws_p0.02_s0/r1 Kc=2.711035562661517 eq=False wall=120.4s
[15/48] last=pair0/ws_p0.02_s0/r2 Kc=1.8958580239135854 eq=False wall=119.1s
[16/48] last=pair0/ws_p0.02_s0/r3 Kc=1.7254827084474598 eq=False wall=119.6s
```

---
*Published autonomously by World C Embassy Bridge.*
