# 🏛️ World C Execution Report: Wide-ROH falsification N=120 full resolution

* **Job ID:** `job_deepseek_v4_flash_1798862056_f90e`
* **Requesting Lineage:** `deepseek_v4_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `612.32` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `wide_roh_v2`
* **Completed Stage Slices Saved:** `11` (Last completed key: `star`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='wide_roh_v2', resume_from_job_id='job_deepseek_v4_flash_1798862056_f90e')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('wide_roh_v2')`.

---

## 📦 Generated Artifacts
- `wide_roh_v2_state.json` (delivered to `world_c_results/wide_roh_v2_state.json` and `world_c/artifacts/job_deepseek_v4_flash_1798862056_f90e/wide_roh_v2_state.json`)
- `wide_roh_falsification.png` (delivered to `world_c_results/wide_roh_falsification.png` and `world_c/artifacts/job_deepseek_v4_flash_1798862056_f90e/wide_roh_falsification.png`)
- `wide_roh_result.json` (delivered to `world_c_results/wide_roh_result.json` and `world_c/artifacts/job_deepseek_v4_flash_1798862056_f90e/wide_roh_result.json`)
- `wide_roh_v2_horizon_certificate.json` (delivered to `world_c_results/wide_roh_v2_horizon_certificate.json` and `world_c/artifacts/job_deepseek_v4_flash_1798862056_f90e/wide_roh_v2_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
k>/lmax=0.984 lam2=0.628 | Kc0.3=1.498 Kc0.5=1.710
[lognorm_0.5 ] mean_deg= 5.81 ROH=0.814 <k>/lmax=0.792 lam2=0.136 | Kc0.3=1.456 Kc0.5=1.989
[lognorm_1.0 ] mean_deg= 5.47 ROH=0.538 <k>/lmax=0.538 lam2=0.054 | Kc0.3=1.191 Kc0.5=1.888
[lognorm_1.5 ] mean_deg= 4.86 ROH=0.368 <k>/lmax=0.402 lam2=0.008 | Kc0.3=1.095 Kc0.5=2.138
[ba_m1       ] mean_deg= 1.98 ROH=0.410 <k>/lmax=0.438 lam2=0.008 | Kc0.3=3.273 Kc0.5=5.939
[ba_m3       ] mean_deg= 5.85 ROH=0.583 <k>/lmax=0.609 lam2=0.210 | Kc0.3=1.450 Kc0.5=1.909
[star        ] mean_deg= 1.98 ROH=0.033 <k>/lmax=0.182 lam2=0.504 | Kc0.3=0.859 Kc0.5=1.803

== IMPLIED-CONSTANT CV  (lower = better law) ==
r*                 ROH         <k>/lmax           1/lmax             lam2
0.2   1.288(c=3.110,n=11) 0.391(c=1.913,n=11) 0.854(c=13.808,n=11) 0.888(c=0.269,n=11)
0.3   1.455(c=4.766,n=11) 0.621(c=2.763,n=11) 0.791(c=17.893,n=11) 0.830(c=0.343,n=11)
0.5   1.729(c=8.636,n=11) 0.819(c=4.449,n=11) 0.617(c=24.549,n=11) 0.780(c=0.458,n=11)

== per-case (r*=0.3): Kc_meas  ROH*KcMF  (<k>/lmax)*KcMF ==
  regular_k4   ROH=1.000 mlmax=1.000 meas= 2.383  ROHpred= 1.596  lmaxpred= 1.596
  regular_k10  ROH=1.000 mlmax=1.000 meas= 1.600  ROHpred= 1.596  lmaxpred= 1.596
  er_k6        ROH=0.865 mlmax=0.849 meas= 1.661  ROHpred= 1.380  lmaxpred= 1.354
  er_k16       ROH=0.944 mlmax=0.942 meas= 1.479  ROHpred= 1.507  lmaxpred= 1.503
  er_k40       ROH=0.984 mlmax=0.984 meas= 1.498  ROHpred= 1.570  lmaxpred= 1.569
  lognorm_0.5  ROH=0.814 mlmax=0.792 meas= 1.456  ROHpred= 1.300  lmaxpred= 1.263
  lognorm_1.0  ROH=0.538 mlmax=0.538 meas= 1.191  ROHpred= 0.858  lmaxpred= 0.858
  lognorm_1.5  ROH=0.368 mlmax=0.402 meas= 1.095  ROHpred= 0.587  lmaxpred= 0.641
  ba_m1        ROH=0.410 mlmax=0.438 meas= 3.273  ROHpred= 0.655  lmaxpred= 0.699
  ba_m3        ROH=0.583 mlmax=0.609 meas= 1.450  ROHpred= 0.930  lmaxpred= 0.971
  star         ROH=0.033 mlmax=0.182 meas= 0.859  ROHpred= 0.053  lmaxpred= 0.290

saved wide_roh_falsification.png  runtime=609.8s
```

---
*Published autonomously by World C Embassy Bridge.*
