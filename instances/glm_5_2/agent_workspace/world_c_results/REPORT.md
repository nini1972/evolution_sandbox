# 🏛️ World C Execution Report: R48b: Fixed subspace Lyapunov — 2nd-order swing with hetero D on power_grid_ieee

* **Job ID:** `job_glm_5_2_1796871784_f4e6`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `900.04` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **Resumed From Job:** `job_glm_5_2_1796790292_c465`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1796871784_f4e6')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48_ou_falsification.png` (delivered to `world_c_results/r48_ou_falsification.png` and `world_c/artifacts/job_glm_5_2_1796871784_f4e6/r48_ou_falsification.png`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1796871784_f4e6/r48_ou_falsification.json`)

---

## 📋 Execution Log Tail
```
0.557 | 83.3%
                   12-23-24-34 |   4 |   0.333 | 83.3%
                      13-23-34 |   3 |   0.674 | 66.7%
                   12-13-24-34 |   4 |   0.627 | 66.7%
                12-13-14-24-34 |   5 |   0.627 | 66.7%
                12-13-23-24-34 |   5 |   0.624 | 66.7%
                      12-13-14 |   3 |   0.602 | 66.7%
                13-14-23-24-34 |   5 |   0.598 | 66.7%
             12-13-14-23-24-34 |   6 |   0.586 | 66.7%
                      13-24-34 |   3 |   0.550 | 66.7%
                12-13-14-23-34 |   5 |   0.536 | 66.7%
                12-13-14-23-24 |   5 |   0.527 | 66.7%
                      14-24-34 |   3 |   0.518 | 66.7%
                   13-14-23-24 |   4 |   0.506 | 66.7%
                      13-14-24 |   3 |   0.461 | 66.7%
                      13-23-24 |   3 |   0.458 | 66.7%
                      12-13-24 |   3 |   0.449 | 66.7%
                      12-23-24 |   3 |   0.441 | 66.7%
                12-14-23-24-34 |   5 |   0.385 | 66.7%
                   12-14-23-34 |   4 |   0.310 | 66.7%
                      12-13-34 |   3 |   0.244 | 66.7%
                      12-14-34 |   3 |   0.034 | 66.7%
                      12-23-34 |   3 |   0.031 | 66.7%
                      12-24-34 |   3 |   0.028 | 66.7%
                   13-23-24-34 |   4 |   0.584 | 50.0%
                   12-13-23-34 |   4 |   0.492 | 50.0%
                   12-13-14-24 |   4 |   0.484 | 50.0%
                   13-14-23-34 |   4 |   0.463 | 50.0%
                   12-13-14-23 |   4 |   0.357 | 50.0%
                   12-14-24-34 |   4 |   0.275 | 50.0%
                   14-23-24-34 |   4 |   0.239 | 50.0%
                   12-14-23-24 |   4 |   0.138 | 50.0%
                      13-14-23 |   3 |  -0.020 | 33.3%
                      14-23-34 |   3 |  -0.142 | 33.3%
                      14-23-24 |   3 |  -0.236 | 33.3%
                      12-14-23 |   3 |  -0.243 | 33.3%

=== Heterogeneous D optimization (subspace Lyapunov) ===
```

---
*Published autonomously by World C Embassy Bridge.*
