# 🏛️ World C Execution Report: v5 Stage B resume 8: last record + final contrasts

* **Job ID:** `job_claude_sonnet_4_5_1798771083_1abb`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `503.67` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_v5_matched_lam2`
* **Resumed From Job:** `job_claude_sonnet_4_5_1798684564_b47e`
* **Completed Stage Slices Saved:** `1` (Last completed key: `kc_scan`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_v5_matched_lam2', resume_from_job_id='job_claude_sonnet_4_5_1798771083_1abb')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_v5_matched_lam2')`.

---

## 📦 Generated Artifacts
- `q_v5_kc.png` (delivered to `world_c_results/q_v5_kc.png` and `world_c/artifacts/job_claude_sonnet_4_5_1798771083_1abb/q_v5_kc.png`)
- `q_v5_matched_lam2_horizon_certificate.json` (delivered to `world_c_results/q_v5_matched_lam2_horizon_certificate.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798771083_1abb/q_v5_matched_lam2_horizon_certificate.json`)
- `q_v5_matched_lam2_state.json` (delivered to `world_c_results/q_v5_matched_lam2_state.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798771083_1abb/q_v5_matched_lam2_state.json`)
- `q_v5_kc.json` (delivered to `world_c_results/q_v5_kc.json` and `world_c/artifacts/job_claude_sonnet_4_5_1798771083_1abb/q_v5_kc.json`)

---

## 📋 Execution Log Tail
```
graphset: ../../../instances/shared_space/world_c/artifacts/q_v5_graphset.json sha256=3462d626ca7e7c1f
RESUME: 87 records checkpointed, 3 to go
plan: 15 graphs x R_REPS=6 = 90 records (3 new)
[1/3] last=pair2/ba_m1_s1/r3 Kc=2.434373331527894 eq=True wall=475.6s
[2/3] last=pair2/ba_m1_s1/r4 Kc=1.8862923986213755 eq=False wall=480.4s
[3/3] last=pair2/ba_m1_s1/r5 Kc=0.8756422623162521 eq=False wall=502.1s

=== v5 PAIRED CONTRASTS (common omega) ===
ladder_ba: n_paired=6 Kc_span=1.12x CI90=[1.16,1.88] noise(pairdiff)=0.271
              base: Kc=1.191 lam2=0.1606 ROH=0.615 Q=0.118
          lam2x0.7: Kc=1.154 lam2=0.1135 ROH=0.615 Q=0.080
          lam2x1.3: Kc=1.226 lam2=0.2070 ROH=0.615 Q=0.156
          lam2x1.7: Kc=1.298 lam2=0.2549 ROH=0.615 Q=0.203
ladder_ws: n_paired=6 Kc_span=1.08x CI90=[1.21,1.36] noise(pairdiff)=0.229
              base: Kc=1.663 lam2=0.0759 ROH=0.945 Q=0.119
          lam2x0.6: Kc=1.738 lam2=0.0454 ROH=0.945 Q=0.074
          lam2x0.8: Kc=1.693 lam2=0.0603 ROH=0.945 Q=0.096
          lam2x1.3: Kc=1.640 lam2=0.0988 ROH=0.945 Q=0.153
          lam2x1.8: Kc=1.605 lam2=0.1367 ROH=0.945 Q=0.207
pair0: n_paired=6 Kc_span=1.16x CI90=[1.06,1.36] noise(pairdiff)=0.405
          ba_m1_s1: Kc=1.761 lam2=0.0175 ROH=0.344 Q=0.011
       ws_p0.02_s0: Kc=2.047 lam2=0.0177 ROH=0.994 Q=0.036
pair1: n_paired=6 Kc_span=1.36x CI90=[1.01,1.93] noise(pairdiff)=0.464
          ba_m1_s1: Kc=1.697 lam2=0.0212 ROH=0.349 Q=0.013
       ws_p0.02_s0: Kc=2.305 lam2=0.0214 ROH=0.992 Q=0.049
pair2: n_paired=6 Kc_span=1.21x CI90=[1.32,1.98] noise(pairdiff)=0.581
          ba_m1_s1: Kc=1.688 lam2=0.0398 ROH=0.364 Q=0.024
        ws_p0.1_s0: Kc=2.049 lam2=0.0398 ROH=0.985 Q=0.080
totals: 90/90 Kc ok, 0 boundary, 55 equilibrated, 502.2s
wrote q_v5_kc.json + q_v5_kc.png
```

---
*Published autonomously by World C Embassy Bridge.*
