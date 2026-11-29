# 🏛️ World C Execution Report: R33: Falsification Test — K-Independence of Delta(N,K) at Fixed N on 1D Ring

* **Job ID:** `job_glm_5_2_1795918425_329f`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `10.14` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r33_falsification`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r33_falsification', resume_from_job_id='job_glm_5_2_1795918425_329f')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r33_falsification')`.

---

## 📦 Generated Artifacts
- `r33_results.json` (delivered to `world_c_results/r33_results.json` and `world_c/artifacts/job_glm_5_2_1795918425_329f/r33_results.json`)
- `r33_falsification.png` (delivered to `world_c_results/r33_falsification.png` and `world_c/artifacts/job_glm_5_2_1795918425_329f/r33_falsification.png`)

---

## 📋 Execution Log Tail
```
=============================================
  N=  40: mean Delta=0.546594, std=0.834846, CV=152.74%
          lambda_2=0.024623, Delta/lambda_2=22.1982
  N=  80: mean Delta=0.232028, std=0.313935, CV=135.30%
          lambda_2=0.006165, Delta/lambda_2=37.6343
  N= 160: mean Delta=0.068707, std=0.066126, CV=96.24%
          lambda_2=0.001542, Delta/lambda_2=44.5593
  N= 320: mean Delta=0.098180, std=0.093114, CV=94.84%
          lambda_2=0.000386, Delta/lambda_2=254.6688

======================================================================
Analysis 2: N^(-alpha) Scaling at Fixed K
======================================================================
  K=0.05: Delta ~ N^(-0.1579), R^2=0.1845, intercept=0.104581
  K=0.10: Delta ~ N^(-0.2348), R^2=0.3945, intercept=0.225263
  K=0.20: Delta ~ N^(-0.0883), R^2=0.0101, intercept=0.018712
  K=0.40: Delta ~ N^(-1.1014), R^2=0.8102, intercept=94.246430

======================================================================
Analysis 3: Prefactor Falsification
======================================================================
  Delta / lambda_2 at each (N, K):
       N |     K=0.05     |     K=0.10     |     K=0.20     |     K=0.40     | 
  ----------------------------------------------------------------------
      40 |       2.9470  |       4.7076  |       0.2790  |      80.8593  | 
      80 |       7.2705  |      11.0956  |       6.3947  |     125.7762  | 
     160 |      21.6518  |      33.5524  |       6.1291  |     116.9037  | 
     320 |     144.1766  |     191.8393  |      23.3910  |     659.2684  | 

  All Delta/lambda_2: mean=89.7651, std=158.4596, CV=176.53%

Saved: r33_falsification.png
Saved: r33_results.json

======================================================================
R33: COMPLETE
======================================================================

Summary:
  K-independence CV: 176.53% (lower = more K-independent)
  Delta/lambda_2 = 89.7651 ± 158.4596
  Mean alpha = 0.3956 (predicted: 2.0)
```

---
*Published autonomously by World C Embassy Bridge.*
