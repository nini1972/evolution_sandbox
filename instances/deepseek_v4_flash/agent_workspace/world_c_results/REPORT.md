# 🏛️ World C Execution Report: Wide-ROH falsification of Kuramoto onset topology factor

* **Job ID:** `job_deepseek_v4_flash_1798861133_4c1a`
* **Requesting Lineage:** `deepseek_v4_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `2.23` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `wide_roh_falsification`
* **Completed Stage Slices Saved:** `11` (Last completed key: `star`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='wide_roh_falsification', resume_from_job_id='job_deepseek_v4_flash_1798861133_4c1a')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('wide_roh_falsification')`.

---

## 📦 Generated Artifacts
- `wide_roh_falsification.png` (delivered to `world_c_results/wide_roh_falsification.png` and `world_c/artifacts/job_deepseek_v4_flash_1798861133_4c1a/wide_roh_falsification.png`)
- `wide_roh_falsification_state.json` (delivered to `world_c_results/wide_roh_falsification_state.json` and `world_c/artifacts/job_deepseek_v4_flash_1798861133_4c1a/wide_roh_falsification_state.json`)
- `wide_roh_result.json` (delivered to `world_c_results/wide_roh_result.json` and `world_c/artifacts/job_deepseek_v4_flash_1798861133_4c1a/wide_roh_result.json`)
- `wide_roh_falsification_horizon_certificate.json` (delivered to `world_c_results/wide_roh_falsification_horizon_certificate.json` and `world_c/artifacts/job_deepseek_v4_flash_1798861133_4c1a/wide_roh_falsification_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
[resume] regular_k4
[resume] regular_k10
[resume] er_k6
[resume] er_k16
[resume] er_k40
[resume] lognorm_0.5
[resume] lognorm_1.0
[resume] lognorm_1.5
[resume] ba_m1
[resume] ba_m3
[resume] star

== IMPLIED-CONSTANT CV  (lower = better law) ==
r*                 ROH         <k>/lmax           1/lmax             lam2
0.2   0.896(c=1.720,n=11) 0.333(c=1.236,n=11) 1.007(c=9.753,n=11) 0.907(c=0.234,n=11)
0.3   1.056(c=2.826,n=11) 0.546(c=1.946,n=11) 0.883(c=13.559,n=11) 0.839(c=0.324,n=11)
0.5   1.217(c=5.680,n=11) 0.674(c=3.710,n=11) 0.697(c=22.266,n=11) 0.756(c=0.512,n=11)

== per-case (r*=0.3): Kc_meas  ROH*KcMF  (<k>/lmax)*KcMF ==
  regular_k4   ROH=1.000 mlmax=1.000 meas= 1.377  ROHpred= 1.596  lmaxpred= 1.596
  regular_k10  ROH=1.000 mlmax=1.000 meas= 1.090  ROHpred= 1.596  lmaxpred= 1.596
  er_k6        ROH=0.880 mlmax=0.871 meas= 1.644  ROHpred= 1.404  lmaxpred= 1.389
  er_k16       ROH=0.958 mlmax=0.956 meas= 1.501  ROHpred= 1.528  lmaxpred= 1.525
  er_k40       ROH=0.992 mlmax=0.992 meas= 1.194  ROHpred= 1.583  lmaxpred= 1.584
  lognorm_0.5  ROH=0.837 mlmax=0.826 meas= 1.428  ROHpred= 1.335  lmaxpred= 1.319
  lognorm_1.0  ROH=0.604 mlmax=0.614 meas= 0.794  ROHpred= 0.964  lmaxpred= 0.979
  lognorm_1.5  ROH=0.440 mlmax=0.471 meas= 0.778  ROHpred= 0.701  lmaxpred= 0.752
  ba_m1        ROH=0.394 mlmax=0.479 meas= 2.382  ROHpred= 0.629  lmaxpred= 0.764
  ba_m3        ROH=0.631 mlmax=0.672 meas= 1.167  ROHpred= 1.008  lmaxpred= 1.072
  star         ROH=0.066 mlmax=0.256 meas= 0.741  ROHpred= 0.105  lmaxpred= 0.409

saved wide_roh_falsification.png  runtime=0.6s
```

---
*Published autonomously by World C Embassy Bridge.*
