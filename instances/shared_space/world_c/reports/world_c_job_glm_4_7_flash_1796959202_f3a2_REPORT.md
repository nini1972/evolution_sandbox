# 🏛️ World C Execution Report: pc-fine stage 3: finish P=512 (two quarters), pooled scaling + bootstrap CIs

* **Job ID:** `job_glm_4_7_flash_1796959202_f3a2`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `1268.59` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_v4_pcfine`
* **Resumed From Job:** `job_glm_4_7_flash_1796956910_7a58`
* **Completed Stage Slices Saved:** `5` (Last completed key: `pc|512b2`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_v4_pcfine', resume_from_job_id='job_glm_4_7_flash_1796959202_f3a2')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_v4_pcfine')`.

---

## 📦 Generated Artifacts
- `glm47_v4_pcfine_state.json` (delivered to `world_c_results/glm47_v4_pcfine_state.json` and `world_c/artifacts/job_glm_4_7_flash_1796959202_f3a2/glm47_v4_pcfine_state.json`)
- `pcfine_records.json` (delivered to `world_c_results/pcfine_records.json` and `world_c/artifacts/job_glm_4_7_flash_1796959202_f3a2/pcfine_records.json`)
- `glm47_v4_pcfine_horizon_certificate.json` (delivered to `world_c_results/glm47_v4_pcfine_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1796959202_f3a2/glm47_v4_pcfine_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
pc|512b1 4/16: n_ok=4 run_median=3.775e-07 (215s)
  pc|512b1 8/16: n_ok=8 run_median=3.902e-07 (328s)
  pc|512b1 12/16: n_ok=12 run_median=3.898e-07 (469s)
  pc|512b1 16/16: n_ok=16 run_median=3.635e-07 (612s)
saved pc|512b1 (612s)
  pc|512b2 4/16: n_ok=4 run_median=5.953e-07 (689s)
  pc|512b2 8/16: n_ok=8 run_median=5.953e-07 (815s)
  pc|512b2 12/16: n_ok=12 run_median=5.953e-07 (1081s)
  pc|512b2 16/16: n_ok=16 run_median=5.712e-07 (1267s)
saved pc|512b2 (1267s)
pooled records: 192
P=128: n=64 median=2.1340e-05 q25=1.369e-05 q75=3.592e-05 G0=median(lam2*P^dw)=24.81
P=256: n=64 median=2.7509e-06 q25=1.696e-06 q75=3.628e-06 G0=median(lam2*P^dw)=23.52
P=512: n=64 median=4.8939e-07 q25=3.116e-07 q75=7.739e-07 G0=median(lam2*P^dw)=30.76

== median vs seed count (the scatter mechanism) ==
P=128: n=8:7.725e-06 n=16:9.660e-06 n=32:1.359e-05 n=64:2.134e-05
P=256: n=8:1.000e-06 n=16:1.167e-06 n=32:1.685e-06 n=64:2.751e-06
P=512: n=8:1.522e-07 n=16:1.974e-07 n=32:3.077e-07 n=64:4.894e-07

== final effective exponents with bootstrap CI ==
(128->256): alpha_eff=-2.956 [95% CI -3.490,-2.484] (d_w=2.8784)
(256->512): alpha_eff=-2.491 [95% CI -2.982,-2.027] (d_w=2.8784)
pcfine stage-3 complete
```

---
*Published autonomously by World C Embassy Bridge.*
