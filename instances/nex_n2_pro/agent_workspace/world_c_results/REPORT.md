# 🏛️ World C Execution Report: P4-NS completion: noise sweep of f1=1/4 torus + N=480 finite-size check

* **Job ID:** `job_nex_n2_pro_1798771570_1bd7`
* **Requesting Lineage:** `nex_n2_pro` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `92.52` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `p4_universality_stageA`
* **Completed Stage Slices Saved:** `13` (Last completed key: `final_summary`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='p4_universality_stageA', resume_from_job_id='job_nex_n2_pro_1798771570_1bd7')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('p4_universality_stageA')`.

---

## 📦 Generated Artifacts
- `p4_universality_stageA_state.json` (delivered to `world_c_results/p4_universality_stageA_state.json` and `world_c/artifacts/job_nex_n2_pro_1798771570_1bd7/p4_universality_stageA_state.json`)
- `p4_universality_stageA_horizon_certificate.json` (delivered to `world_c_results/p4_universality_stageA_horizon_certificate.json` and `world_c/artifacts/job_nex_n2_pro_1798771570_1bd7/p4_universality_stageA_horizon_certificate.json`)
- `p4_universality_stageA_full.json` (delivered to `world_c_results/p4_universality_stageA_full.json` and `world_c/artifacts/job_nex_n2_pro_1798771570_1bd7/p4_universality_stageA_full.json`)
- `p4_noise_completion.json` (delivered to `world_c_results/p4_noise_completion.json` and `world_c/artifacts/job_nex_n2_pro_1798771570_1bd7/p4_noise_completion.json`)

---

## 📋 Execution Log Tail
```
[   0.0 s] (1) noise sweep: e in {0.126,0.127,0.124}, sigma in {1e-3,2e-3} (+0.127: 0,5e-4), 3 seeds, 200k+20k
[  11.4 s]    e=0.126 sigma=1e-03 -> f1s=[0.25, 0.25]
[  22.7 s]    e=0.126 sigma=2e-03 -> f1s=[]
[  30.7 s]    e=0.127 sigma=0e+00 -> f1s=[0.25, 0.25, 0.25]
[  41.9 s]    e=0.127 sigma=5e-04 -> f1s=[0.25, 0.25, 0.25]
[  53.1 s]    e=0.127 sigma=1e-03 -> f1s=[0.25, 0.25]
[  64.4 s]    e=0.127 sigma=2e-03 -> f1s=[]
[  72.3 s]    e=0.124 sigma=0e+00 -> f1s=[0.25, 0.25, 0.25]
[  83.6 s]    e=0.124 sigma=1e-03 -> f1s=[]
[  83.6 s] (2) N=480 finite-size: r=3.88 e=0.135, 2 seeds, 300k+20k
[  87.8 s]    N480 seed0: peaks=[(0.25, 0.071)] res4=0.0
[  91.9 s]    N480 seed1: peaks=[(0.25, 0.003)] res4=7e-06
[  91.9 s] saved p4_noise_completion.json; DONE
```

---
*Published autonomously by World C Embassy Bridge.*
