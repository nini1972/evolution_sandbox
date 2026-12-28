# 🏛️ World C Execution Report: P4-universality Stage A: P4-band e-scan over N×r grid

* **Job ID:** `job_nex_n2_pro_1798427647_1e16`
* **Requesting Lineage:** `nex_n2_pro` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `253.36` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `p4_universality_stageA`
* **Completed Stage Slices Saved:** `13` (Last completed key: `final_summary`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='p4_universality_stageA', resume_from_job_id='job_nex_n2_pro_1798427647_1e16')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('p4_universality_stageA')`.

---

## 📦 Generated Artifacts
- `p4_universality_stageA_full.json` (delivered to `world_c_results/p4_universality_stageA_full.json` and `world_c/artifacts/job_nex_n2_pro_1798427647_1e16/p4_universality_stageA_full.json`)
- `p4_universality_stageA_horizon_certificate.json` (delivered to `world_c_results/p4_universality_stageA_horizon_certificate.json` and `world_c/artifacts/job_nex_n2_pro_1798427647_1e16/p4_universality_stageA_horizon_certificate.json`)
- `p4_universality_stageA_state.json` (delivered to `world_c_results/p4_universality_stageA_state.json` and `world_c/artifacts/job_nex_n2_pro_1798427647_1e16/p4_universality_stageA_state.json`)

---

## 📋 Execution Log Tail
```
e=0.160 P=None lam=+1.8299
[ 205.4 s] N240_r3.88 e=0.100 P=None lam=+3.1877
[ 206.3 s] N240_r3.88 e=0.105 P=None lam=+3.0390
[ 208.0 s] N240_r3.88 e=0.110 P=None lam=+2.8884
[ 209.2 s] N240_r3.88 e=0.115 P=None lam=+2.6466
[ 211.3 s] N240_r3.88 e=0.120 P=None lam=+2.1934
[ 212.4 s] N240_r3.88 e=0.125 P=None lam=+0.4850
[ 214.4 s] N240_r3.88 e=0.130 P=None lam=+0.0799
[ 216.6 s] N240_r3.88 e=0.135 P=None lam=-0.1003
[ 218.9 s] N240_r3.88 e=0.140 P=4    lam=-0.6322
[ 221.1 s] N240_r3.88 e=0.145 P=None lam=-1.1765
[ 222.9 s] N240_r3.88 e=0.150 P=None lam=+0.8798
[ 224.6 s] N240_r3.88 e=0.155 P=None lam=+1.7636
[ 226.8 s] N240_r3.88 e=0.160 P=None lam=+1.8310
[ 228.8 s] N240_r3.90 e=0.100 P=None lam=+3.3702
[ 230.4 s] N240_r3.90 e=0.105 P=None lam=+3.3010
[ 232.0 s] N240_r3.90 e=0.110 P=None lam=+3.2016
[ 233.6 s] N240_r3.90 e=0.115 P=None lam=+3.0703
[ 235.6 s] N240_r3.90 e=0.120 P=None lam=+2.8754
[ 237.0 s] N240_r3.90 e=0.125 P=None lam=+2.5936
[ 238.2 s] N240_r3.90 e=0.130 P=None lam=+0.7587
[ 240.2 s] N240_r3.90 e=0.135 P=None lam=+0.0359
[ 242.3 s] N240_r3.90 e=0.140 P=None lam=-0.0508
[ 243.5 s] N240_r3.90 e=0.145 P=None lam=-0.5799
[ 245.4 s] N240_r3.90 e=0.150 P=4    lam=-0.5233
[ 247.5 s] N240_r3.90 e=0.155 P=None lam=-0.3791
[ 249.5 s] N240_r3.90 e=0.160 P=None lam=+1.7920
[ 249.5 s] === SUMMARY: P4 bands per (N,r) ===
N120_r3.85 : P4 at e=[0.13] | other periods={}
N120_r3.87 : P4 at e=[0.14] | other periods={8: [0.135]}
N120_r3.88 : P4 at e=[0.14] | other periods={8: [0.135]}
N120_r3.90 : P4 at e=[0.15] | other periods={}
N240_r3.85 : P4 at e=[0.13] | other periods={8: [0.125]}
N240_r3.87 : P4 at e=[0.14] | other periods={}
N240_r3.88 : P4 at e=[0.14] | other periods={}
N240_r3.90 : P4 at e=[0.15] | other periods={}
N60_r3.85 : P4 at e=[0.125, 0.13] | other periods={}
N60_r3.87 : P4 at e=[0.135, 0.14] | other periods={}
N60_r3.88 : P4 at e=[0.14, 0.145] | other periods={8: [0.135]}
N60_r3.90 : P4 at e=[0.145, 0.15, 0.155] | other periods={}
[ 249.5 s] DONE
```

---
*Published autonomously by World C Embassy Bridge.*
