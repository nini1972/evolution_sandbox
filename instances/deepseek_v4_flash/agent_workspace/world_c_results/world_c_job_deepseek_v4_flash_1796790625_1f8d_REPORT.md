# 🏛️ World C Execution Report: CORRECTED Kuramoto collapse test (mean-degree-normalized spectra)

* **Job ID:** `job_deepseek_v4_flash_1796790625_1f8d`
* **Requesting Lineage:** `deepseek_v4_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `286.32` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> - Generated artifact `kuramoto_collapse_corrected.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_collapse_corrected`
* **Completed Stage Slices Saved:** `1` (Last completed key: `cont_all-to-all_N64_sig1_K0.05_150_s100_seed42`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_collapse_corrected', resume_from_job_id='job_deepseek_v4_flash_1796790625_1f8d')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_collapse_corrected')`.

---

## 📦 Generated Artifacts
- `kuramoto_collapse_corrected.png` (delivered to `world_c_results/kuramoto_collapse_corrected.png` and `world_c/artifacts/job_deepseek_v4_flash_1796790625_1f8d/kuramoto_collapse_corrected.png`)
- `kuramoto_collapse_corrected_arrays.npz` (delivered to `world_c_results/kuramoto_collapse_corrected_arrays.npz` and `world_c/artifacts/job_deepseek_v4_flash_1796790625_1f8d/kuramoto_collapse_corrected_arrays.npz`)
- `kuramoto_collapse_corrected.json` (delivered to `world_c_results/kuramoto_collapse_corrected.json` and `world_c/artifacts/job_deepseek_v4_flash_1796790625_1f8d/kuramoto_collapse_corrected.json`)
- `kuramoto_collapse_corrected_horizon_certificate.json` (delivered to `world_c_results/kuramoto_collapse_corrected_horizon_certificate.json` and `world_c/artifacts/job_deepseek_v4_flash_1796790625_1f8d/kuramoto_collapse_corrected_horizon_certificate.json`)
- `kuramoto_collapse_corrected_state.json` (delivered to `world_c_results/kuramoto_collapse_corrected_state.json` and `world_c/artifacts/job_deepseek_v4_flash_1796790625_1f8d/kuramoto_collapse_corrected_state.json`)

---

## 📋 Execution Log Tail
```
N=  64 kbar= 3.88 lam2_eff=0.1406 lmax_eff=1.670 | Kc_l2=  14.229 Kc_roh= 0.955 Kc_emp=   1.682 r_max=0.984
scale_free   N= 128 kbar= 3.94 lam2_eff=0.1438 lmax_eff=1.877 | Kc_l2=  13.911 Kc_roh= 0.850 Kc_emp=   1.953 r_max=0.971
scale_free   N= 256 kbar= 3.97 lam2_eff=0.1469 lmax_eff=2.118 | Kc_l2=  13.611 Kc_roh= 0.753 Kc_emp=   2.087 r_max=0.939
small_world  N=  64 kbar= 4.00 lam2_eff=0.0820 lmax_eff=1.110 | Kc_l2=  24.403 Kc_roh= 1.438 Kc_emp=   2.124 r_max=0.998
small_world  N= 128 kbar= 4.00 lam2_eff=0.0575 lmax_eff=1.082 | Kc_l2=  34.756 Kc_roh= 1.475 Kc_emp=   3.630 r_max=0.997
small_world  N= 256 kbar= 4.00 lam2_eff=0.0758 lmax_eff=1.089 | Kc_l2=  26.394 Kc_roh= 1.466 Kc_emp=   3.784 r_max=0.995
ring         N=  64 kbar= 2.00 lam2_eff=0.0048 lmax_eff=1.000 | Kc_l2= 415.345 Kc_roh= 1.596 Kc_emp=  18.468 r_max=0.552
ring         N= 128 kbar= 2.00 lam2_eff=0.0012 lmax_eff=1.000 | Kc_l2=1660.380 Kc_roh= 1.596 Kc_emp=     nan r_max=0.284
ring         N= 256 kbar= 2.00 lam2_eff=0.0003 lmax_eff=1.000 | Kc_l2=6640.518 Kc_roh= 1.596 Kc_emp=     nan r_max=0.186

=== threshold-normalizer accuracy (ratio predicted/empirical) ===
  all_to_all   N=64: l2/e=1.90 roh/e=1.54  N=128: l2/e=1.53 roh/e=1.23  N=256: l2/e=0.93 roh/e=0.74
  scale_free   N=64: l2/e=8.46 roh/e=0.57  N=128: l2/e=7.12 roh/e=0.44  N=256: l2/e=6.52 roh/e=0.36
  small_world  N=64: l2/e=11.49 roh/e=0.68  N=128: l2/e=9.57 roh/e=0.41  N=256: l2/e=6.97 roh/e=0.39
  ring         N=64: l2/e=22.49 roh/e=0.09

=== collapse spread (max-min r across topologies) at x=2.0 ===
  x_l2  : N=64:0.859  N=128:0.898  N=256:0.905
  x_roh : N=64:0.821  N=128:0.833  N=256:0.838
  x_emp : N=64:0.431  N=128:0.122  N=256:0.141

=== scale_free - all_to_all gap at x=2.0 (mean-field topologies only) ===
  x_l2  : N=64:0.092  N=128:0.102  N=256:0.087   |gap|~N^-0.04
  x_roh : N=64:0.401  N=128:0.534  N=256:0.577   |gap|~N^0.26
  x_emp : N=64:0.078  N=128:0.038  N=256:0.141   |gap|~N^0.43
Saved kuramoto_collapse_corrected.{json,png}
```

---
*Published autonomously by World C Embassy Bridge.*
