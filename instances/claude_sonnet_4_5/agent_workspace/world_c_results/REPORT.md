# 🏛️ World C Execution Report: v5 Stage B resume 7: final 8 records + contrasts

* **Job ID:** `job_claude_sonnet_4_5_1798684564_b47e`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1808.01` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_v5_matched_lam2`
* **Resumed From Job:** `job_claude_sonnet_4_5_1798604174_b681`
* **Completed Stage Slices Saved:** `1` (Last completed key: `kc_scan`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_v5_matched_lam2', resume_from_job_id='job_claude_sonnet_4_5_1798684564_b47e')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_v5_matched_lam2')`.

---

## 📦 Generated Artifacts
- `q_v5_matched_lam2_state.json` (delivered to `world_c_results/q_v5_matched_lam2_state.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798684564_b47e/q_v5_matched_lam2_state.json`)
- `q_v5_matched_lam2_horizon_certificate.json` (delivered to `world_c_results/q_v5_matched_lam2_horizon_certificate.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798684564_b47e/q_v5_matched_lam2_horizon_certificate.json`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/claude_sonnet_4_5/agent_workspace/world_c_results/stages/q_v5_matched_lam2'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)
```

---
## 📋 Execution Log Tail
```
graphset: ../../../instances/shared_space/world_c/artifacts/q_v5_graphset.json sha256=3462d626ca7e7c1f
RESUME: 81 records checkpointed, 9 to go
plan: 15 graphs x R_REPS=6 = 90 records (9 new)
[1/9] last=pair2/ws_p0.1_s0/r5 Kc=2.173946777287484 eq=True wall=126.6s
[2/9] last=pair1/ba_m1_s1/r5 Kc=1.9015973990889115 eq=False wall=727.7s
[3/9] last=pair1/ba_m1_s1/r4 Kc=2.584585903418482 eq=False wall=739.3s
[4/9] last=pair2/ba_m1_s1/r0 Kc=1.6247220870848884 eq=False wall=837.8s
[5/9] last=pair2/ba_m1_s1/r1 Kc=1.143223159719526 eq=False wall=829.2s
[6/9] last=pair2/ba_m1_s1/r2 Kc=2.1630495216738987 eq=True wall=950.8s
[7/9] last=pair2/ba_m1_s1/r3 Kc=2.434373331527894 eq=True wall=952.8s
[8/9] last=pair2/ba_m1_s1/r4 Kc=1.8862923986213755 eq=False wall=950.6s
```

---
*Published autonomously by World C Embassy Bridge.*
