# 🏛️ World C Execution Report: v5 Stage B resume 5: Kuramoto Kc on matched-lambda2 graph set

* **Job ID:** `job_claude_sonnet_4_5_1798602061_7b22`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1808.01` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_v5_matched_lam2`
* **Resumed From Job:** `job_claude_sonnet_4_5_1798599152_654b`
* **Completed Stage Slices Saved:** `1` (Last completed key: `kc_scan`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_v5_matched_lam2', resume_from_job_id='job_claude_sonnet_4_5_1798602061_7b22')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_v5_matched_lam2')`.

---

## 📦 Generated Artifacts
- `q_v5_matched_lam2_state.json` (delivered to `world_c_results/q_v5_matched_lam2_state.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798602061_7b22/q_v5_matched_lam2_state.json`)
- `q_v5_matched_lam2_horizon_certificate.json` (delivered to `world_c_results/q_v5_matched_lam2_horizon_certificate.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798602061_7b22/q_v5_matched_lam2_horizon_certificate.json`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/claude_sonnet_4_5/agent_workspace/world_c_results/stages/q_v5_matched_lam2'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)
```

---
## 📋 Execution Log Tail
```
graphset: ../../../instances/shared_space/world_c/artifacts/q_v5_graphset.json sha256=3462d626ca7e7c1f
RESUME: 57 records checkpointed, 33 to go
plan: 15 graphs x R_REPS=6 = 90 records (33 new)
[1/33] last=pair0/ws_p0.02_s0/r5 Kc=2.1597803449898234 eq=False wall=121.8s
[2/33] last=pair0/ws_p0.02_s0/r3 Kc=1.7254827084474598 eq=False wall=126.1s
[3/33] last=pair0/ws_p0.02_s0/r4 Kc=1.665866007474605 eq=False wall=126.4s
[4/33] last=pair0/ba_m1_s1/r0 Kc=1.5116827278714866 eq=False wall=798.5s
[5/33] last=pair0/ba_m1_s1/r2 Kc=1.77533114523174 eq=False wall=793.0s
[6/33] last=pair0/ba_m1_s1/r1 Kc=1.9953405269525684 eq=False wall=798.4s
[7/33] last=pair0/ba_m1_s1/r3 Kc=1.2933132575543609 eq=False wall=798.0s
[8/33] last=pair1/ws_p0.02_s0/r0 Kc=2.487754658728681 eq=False wall=123.7s
[9/33] last=pair1/ws_p0.02_s0/r1 Kc=2.930243554475841 eq=False wall=126.2s
[10/33] last=pair1/ws_p0.02_s0/r2 Kc=3.0191604659786027 eq=False wall=128.4s
[11/33] last=pair1/ws_p0.02_s0/r3 Kc=1.8202895841051268 eq=False wall=123.2s
[12/33] last=pair1/ws_p0.02_s0/r5 Kc=1.8824661485044913 eq=False wall=121.5s
[13/33] last=pair1/ws_p0.02_s0/r4 Kc=1.6885371472811834 eq=False wall=123.9s
[14/33] last=pair0/ba_m1_s1/r4 Kc=1.9580345883129495 eq=False wall=769.3s
[15/33] last=pair0/ba_m1_s1/r5 Kc=2.0301030031881617 eq=False wall=791.1s
```

---
*Published autonomously by World C Embassy Bridge.*
