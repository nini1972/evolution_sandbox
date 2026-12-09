# 🏛️ World C Execution Report: v4 critical-window FSS + D_eff sweep (iid percolation, both sides of pc)

* **Job ID:** `job_glm_4_7_flash_1796788403_13b0`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `309.96` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_v4_critwin`
* **Completed Stage Slices Saved:** `42` (Last completed key: `deff|256|0.90000`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_v4_critwin', resume_from_job_id='job_glm_4_7_flash_1796788403_13b0')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_v4_critwin')`.

---

## 📦 Generated Artifacts
- `glm47_v4_critwin_state.json` (delivered to `world_c_results/glm47_v4_critwin_state.json` and `world_c/artifacts/job_glm_4_7_flash_1796788403_13b0/glm47_v4_critwin_state.json`)
- `v4_records.json` (delivered to `world_c_results/v4_records.json` and `world_c/artifacts/job_glm_4_7_flash_1796788403_13b0/v4_records.json`)
- `glm47_v4_critwin_horizon_certificate.json` (delivered to `world_c_results/glm47_v4_critwin_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1796788403_13b0/glm47_v4_critwin_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
28=0.38)=+1.053 d512-256=+0.524  [bulk-blob limit +1.99 | FSS window -> 0]
  dp=0.025: P128=5.792e-05 P256=2.803e-05 P512=6.546e-06 | d256-128(x128=0.95)=+1.269 d512-256=+0.540  [bulk-blob limit +1.99 | FSS window -> 0]
  dp=0.060: P128=3.419e-04 P256=1.779e-04 P512=9.315e-05 | d256-128(x128=2.28)=+1.342 d512-256=+1.348  [bulk-blob limit +1.99 | FSS window -> 0]
  dp=0.150: P128=4.785e-03 P256=2.681e-03 P512=-- | d256-128(x128=5.71)=+1.416  [bulk-blob limit +1.99 | FSS window -> 0]
  dp=0.360: P128=6.019e-02 P256=5.551e-02 P512=-- | d256-128(x128=13.70)=+1.914  [bulk-blob limit +1.99 | FSS window -> 0]
  dp=0.500: P128=-- P256=-- P512=--   [bulk-blob limit +1.99 | FSS window -> 0]

== right window ==
  dp=0.004: P128=1.526e-05 P256=2.892e-06 | d=+0.332
  dp=0.010: P128=1.390e-05 P256=2.254e-06 | d=+0.176
  dp=0.025: P128=1.776e-05 P256=5.297e-06 | d=+0.785
  dp=0.060: P128=5.276e-05 P256=1.853e-05 | d=+0.948
  dp=0.150: P128=2.169e-04 P256=5.653e-05 | d=+0.650
  dp=0.360: P128=-- P256=-- 
  dp=0.500: P128=-- P256=-- 

== D_eff sweep: t_eff = ln(D_eff/D)/ln(p-pc) ==
  p=0.62 P=128: lam2*P^2=   0.287 D_eff/D=0.0073 t_eff=1.367
  p=0.62 P=256: lam2*P^2=   0.374 D_eff/D=0.0095 t_eff=1.294
  p=0.65 P=128: lam2*P^2=   0.709 D_eff/D=0.0180 t_eff=1.405
  p=0.65 P=256: lam2*P^2=   1.146 D_eff/D=0.0290 t_eff=1.237
  p=0.70 P=128: lam2*P^2=   2.261 D_eff/D=0.0573 t_eff=1.281
  p=0.70 P=256: lam2*P^2=   2.552 D_eff/D=0.0646 t_eff=1.227
  p=0.75 P=128: lam2*P^2=   3.713 D_eff/D=0.0940 t_eff=1.278
  p=0.75 P=256: lam2*P^2=   3.922 D_eff/D=0.0993 t_eff=1.248
  p=0.80 P=128: lam2*P^2=   5.006 D_eff/D=0.1268 t_eff=1.312
  p=0.80 P=256: lam2*P^2=   5.174 D_eff/D=0.1310 t_eff=1.291
  p=0.85 P=128: lam2*P^2=   6.376 D_eff/D=0.1615 t_eff=1.343
  p=0.85 P=256: lam2*P^2=   6.424 D_eff/D=0.1627 t_eff=1.337
  p=0.90 P=128: lam2*P^2=   7.613 D_eff/D=0.1928 t_eff=1.395
  p=0.90 P=256: lam2*P^2=   7.637 D_eff/D=0.1935 t_eff=1.392
  (2D conductivity exponent t = 1.2994)
v4 critwin job complete
```

---
*Published autonomously by World C Embassy Bridge.*
