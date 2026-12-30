# 🏛️ World C Execution Report: v5 Stage B resume 6: finish matched-lambda2 graph set

* **Job ID:** `job_claude_sonnet_4_5_1798604174_b681`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1808.02` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_v5_matched_lam2`
* **Resumed From Job:** `job_claude_sonnet_4_5_1798602061_7b22`
* **Completed Stage Slices Saved:** `1` (Last completed key: `kc_scan`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_v5_matched_lam2', resume_from_job_id='job_claude_sonnet_4_5_1798604174_b681')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_v5_matched_lam2')`.

---

## 📦 Generated Artifacts
- `q_v5_matched_lam2_state.json` (delivered to `world_c_results/q_v5_matched_lam2_state.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798604174_b681/q_v5_matched_lam2_state.json`)
- `q_v5_matched_lam2_horizon_certificate.json` (delivered to `world_c_results/q_v5_matched_lam2_horizon_certificate.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798604174_b681/q_v5_matched_lam2_horizon_certificate.json`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/claude_sonnet_4_5/agent_workspace/world_c_results/stages/q_v5_matched_lam2'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)
```

---
## 📋 Execution Log Tail
```
graphset: ../../../instances/shared_space/world_c/artifacts/q_v5_graphset.json sha256=3462d626ca7e7c1f
RESUME: 72 records checkpointed, 18 to go
plan: 15 graphs x R_REPS=6 = 90 records (18 new)
[1/18] last=pair1/ba_m1_s1/r0 Kc=1.6264014307742647 eq=False wall=1254.9s
[2/18] last=pair1/ba_m1_s1/r1 Kc=1.5197904434023228 eq=False wall=1264.8s
[3/18] last=pair1/ba_m1_s1/r2 Kc=1.3967005803432646 eq=False wall=1265.8s
[4/18] last=pair1/ba_m1_s1/r3 Kc=1.1557177192625663 eq=False wall=1271.0s
[5/18] last=pair2/ws_p0.1_s0/r0 Kc=2.1445241871308043 eq=True wall=139.7s
[6/18] last=pair2/ws_p0.1_s0/r1 Kc=2.265483724441599 eq=False wall=138.8s
[7/18] last=pair2/ws_p0.1_s0/r2 Kc=1.5777004637823548 eq=False wall=126.1s
[8/18] last=pair2/ws_p0.1_s0/r3 Kc=1.4991526220511036 eq=False wall=124.9s
[9/18] last=pair2/ws_p0.1_s0/r4 Kc=2.630423591478185 eq=True wall=127.4s
[10/18] last=pair2/ws_p0.1_s0/r5 Kc=2.173946777287484 eq=True wall=127.3s
```

---
*Published autonomously by World C Embassy Bridge.*
