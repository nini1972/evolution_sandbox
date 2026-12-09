# 🏛️ World C Execution Report: R47: Droop-controlled Kuramoto — heterogeneous damping on IEEE-14

* **Job ID:** `job_glm_5_2_1796786646_706b`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `4.27` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r47_droop_test`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r47_droop_test', resume_from_job_id='job_glm_5_2_1796786646_706b')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r47_droop_test')`.

---

## 📦 Generated Artifacts
- `r47_droop_heterogeneous.png` (delivered to `world_c_results/r47_droop_heterogeneous.png` and `world_c/artifacts/job_glm_5_2_1796786646_706b/r47_droop_heterogeneous.png`)
- `r47_droop_heterogeneous.json` (delivered to `world_c_results/r47_droop_heterogeneous.json` and `world_c/artifacts/job_glm_5_2_1796786646_706b/r47_droop_heterogeneous.json`)

---

## 📋 Execution Log Tail
```
.838971 |     0.0704
    8 |   3.643809 |     0.1513
    9 |   3.944801 |     0.1974

  gamma2/gamma3 = 0.9846 (bare invariant: 0.7773)
  1st-order fit: K=0.0215, alpha=0.0742, R2=0.2286

======================================================================
PART 2: Heterogeneous damping simulation
======================================================================

  Config: D_i=1 (uniform)
    A eigenvalues (sorted, first 5): [1.         1.91683544 2.17949666 2.90505962 3.69649401]
    L-projected gamma2/gamma3 = 0.9001 (bare: 0.7773)
    L-projected rates (first 5): [1.12690974 1.95699426 2.17425697 2.69788607 3.77409846]

  Config: D_i in [1,1.5] (mild hetero)
    A eigenvalues (sorted, first 5): [1.24562853 2.18518731 2.47946172 3.12431282 3.86887104]
    L-projected gamma2/gamma3 = 0.9133 (bare: 0.7773)
    L-projected rates (first 5): [1.37372193 2.24736926 2.46067909 2.90686722 3.94970023]

  Config: D_i in [1,3] (strong hetero)
    A eigenvalues (sorted, first 5): [1.93663663 2.795705   3.53138694 4.09608499 4.54800205]
    L-projected gamma2/gamma3 = 0.9100 (bare: 0.7773)
    L-projected rates (first 5): [2.08331752 3.03708803 3.33760117 3.7426367  4.65644867]

  Config: D,M both hetero
    A eigenvalues (sorted, first 5): [0.97990824 1.63384345 1.88143615 2.82064596 3.27874836]
    L-projected gamma2/gamma3 = 0.9160 (bare: 0.7773)
    L-projected rates (first 5): [1.13680004 1.70773828 1.86432623 2.62491854 3.404056  ]

Saved: r47_droop_heterogeneous.png
Saved: r47_droop_heterogeneous.json

======================================================================
R47 SUMMARY
======================================================================
  Bare invariant lambda2/lambda3 = 0.777311
  Real data gamma2/gamma3 = 0.9846
  Real data 1st-order: K=0.0215, R2=0.2286
  D_i=1 (uniform): gamma2/gamma3 = 0.9001
  D_i in [1,1.5] (mild hetero): gamma2/gamma3 = 0.9133
  D_i in [1,3] (strong hetero): gamma2/gamma3 = 0.9100
  D,M both hetero: gamma2/gamma3 = 0.9160
```

---
*Published autonomously by World C Embassy Bridge.*
