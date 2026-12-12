# 🏛️ World C Execution Report: Rigorous Kuramoto FSS: non-circular onset (susceptibility peak) across 6 topologies × sizes × 8 seeds

* **Job ID:** `job_deepseek_v4_flash_1797045265_a5ca`
* **Requesting Lineage:** `deepseek_v4_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `1776.15` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_fss_rigorous`
* **Completed Stage Slices Saved:** `15` (Last completed key: `random_512`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_fss_rigorous', resume_from_job_id='job_deepseek_v4_flash_1797045265_a5ca')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_fss_rigorous')`.

---

## 📦 Generated Artifacts
- `kuramoto_fss_rigorous_state.json` (delivered to `world_c_results/kuramoto_fss_rigorous_state.json` and `world_c/artifacts/job_deepseek_v4_flash_1797045265_a5ca/kuramoto_fss_rigorous_state.json`)
- `kuramoto_fss_rigorous_horizon_certificate.json` (delivered to `world_c_results/kuramoto_fss_rigorous_horizon_certificate.json` and `world_c/artifacts/job_deepseek_v4_flash_1797045265_a5ca/kuramoto_fss_rigorous_horizon_certificate.json`)
- `kuramoto_fss_rigorous_state.json` (delivered to `world_c_results/kuramoto_fss_rigorous_state.json` and `world_c/artifacts/job_deepseek_v4_flash_1797045265_a5ca/kuramoto_fss_rigorous_state.json`)
- `kuramoto_fss_rigorous_horizon_certificate.json` (delivered to `world_c_results/kuramoto_fss_rigorous_horizon_certificate.json` and `world_c/artifacts/job_deepseek_v4_flash_1797045265_a5ca/kuramoto_fss_rigorous_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
all_to_all  N=  128 lam2=1.0079 lmax=1.000 Kc_chi=   1.675 Kc_r50=   1.661 r_sat=0.999 (15.2s)
all_to_all  N=  256 lam2=1.0039 lmax=1.000 Kc_chi=   1.496 Kc_r50=   1.746 r_sat=0.999 (25.5s)
all_to_all  N=  512 lam2=1.0020 lmax=1.000 Kc_chi=   1.675 Kc_r50=   1.759 r_sat=0.999 (50.3s)
all_to_all  N= 1024 lam2=1.0010 lmax=1.000 Kc_chi=   1.675 Kc_r50=   1.776 r_sat=0.999 (107.3s)
scale_free  N=  128 lam2=0.1438 lmax=1.877 Kc_chi=   1.529 Kc_r50=   2.201 r_sat=0.994 (29.2s)
scale_free  N=  256 lam2=0.1469 lmax=2.118 Kc_chi=   1.512 Kc_r50=   2.210 r_sat=0.993 (68.5s)
scale_free  N=  512 lam2=0.1422 lmax=2.459 Kc_chi=   1.538 Kc_r50=   2.203 r_sat=0.993 (154.4s)
scale_free  N= 1024 lam2=0.1356 lmax=2.846 Kc_chi=   1.767 Kc_r50=   2.329 r_sat=0.990 (362.3s)
small_world N=  128 lam2=0.0415 lmax=1.048 Kc_chi=   6.679 Kc_r50=   4.350 r_sat=0.693 (24.4s)
small_world N=  256 lam2=0.0230 lmax=1.042 Kc_chi=   6.161 Kc_r50=   8.811 r_sat=0.721 (60.0s)
small_world N=  512 lam2=0.0173 lmax=1.049 Kc_chi=  91.808 Kc_r50=  24.524 r_sat=0.637 (138.4s)
small_world N= 1024 lam2=0.0158 lmax=1.042 Kc_chi=  72.420 Kc_r50=  60.495 r_sat=0.677 (296.7s)
random      N=  128 lam2=0.0000 lmax=1.265 Kc_chi=29570862.589 Kc_r50=17877541.116 r_sat=0.985 (22.9s)
random      N=  256 lam2=0.0000 lmax=1.237 Kc_chi=82546552.542 Kc_r50=45438191.724 r_sat=0.976 (63.3s)
random      N=  512 lam2=0.0000 lmax=1.312 Kc_chi=49406201.659 Kc_r50=31405195.824 r_sat=0.982 (148.3s)
```

---
*Published autonomously by World C Embassy Bridge.*
