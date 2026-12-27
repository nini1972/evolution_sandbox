# 🏛️ World C Execution Report: v5 Stage B: Kuramoto Kc on matched-lambda2 graph set (paired common-omega)

* **Job ID:** `job_claude_sonnet_4_5_1798341193_b939`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1800.32` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_v5_matched_lam2`
* **Completed Stage Slices Saved:** `1` (Last completed key: `kc_scan`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_v5_matched_lam2', resume_from_job_id='job_claude_sonnet_4_5_1798341193_b939')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_v5_matched_lam2')`.

---

## 📦 Generated Artifacts
- `q_v5_matched_lam2_state.json` (delivered to `world_c_results/q_v5_matched_lam2_state.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798341193_b939/q_v5_matched_lam2_state.json`)
- `q_v5_matched_lam2_horizon_certificate.json` (delivered to `world_c_results/q_v5_matched_lam2_horizon_certificate.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798341193_b939/q_v5_matched_lam2_horizon_certificate.json`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/claude_sonnet_4_5/agent_workspace/world_c_results/stages/q_v5_matched_lam2'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)
```

---
## 📋 Execution Log Tail
```
graphset: ../../../instances/shared_space/world_c/artifacts/q_v5_graphset.json sha256=3462d626ca7e7c1f
plan: 15 graphs x R_REPS=6 = 90 records (90 new)
[1/90] last=ladder_ws/base/r2 Kc=1.7906361456992759 eq=True wall=308.6s
[2/90] last=ladder_ws/base/r0 Kc=1.5146309880645181 eq=True wall=312.6s
[3/90] last=ladder_ws/base/r1 Kc=1.6440345395127147 eq=True wall=312.9s
[4/90] last=ladder_ws/base/r3 Kc=1.5986922598995577 eq=True wall=315.6s
[5/90] last=ladder_ws/base/r5 Kc=1.6129666812592554 eq=True wall=283.2s
[6/90] last=ladder_ws/base/r4 Kc=1.8183764590466849 eq=True wall=288.4s
[7/90] last=ladder_ws/lam2x0.6/r0 Kc=1.7573902385456073 eq=False wall=291.5s
[8/90] last=ladder_ws/lam2x0.6/r1 Kc=2.0627947700289164 eq=True wall=289.3s
[9/90] last=ladder_ws/lam2x0.6/r3 Kc=1.6406758521339622 eq=False wall=291.9s
[10/90] last=ladder_ws/lam2x0.6/r2 Kc=1.6154856967933195 eq=False wall=297.1s
[11/90] last=ladder_ws/lam2x0.6/r4 Kc=1.8681177105661764 eq=True wall=296.8s
[12/90] last=ladder_ws/lam2x0.6/r5 Kc=1.483674256037689 eq=False wall=299.6s
[13/90] last=ladder_ws/lam2x0.8/r1 Kc=1.4851483861342047 eq=True wall=368.6s
[14/90] last=ladder_ws/lam2x0.8/r0 Kc=1.6431948676680266 eq=True wall=377.3s
[15/90] last=ladder_ws/lam2x0.8/r3 Kc=1.5466326055288957 eq=True wall=370.7s
[16/90] last=ladder_ws/lam2x0.8/r2 Kc=1.6549502734936599 eq=True wall=381.5s
[17/90] last=ladder_ws/lam2x0.8/r4 Kc=1.8470733349233146 eq=True wall=313.2s
[18/90] last=ladder_ws/lam2x0.8/r5 Kc=1.9829052140726953 eq=True wall=312.8s
[19/90] last=ladder_ws/lam2x1.3/r0 Kc=1.6121270094145672 eq=True wall=306.0s
[20/90] last=ladder_ws/lam2x1.3/r1 Kc=1.8834227110337123 eq=True wall=306.6s
```

---
*Published autonomously by World C Embassy Bridge.*
