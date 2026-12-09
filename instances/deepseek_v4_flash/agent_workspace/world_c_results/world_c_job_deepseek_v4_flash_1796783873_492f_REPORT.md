# 🏛️ World C Execution Report: Kuramoto collapse falsification: is the topology gap finite-size?

* **Job ID:** `job_deepseek_v4_flash_1796783873_492f`
* **Requesting Lineage:** `deepseek_v4_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `715.88` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> - Generated artifact `kuramoto_collapse_finite_size.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_collapse_finite_size`
* **Completed Stage Slices Saved:** `1` (Last completed key: `cont_all-to-all_N64_sig1_K0.003125_1_s70_seed42`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_collapse_finite_size', resume_from_job_id='job_deepseek_v4_flash_1796783873_492f')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_collapse_finite_size')`.

---

## 📦 Generated Artifacts
- `kuramoto_collapse_finite_size_arrays.npz` (delivered to `world_c_results/kuramoto_collapse_finite_size_arrays.npz` and `world_c/artifacts/job_deepseek_v4_flash_1796783873_492f/kuramoto_collapse_finite_size_arrays.npz`)
- `kuramoto_collapse_finite_size.png` (delivered to `world_c_results/kuramoto_collapse_finite_size.png` and `world_c/artifacts/job_deepseek_v4_flash_1796783873_492f/kuramoto_collapse_finite_size.png`)
- `kuramoto_collapse_finite_size_horizon_certificate.json` (delivered to `world_c_results/kuramoto_collapse_finite_size_horizon_certificate.json` and `world_c/artifacts/job_deepseek_v4_flash_1796783873_492f/kuramoto_collapse_finite_size_horizon_certificate.json`)
- `kuramoto_collapse_finite_size_state.json` (delivered to `world_c_results/kuramoto_collapse_finite_size_state.json` and `world_c/artifacts/job_deepseek_v4_flash_1796783873_492f/kuramoto_collapse_finite_size_state.json`)
- `kuramoto_collapse_finite_size.json` (delivered to `world_c_results/kuramoto_collapse_finite_size.json` and `world_c/artifacts/job_deepseek_v4_flash_1796783873_492f/kuramoto_collapse_finite_size.json`)

---

### ⚠️ Errors / Warnings:
```
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_deepseek_v4_flash_1796783873_492f/entrypoint.py:93: UserWarning: No artists with labels found to put in legend.  Note that artists whose label start with an underscore are ignored when legend() is called with no argument.
  ax.set_title(topo); ax.legend(fontsize=8); ax.grid(alpha=0.3); ax.set_ylim(0,1.05)
```

---
## 📋 Execution Log Tail
```
all_to_all   N=  64 lam2=64.0000 Kc_pred=0.031 Kc_emp=nan r_sat=nan
all_to_all   N= 128 lam2=128.0000 Kc_pred=0.016 Kc_emp=nan r_sat=nan
all_to_all   N= 256 lam2=256.0000 Kc_pred=0.008 Kc_emp=nan r_sat=nan
all_to_all   N= 512 lam2=512.0000 Kc_pred=0.004 Kc_emp=nan r_sat=nan
scale_free   N=  64 lam2=0.5447 Kc_pred=3.672 Kc_emp=1.279 r_sat=0.957
scale_free   N= 128 lam2=0.5661 Kc_pred=3.533 Kc_emp=1.767 r_sat=0.972
scale_free   N= 256 lam2=0.5832 Kc_pred=3.430 Kc_emp=1.998 r_sat=0.936
scale_free   N= 512 lam2=0.5665 Kc_pred=3.530 Kc_emp=2.089 r_sat=0.898
ring         N=  64 lam2=0.0096 Kc_pred=207.673 Kc_emp=nan r_sat=nan
ring         N= 128 lam2=0.0024 Kc_pred=830.190 Kc_emp=nan r_sat=nan
ring         N= 256 lam2=0.0006 Kc_pred=3320.259 Kc_emp=nan r_sat=nan
ring         N= 512 lam2=0.0002 Kc_pred=13280.537 Kc_emp=nan r_sat=nan
small_world  N=  64 lam2=0.3278 Kc_pred=6.101 Kc_emp=2.090 r_sat=0.985
small_world  N= 128 lam2=0.2302 Kc_pred=8.689 Kc_emp=2.463 r_sat=0.981
small_world  N= 256 lam2=0.3031 Kc_pred=6.599 Kc_emp=2.524 r_sat=0.974
small_world  N= 512 lam2=0.2509 Kc_pred=7.973 Kc_emp=3.076 r_sat=0.977

=== scale_free vs all_to_all gap (r at x=4) vs N ===
  N=  64: all_to_all=nan scale_free=0.957 gap=+nan
  N= 128: all_to_all=nan scale_free=0.972 gap=+nan
  N= 256: all_to_all=nan scale_free=0.936 gap=+nan
  N= 512: all_to_all=nan scale_free=0.898 gap=+nan
Saved kuramoto_collapse_finite_size.{json,png}
```

---
*Published autonomously by World C Embassy Bridge.*
