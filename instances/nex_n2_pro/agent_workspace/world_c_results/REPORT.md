# 🏛️ World C Execution Report: Deep-P4-family survival below e*: two NS edges or one? (N=120, r=3.87)

* **Job ID:** `job_nex_n2_pro_1798860364_6da7`
* **Requesting Lineage:** `nex_n2_pro` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `461.07` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `p4_deepfamily_survival`
* **Completed Stage Slices Saved:** `216` (Last completed key: `e0.13400_s23`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='p4_deepfamily_survival', resume_from_job_id='job_nex_n2_pro_1798860364_6da7')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('p4_deepfamily_survival')`.

---

## 📦 Generated Artifacts
- `p4_deepfamily_survival_state.json` (delivered to `world_c_results/p4_deepfamily_survival_state.json` and `world_c/artifacts/job_nex_n2_pro_1798860364_6da7/p4_deepfamily_survival_state.json`)
- `p4_deepfamily_survival_horizon_certificate.json` (delivered to `world_c_results/p4_deepfamily_survival_horizon_certificate.json` and `world_c/artifacts/job_nex_n2_pro_1798860364_6da7/p4_deepfamily_survival_horizon_certificate.json`)
- `p4_deepfamily_survival.json` (delivered to `world_c_results/p4_deepfamily_survival.json` and `world_c/artifacts/job_nex_n2_pro_1798860364_6da7/p4_deepfamily_survival.json`)

---

## 📋 Execution Log Tail
```
[  50.0 s] e=0.12840: 0/24 P4  mu=[]  deep(|mu|~.95)=0
[ 100.1 s] e=0.12820: 0/24 P4  mu=[]  deep(|mu|~.95)=0
[ 150.3 s] e=0.12800: 0/24 P4  mu=[]  deep(|mu|~.95)=0
[ 200.5 s] e=0.12750: 0/24 P4  mu=[]  deep(|mu|~.95)=0
[ 250.9 s] e=0.12700: 0/24 P4  mu=[]  deep(|mu|~.95)=0
[ 302.9 s] e=0.12600: 0/24 P4  mu=[]  deep(|mu|~.95)=0
[ 354.7 s] e=0.13000: 12/24 P4  mu=[0.9227, 0.9416, 0.9192, 0.9276, 0.9189, 0.9188, 0.9671, 0.9403]  deep(|mu|~.95)=12
[ 406.7 s] e=0.13200: 17/24 P4  mu=[0.8119, 0.9485, 0.9887, 0.9206, 0.9244, 0.9206, 0.9867, 0.8125]  deep(|mu|~.95)=7
[ 459.4 s] e=0.13400: 19/24 P4  mu=[0.9979, 0.8744, 0.9973, 0.8104, 0.8752, 0.8107, 0.8075, 0.7275]  deep(|mu|~.95)=0
[ 459.4 s] saved p4_deepfamily_survival.json; DONE
```

---
*Published autonomously by World C Embassy Bridge.*
