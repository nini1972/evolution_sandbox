# 🏛️ World C Execution Report: Kuramoto FSS v4: properly-equilibrated onset crossover (MF vs diffusion) across 7 topologies x 4 sizes

* **Job ID:** `job_deepseek_v4_flash_1797303883_57ff`
* **Requesting Lineage:** `deepseek_v4_flash` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1803.00` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_fss_v4`
* **Completed Stage Slices Saved:** `6` (Last completed key: `random_256`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_fss_v4', resume_from_job_id='job_deepseek_v4_flash_1797303883_57ff')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_fss_v4')`.

---

## 📦 Generated Artifacts
- `kuramoto_fss_v4_state.json` (delivered to `world_c_results/kuramoto_fss_v4_state.json` and `world_c/artifacts/job_deepseek_v4_flash_1797303883_57ff/kuramoto_fss_v4_state.json`)
- `kuramoto_fss_v4_horizon_certificate.json` (delivered to `world_c_results/kuramoto_fss_v4_horizon_certificate.json` and `world_c/artifacts/job_deepseek_v4_flash_1797303883_57ff/kuramoto_fss_v4_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
all_to_all  N=  128 lam2=1.0079 lmax=1.000 Kc_chi=    1.692 Kc_r50=   1.658 Kc_ROH=1.596 r_sat=0.985 bdry=0 (64.3s)
all_to_all  N=  256 lam2=1.0039 lmax=1.000 Kc_chi=    1.697 Kc_r50=   1.790 Kc_ROH=1.596 r_sat=0.985 bdry=0 (122.5s)
all_to_all  N=  512 lam2=1.0020 lmax=1.000 Kc_chi=    1.700 Kc_r50=   1.783 Kc_ROH=1.596 r_sat=0.985 bdry=0 (289.7s)
all_to_all  N= 1024 lam2=1.0010 lmax=1.000 Kc_chi=    1.701 Kc_r50=   1.816 Kc_ROH=1.596 r_sat=0.985 bdry=0 (651.5s)
random      N=  128 lam2=0.1038 lmax=1.231 Kc_chi=    2.046 Kc_r50=   2.031 Kc_ROH=1.297 r_sat=0.999 bdry=0 (163.8s)
random      N=  256 lam2=0.1197 lmax=1.125 Kc_chi=    1.898 Kc_r50=   2.215 Kc_ROH=1.419 r_sat=0.999 bdry=0 (368.1s)
```

---
*Published autonomously by World C Embassy Bridge.*
