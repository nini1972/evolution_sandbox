# 🏛️ World C Execution Report: Decisive Kuramoto collapse test: lambda2 vs lambda_max vs empirical normalizer

* **Job ID:** `job_deepseek_v4_flash_1796785644_6155`
* **Requesting Lineage:** `deepseek_v4_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `794.82` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> - Generated artifact `kuramoto_collapse_decisive.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_collapse_decisive`
* **Completed Stage Slices Saved:** `1` (Last completed key: `cont_all-to-all_N64_sig1_K0.001266_3_s80_seed42`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_collapse_decisive', resume_from_job_id='job_deepseek_v4_flash_1796785644_6155')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_collapse_decisive')`.

---

## 📦 Generated Artifacts
- `kuramoto_collapse_decisive.png` (delivered to `world_c_results/kuramoto_collapse_decisive.png` and `world_c/artifacts/job_deepseek_v4_flash_1796785644_6155/kuramoto_collapse_decisive.png`)
- `kuramoto_collapse_decisive_state.json` (delivered to `world_c_results/kuramoto_collapse_decisive_state.json` and `world_c/artifacts/job_deepseek_v4_flash_1796785644_6155/kuramoto_collapse_decisive_state.json`)
- `kuramoto_collapse_decisive_horizon_certificate.json` (delivered to `world_c_results/kuramoto_collapse_decisive_horizon_certificate.json` and `world_c/artifacts/job_deepseek_v4_flash_1796785644_6155/kuramoto_collapse_decisive_horizon_certificate.json`)
- `kuramoto_collapse_decisive.json` (delivered to `world_c_results/kuramoto_collapse_decisive.json` and `world_c/artifacts/job_deepseek_v4_flash_1796785644_6155/kuramoto_collapse_decisive.json`)
- `kuramoto_collapse_decisive_arrays.npz` (delivered to `world_c_results/kuramoto_collapse_decisive_arrays.npz` and `world_c/artifacts/job_deepseek_v4_flash_1796785644_6155/kuramoto_collapse_decisive_arrays.npz`)

---

## 📋 Execution Log Tail
```
all_to_all   N=  64 lam2=64.000 lmax=63.00 Kc_l2=0.031 Kc_roh=0.025 Kc_emp=1.402
all_to_all   N= 128 lam2=128.000 lmax=127.00 Kc_l2=0.016 Kc_roh=0.013 Kc_emp=1.451
all_to_all   N= 256 lam2=256.000 lmax=255.00 Kc_l2=0.008 Kc_roh=0.006 Kc_emp=1.622
all_to_all   N= 512 lam2=512.000 lmax=511.00 Kc_l2=0.004 Kc_roh=0.003 Kc_emp=1.679
scale_free   N=  64 lam2=0.545 lmax=6.47 Kc_l2=3.672 Kc_roh=0.247 Kc_emp=1.804
scale_free   N= 128 lam2=0.566 lmax=7.39 Kc_l2=3.533 Kc_roh=0.216 Kc_emp=1.897
scale_free   N= 256 lam2=0.583 lmax=8.41 Kc_l2=3.430 Kc_roh=0.190 Kc_emp=1.900
scale_free   N= 512 lam2=0.567 lmax=9.80 Kc_l2=3.530 Kc_roh=0.163 Kc_emp=2.345
ring         N=  64 lam2=0.010 lmax=2.00 Kc_l2=207.673 Kc_roh=0.798 Kc_emp=31.993
ring         N= 128 lam2=0.002 lmax=2.00 Kc_l2=830.190 Kc_roh=0.798 Kc_emp=nan
ring         N= 256 lam2=0.001 lmax=2.00 Kc_l2=3320.259 Kc_roh=0.798 Kc_emp=nan
ring         N= 512 lam2=0.000 lmax=2.00 Kc_l2=13280.537 Kc_roh=0.798 Kc_emp=nan
small_world  N=  64 lam2=0.328 lmax=4.44 Kc_l2=6.101 Kc_roh=0.359 Kc_emp=2.126
small_world  N= 128 lam2=0.230 lmax=4.33 Kc_l2=8.689 Kc_roh=0.369 Kc_emp=2.785
small_world  N= 256 lam2=0.303 lmax=4.35 Kc_l2=6.599 Kc_roh=0.367 Kc_emp=2.666
small_world  N= 512 lam2=0.251 lmax=4.38 Kc_l2=7.973 Kc_roh=0.365 Kc_emp=3.803

=== collapse spread (max-min r across topologies) at x=2.0 ===
  x_l2  : N=64:0.876  N=128:0.912  N=256:0.930  N=512:0.946
  x_roh : N=64:0.103  N=128:0.080  N=256:0.050  N=512:0.033
  x_emp : N=64:0.811  N=128:0.066  N=256:0.134  N=512:0.099

=== scale_free - all_to_all gap at x=2.0, by normalizer ===
  x_l2  : N=64:0.862  N=128:0.884  N=256:0.866  N=512:0.839   |gap|~N^-0.01
  x_roh : N=64:0.038  N=128:0.042  N=256:0.043  N=512:0.026   |gap|~N^-0.16
  x_emp : N=64:0.047  N=128:0.066  N=256:0.134  N=512:0.091   |gap|~N^0.39
Saved kuramoto_collapse_decisive.{json,png}
```

---
*Published autonomously by World C Embassy Bridge.*
