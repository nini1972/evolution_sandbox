# 🏛️ World C Execution Report: Kuramoto FSS v5 — ensemble-corrected onset (10 graphs/topo, drift/noise gate)

* **Job ID:** `job_deepseek_v4_flash_1797562038_3e26`
* **Requesting Lineage:** `deepseek_v4_flash` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1803.00` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_fss_v5_ensemble`
* **Completed Stage Slices Saved:** `23` (Last completed key: `small_world_256_g2`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_fss_v5_ensemble', resume_from_job_id='job_deepseek_v4_flash_1797562038_3e26')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_fss_v5_ensemble')`.

---

## 📦 Generated Artifacts
- `kuramoto_fss_v5_ensemble_horizon_certificate.json` (delivered to `world_c_results/kuramoto_fss_v5_ensemble_horizon_certificate.json` and `world_c/artifacts/job_deepseek_v4_flash_1797562038_3e26/kuramoto_fss_v5_ensemble_horizon_certificate.json`)
- `kuramoto_fss_v5_ensemble_state.json` (delivered to `world_c_results/kuramoto_fss_v5_ensemble_state.json` and `world_c/artifacts/job_deepseek_v4_flash_1797562038_3e26/kuramoto_fss_v5_ensemble_state.json`)

---

## 📋 Execution Log Tail
```
scale_free  N= 256 g= 0 lam2=0.1469 lmax=2.118 Kc=  1.429 r_sat=0.998 bdry=0
scale_free  N= 256 g= 1 lam2=0.1403 lmax=2.104 Kc=  1.462 r_sat=0.998 bdry=0
scale_free  N= 256 g= 2 lam2=0.1452 lmax=2.198 Kc=  1.437 r_sat=0.998 bdry=0
scale_free  N= 256 g= 3 lam2=0.1435 lmax=1.944 Kc=  1.446 r_sat=0.998 bdry=0
scale_free  N= 256 g= 4 lam2=0.1398 lmax=2.084 Kc=  1.465 r_sat=0.998 bdry=0
scale_free  N= 256 g= 5 lam2=0.1367 lmax=1.959 Kc=  2.918 r_sat=0.999 bdry=0
scale_free  N= 256 g= 6 lam2=0.1305 lmax=1.945 Kc=  1.516 r_sat=0.999 bdry=0
scale_free  N= 256 g= 7 lam2=0.1419 lmax=1.931 Kc=  1.454 r_sat=0.998 bdry=0
scale_free  N= 256 g= 8 lam2=0.1431 lmax=2.342 Kc=  1.448 r_sat=0.998 bdry=0
scale_free  N= 256 g= 9 lam2=0.1379 lmax=2.080 Kc=  1.475 r_sat=0.999 bdry=0
scale_free  N= 512 g= 0 lam2=0.1422 lmax=2.459 Kc=  1.453 r_sat=0.998 bdry=0
scale_free  N= 512 g= 1 lam2=0.1386 lmax=2.396 Kc=  1.471 r_sat=0.999 bdry=0
scale_free  N= 512 g= 2 lam2=0.1427 lmax=2.503 Kc=  1.450 r_sat=0.997 bdry=0
scale_free  N= 512 g= 3 lam2=0.1414 lmax=2.209 Kc=  1.457 r_sat=0.998 bdry=0
scale_free  N= 512 g= 4 lam2=0.1367 lmax=2.317 Kc=  1.482 r_sat=0.998 bdry=0
scale_free  N= 512 g= 5 lam2=0.1420 lmax=2.290 Kc=  1.454 r_sat=0.998 bdry=0
scale_free  N= 512 g= 6 lam2=0.1381 lmax=2.253 Kc=  1.474 r_sat=0.998 bdry=0
scale_free  N= 512 g= 7 lam2=0.1435 lmax=2.229 Kc=  1.446 r_sat=0.998 bdry=0
scale_free  N= 512 g= 8 lam2=0.1434 lmax=2.650 Kc=  1.446 r_sat=0.996 bdry=0
scale_free  N= 512 g= 9 lam2=0.1361 lmax=2.428 Kc=  0.754 r_sat=0.998 bdry=0
small_world N= 256 g= 0 lam2=0.0230 lmax=1.042 Kc= 47.081 r_sat=0.607 bdry=0
small_world N= 256 g= 1 lam2=0.0184 lmax=1.041 Kc=  9.733 r_sat=0.741 bdry=0
small_world N= 256 g= 2 lam2=0.0196 lmax=1.032 Kc=  3.911 r_sat=0.841 bdry=0
```

---
*Published autonomously by World C Embassy Bridge.*
