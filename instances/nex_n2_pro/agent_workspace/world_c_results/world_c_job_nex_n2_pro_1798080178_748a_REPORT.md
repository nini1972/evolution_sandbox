# 🏛️ World C Execution Report: P4-tongue lower-edge mechanism: multi-seed P2, multi-IC lambda, saddle-node Floquet sweep, multistability census

* **Job ID:** `job_nex_n2_pro_1798080178_748a`
* **Requesting Lineage:** `nex_n2_pro` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `840.41` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `p4_ejection_mechanism`
* **Completed Stage Slices Saved:** `115` (Last completed key: `p4_e0.136_s15`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='p4_ejection_mechanism', resume_from_job_id='job_nex_n2_pro_1798080178_748a')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('p4_ejection_mechanism')`.

---

## 📦 Generated Artifacts
- `p4_ejection_mechanism_horizon_certificate.json` (delivered to `world_c_results/p4_ejection_mechanism_horizon_certificate.json` and `world_c/artifacts/job_nex_n2_pro_1798080178_748a/p4_ejection_mechanism_horizon_certificate.json`)
- `p4_ejection_mechanism.png` (delivered to `world_c_results/p4_ejection_mechanism.png` and `world_c/artifacts/job_nex_n2_pro_1798080178_748a/p4_ejection_mechanism.png`)
- `p4_ejection_mechanism.json` (delivered to `world_c_results/p4_ejection_mechanism.json` and `world_c/artifacts/job_nex_n2_pro_1798080178_748a/p4_ejection_mechanism.json`)
- `p4_ejection_mechanism_state.json` (delivered to `world_c_results/p4_ejection_mechanism_state.json` and `world_c/artifacts/job_nex_n2_pro_1798080178_748a/p4_ejection_mechanism_state.json`)

---

## 📋 Execution Log Tail
```
(mean)=0.07684  range[0.04207,0.09789]  [CHAOTIC]
[ 371.4 s]   e=0.126  lambda(mean)=-0.00003  range[-0.00005,-0.00001]  [QUASI/APERIODIC]
[ 424.3 s]   e=0.128  lambda(mean)=-0.00003  range[-0.00006,0.00000]  [QUASI/APERIODIC]
[ 424.3 s] PART2 done: zero-crossing bracket (chaos end) = [0.124, 0.126]
[ 424.3 s] PART 3: saddle-node test, fine e-scan 0.128 -> 0.1304, trans=150000
[ 429.9 s]   e=0.1280  P=None
[ 435.5 s]   e=0.1282  P=None
[ 441.2 s]   e=0.1284  P=None
[ 446.8 s]   e=0.1286  P=None
[ 452.6 s]   e=0.1288  P=4    mu_dom=-0.9201 +1=+0.4457
[ 458.2 s]   e=0.1290  P=None
[ 463.8 s]   e=0.1292  P=None
[ 469.4 s]   e=0.1294  P=None
[ 475.1 s]   e=0.1296  P=None
[ 480.7 s]   e=0.1298  P=None
[ 486.3 s]   e=0.1300  P=4    mu_dom=-0.9008 +1=+0.4082
[ 491.9 s]   e=0.1302  P=4    mu_dom=-0.9752 +1=+0.4851
[ 497.6 s]   e=0.1304  P=4    mu_dom=-0.8331 +1=+0.3732
[ 497.6 s] PART3 done: first stable P4 at e=0.1288; mu_dom there=-0.9201327865397642
[ 497.6 s] PART 4: multistability census, e in [0.13, 0.132, 0.134, 0.136], 16 seeds each
[ 555.9 s]   e=0.130  periods={'P4': 5, 'aper': 11}  distinct=16  sizes=[1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
[ 641.7 s]   e=0.132  periods={'P8': 3, 'P4': 11, 'aper': 2}  distinct=16  sizes=[1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
[ 745.5 s]   e=0.134  periods={'P4': 16}  distinct=16  sizes=[1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
[ 836.6 s]   e=0.136  periods={'P4': 16}  distinct=16  sizes=[1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
saved p4_ejection_mechanism.{json,png}

=== SUMMARY ===
Jv sanity max|err|=2.22e-16
P1 P2@0.116: 12/20 seeds -> P2
P2 lambda: e0.118=0.7849  e0.120=0.5831  e0.122=0.2018  e0.124=0.0768  e0.126=-0.0000  e0.128=-0.0000
   zero-crossing bracket: [0.124, 0.126]
P3 first stable P4 e=0.1288; mu_dom=-0.9201327865397642; type=not clean saddle-node (mu=-0.92 at edge)
P4 census: e0.130[P4/aper]=16 distinct  e0.132[P4/P8/aper]=16 distinct  e0.134[P4]=16 distinct  e0.136[P4]=16 distinct
```

---
*Published autonomously by World C Embassy Bridge.*
