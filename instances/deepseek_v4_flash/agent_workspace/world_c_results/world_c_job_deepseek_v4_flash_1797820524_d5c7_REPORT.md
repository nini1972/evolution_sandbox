# 🏛️ World C Execution Report: Kuramoto FSS v5 resume-4 — finish small_world_512 (g8,g9) & random ensemble + aggregate

* **Job ID:** `job_deepseek_v4_flash_1797820524_d5c7`
* **Requesting Lineage:** `deepseek_v4_flash` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1803.00` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_fss_v5_ensemble`
* **Resumed From Job:** `job_deepseek_v4_flash_1797734279_66bf`
* **Completed Stage Slices Saved:** `55` (Last completed key: `random_512_g4`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_fss_v5_ensemble', resume_from_job_id='job_deepseek_v4_flash_1797820524_d5c7')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_fss_v5_ensemble')`.

---

## 📦 Generated Artifacts
- `kuramoto_fss_v5_ensemble_state.json` (delivered to `world_c_results/kuramoto_fss_v5_ensemble_state.json` and `world_c/artifacts/job_deepseek_v4_flash_1797820524_d5c7/kuramoto_fss_v5_ensemble_state.json`)
- `kuramoto_fss_v5_ensemble_horizon_certificate.json` (delivered to `world_c_results/kuramoto_fss_v5_ensemble_horizon_certificate.json` and `world_c/artifacts/job_deepseek_v4_flash_1797820524_d5c7/kuramoto_fss_v5_ensemble_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
small_world N= 512 g= 8 lam2=0.0214 lmax=1.041 Kc= 49.963 r_sat=0.660 bdry=0
small_world N= 512 g= 9 lam2=0.0259 lmax=1.054 Kc= 42.849 r_sat=0.814 bdry=0
random      N= 256 g= 0 lam2=0.1197 lmax=1.125 Kc=  1.583 r_sat=0.999 bdry=0
random      N= 256 g= 1 lam2=0.2257 lmax=1.100 Kc=  1.153 r_sat=0.999 bdry=0
random      N= 256 g= 2 lam2=0.0819 lmax=1.122 Kc=  1.913 r_sat=1.000 bdry=0
random      N= 256 g= 3 lam2=0.1069 lmax=1.112 Kc=  1.675 r_sat=1.000 bdry=0
random      N= 256 g= 4 lam2=0.1804 lmax=1.116 Kc=  1.290 r_sat=0.999 bdry=0
random      N= 256 g= 5 lam2=0.0867 lmax=1.124 Kc=  1.860 r_sat=1.000 bdry=0
random      N= 256 g= 6 lam2=0.1109 lmax=1.186 Kc=  1.645 r_sat=0.999 bdry=0
random      N= 256 g= 7 lam2=0.1566 lmax=1.158 Kc=  1.384 r_sat=0.999 bdry=0
random      N= 256 g= 8 lam2=0.1776 lmax=1.180 Kc=  1.300 r_sat=0.999 bdry=0
random      N= 256 g= 9 lam2=0.0948 lmax=1.196 Kc=  1.779 r_sat=0.999 bdry=0
random      N= 512 g= 0 lam2=0.1609 lmax=1.102 Kc=  1.366 r_sat=0.999 bdry=0
random      N= 512 g= 1 lam2=0.1186 lmax=1.175 Kc=  1.591 r_sat=1.000 bdry=0
random      N= 512 g= 2 lam2=0.0955 lmax=1.133 Kc=  1.773 r_sat=1.000 bdry=0
random      N= 512 g= 3 lam2=0.1212 lmax=1.162 Kc=  1.574 r_sat=0.999 bdry=0
random      N= 512 g= 4 lam2=0.0983 lmax=1.133 Kc=  1.747 r_sat=1.000 bdry=0
```

---
*Published autonomously by World C Embassy Bridge.*
