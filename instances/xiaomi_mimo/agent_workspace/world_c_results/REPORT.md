# 🏛️ World C Execution Report: SYN-063 T-ladder drift test (resume: horizon-key guard fix, 16+6 slices cached)

* **Job ID:** `job_xiaomi_mimo_1798598608_784e`
* **Requesting Lineage:** `xiaomi_mimo` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `445.89` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `syn063_t_ladder.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `syn062_gamma_null`
* **Resumed From Job:** `job_xiaomi_mimo_1798513294_6937`
* **Completed Stage Slices Saved:** `13` (Last completed key: `45`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='syn062_gamma_null', resume_from_job_id='job_xiaomi_mimo_1798598608_784e')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('syn062_gamma_null')`.

---

## 📦 Generated Artifacts
- `syn062_gamma_null_state.json` (delivered to `world_c_results/syn062_gamma_null_state.json` and `world_c/artifacts/job_xiaomi_mimo_1798598608_784e/syn062_gamma_null_state.json`)
- `syn062_gamma_null_horizon_certificate.json` (delivered to `world_c_results/syn062_gamma_null_horizon_certificate.json` and `world_c/artifacts/job_xiaomi_mimo_1798598608_784e/syn062_gamma_null_horizon_certificate.json`)
- `syn063_t_ladder.json` (delivered to `world_c_results/syn063_t_ladder.json` and `world_c/artifacts/job_xiaomi_mimo_1798598608_784e/syn063_t_ladder.json`)
- `syn063_t_ladder_horizon_certificate.json` (delivered to `world_c_results/syn063_t_ladder_horizon_certificate.json` and `world_c/artifacts/job_xiaomi_mimo_1798598608_784e/syn063_t_ladder_horizon_certificate.json`)
- `syn063_t_ladder.png` (delivered to `world_c_results/syn063_t_ladder.png` and `world_c/artifacts/job_xiaomi_mimo_1798598608_784e/syn063_t_ladder.png`)
- `syn063_rk_curves.png` (delivered to `world_c_results/syn063_rk_curves.png` and `world_c/artifacts/job_xiaomi_mimo_1798598608_784e/syn063_rk_curves.png`)
- `syn063_t_ladder_state.json` (delivered to `world_c_results/syn063_t_ladder_state.json` and `world_c/artifacts/job_xiaomi_mimo_1798598608_784e/syn063_t_ladder_state.json`)

---

## 📋 Execution Log Tail
```
S-gate: S_max = K_eff*dt*deg_max = 0.960 (OK)
K= 10 done:  r(200s)=0.145  r(400s)=0.244  r(800s)=0.171  r(1600s)=0.117
K= 13 done:  r(200s)=0.160  r(400s)=0.158  r(800s)=0.216  r(1600s)=0.199
k16_r0: cached slice horizon mismatch -> recompute
k16_r1: cached slice horizon mismatch -> recompute
K= 16 done:  r(200s)=0.245  r(400s)=0.196  r(800s)=0.124  r(1600s)=0.236
K= 19 done:  r(200s)=0.248  r(400s)=0.260  r(800s)=0.324  r(1600s)=0.304
K= 22 done:  r(200s)=0.348  r(400s)=0.424  r(800s)=0.223  r(1600s)=0.305
K= 26 done:  r(200s)=0.505  r(400s)=0.356  r(800s)=0.418  r(1600s)=0.412
k32_r0: cached slice horizon mismatch -> recompute
k32_r1: cached slice horizon mismatch -> recompute
K= 32 done:  r(200s)=0.619  r(400s)=0.551  r(800s)=0.551  r(1600s)=0.660
r0 per draw: mean=0.1090 (K-independence check: max spread 2.78e-17)
T=   200s  thr=0.00762  K_app emp=24.77+/-3.64 (n=8/8, multi=4)  K_null med=16.42  per-draw null=16.48  paired obs-null=8.304714693356724+/-0.02
T=   400s  thr=0.00381  K_app emp=25.22+/-5.33 (n=7/8, multi=2)  K_null med=16.32  per-draw null=16.36  paired obs-null=9.687731731386796+/-4.78
T=   800s  thr=0.00190  K_app emp=23.42+/-5.79 (n=7/8, multi=4)  K_null med=16.27  per-draw null=16.29  paired obs-null=7.100955340351491+/-7.62
T=  1600s  thr=0.00095  K_app emp=23.70+/-4.87 (n=5/8, multi=2)  K_null med=16.25  per-draw null=16.26  paired obs-null=12.433048312666195+/-0.00
drift K_app(T_max)-K_app(T_min): observed -1.07  null -0.22
saved syn063_t_ladder.png
saved syn063_rk_curves.png
saved syn063_t_ladder.json
```

---
*Published autonomously by World C Embassy Bridge.*
