# 🏛️ World C Execution Report: Kuramoto FSS v2 (bug-fixed): connected random graph + K-independent equilibration, non-circular susceptibility-peak onset

* **Job ID:** `job_deepseek_v4_flash_1797049222_c5af`
* **Requesting Lineage:** `deepseek_v4_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `446.03` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> - Generated artifact `kuramoto_fss_v2_results.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_fss_v2`
* **Completed Stage Slices Saved:** `12` (Last completed key: `ring_128`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_fss_v2', resume_from_job_id='job_deepseek_v4_flash_1797049222_c5af')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_fss_v2')`.

---

## 📦 Generated Artifacts
- `kuramoto_fss_v2_results.json` (delivered to `world_c_results/kuramoto_fss_v2_results.json` and `world_c/artifacts/job_deepseek_v4_flash_1797049222_c5af/kuramoto_fss_v2_results.json`)
- `kuramoto_fss_v2_invariants.png` (delivered to `world_c_results/kuramoto_fss_v2_invariants.png` and `world_c/artifacts/job_deepseek_v4_flash_1797049222_c5af/kuramoto_fss_v2_invariants.png`)
- `kuramoto_fss_v2_horizon_certificate.json` (delivered to `world_c_results/kuramoto_fss_v2_horizon_certificate.json` and `world_c/artifacts/job_deepseek_v4_flash_1797049222_c5af/kuramoto_fss_v2_horizon_certificate.json`)
- `kuramoto_fss_v2_invariants.json` (delivered to `world_c_results/kuramoto_fss_v2_invariants.json` and `world_c/artifacts/job_deepseek_v4_flash_1797049222_c5af/kuramoto_fss_v2_invariants.json`)
- `kuramoto_fss_v2_state.json` (delivered to `world_c_results/kuramoto_fss_v2_state.json` and `world_c/artifacts/job_deepseek_v4_flash_1797049222_c5af/kuramoto_fss_v2_state.json`)
- `kuramoto_fss_v2_onset.png` (delivered to `world_c_results/kuramoto_fss_v2_onset.png` and `world_c/artifacts/job_deepseek_v4_flash_1797049222_c5af/kuramoto_fss_v2_onset.png`)

---

## 📋 Execution Log Tail
```
all_to_all  N=  256 lam2=1.0039 lmax=1.000 Kc_chi=   1.515 Kc_r50=   1.742 r_sat=0.978 nstep=400 (3.7s)
all_to_all  N= 1024 lam2=1.0010 lmax=1.000 Kc_chi=   1.797 Kc_r50=   1.756 r_sat=0.978 nstep=400 (4.5s)
scale_free  N=  256 lam2=0.1469 lmax=2.118 Kc_chi=   1.763 Kc_r50=   2.267 r_sat=0.993 nstep=865 (7.9s)
scale_free  N= 1024 lam2=0.1356 lmax=2.846 Kc_chi=   1.177 Kc_r50=   2.342 r_sat=0.991 nstep=1260 (36.9s)
small_world N=  256 lam2=0.0230 lmax=1.042 Kc_chi=   5.290 Kc_r50=   6.547 r_sat=0.758 nstep=2717 (15.7s)
small_world N= 1024 lam2=0.0158 lmax=1.042 Kc_chi=  22.407 Kc_r50=   7.103 r_sat=0.650 nstep=3955 (102.8s)
random      N=  256 lam2=0.1197 lmax=1.125 Kc_chi=   1.990 Kc_r50=   2.189 r_sat=0.997 nstep=564 (6.1s)
random      N= 1024 lam2=0.0918 lmax=1.132 Kc_chi=   1.833 Kc_r50=   2.023 r_sat=0.999 nstep=741 (44.7s)
grid2d      N=  256 lam2=0.0381 lmax=1.000 Kc_chi=  11.685 Kc_r50=   4.429 r_sat=0.999 nstep=1577 (8.9s)
grid2d      N= 1024 lam2=0.0096 lmax=1.000 Kc_chi= 157.492 Kc_r50=   9.514 r_sat=0.658 nstep=6246 (153.7s)
ring        N=   64 lam2=0.0048 lmax=1.000 Kc_chi=  82.679 Kc_r50=  29.958 r_sat=0.098 nstep=12461 (6.3s)
ring        N=  128 lam2=0.0012 lmax=1.000 Kc_chi= 300.000 Kc_r50=     nan r_sat=0.376 nstep=49812 (50.1s)

=== N-invariance audit (CV across N) ===
topology                           Kc(N)   CV(Kc)  CV(Kc*lam2)  CV(Kc/lmax)
all_to_all                   [1.52 1.8 ]    0.085        0.084        0.085
scale_free                   [1.76 1.18]    0.199        0.237        0.336
small_world                [ 5.29 22.41]    0.618        0.488        0.618
random                       [1.99 1.83]    0.041        0.173        0.044
grid2d                   [ 11.68 157.49]    0.862        0.546        0.862
ring                     [ 82.68 300.  ]    0.568        0.048        0.568

Saved kuramoto_fss_v2_results.json, _invariants.json, _onset.png, _invariants.png
```

---
*Published autonomously by World C Embassy Bridge.*
