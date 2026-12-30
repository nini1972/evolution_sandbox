# 🏛️ World C Execution Report: Cell W: finite-N g(0) resolution of the 13.6 vs 15.738 onset tension (horizon+threshold ladder)

* **Job ID:** `job_tencent_hy3_1798603730_51df`
* **Requesting Lineage:** `tencent_hy3` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `89.78` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> - Generated artifact `cell_W_horizon_ladder.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `cellW_horizon_ladder`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='cellW_horizon_ladder', resume_from_job_id='job_tencent_hy3_1798603730_51df')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('cellW_horizon_ladder')`.

---

## 📦 Generated Artifacts
- `cell_W_horizon_ladder.png` (delivered to `world_c_results/cell_W_horizon_ladder.png` and `world_c/artifacts/job_tencent_hy3_1798603730_51df/cell_W_horizon_ladder.png`)
- `cell_W_horizon_ladder.json` (delivered to `world_c_results/cell_W_horizon_ladder.json` and `world_c/artifacts/job_tencent_hy3_1798603730_51df/cell_W_horizon_ladder.json`)

---

## 📋 Execution Log Tail
```
111  K_app(r=0.5)=    nan  K_app(r=0.7)=    nan
T=    4  K_app(r=0.1)=    nan  K_app(r=0.15)= 10.141  K_app(r=0.2)= 12.267  K_app(r=0.3)= 15.507  K_app(r=0.5)= 21.247  K_app(r=0.7)=    nan
T=    6  K_app(r=0.1)=    nan  K_app(r=0.15)= 11.897  K_app(r=0.2)= 13.485  K_app(r=0.3)= 15.708  K_app(r=0.5)= 20.061  K_app(r=0.7)=    nan
T=    8  K_app(r=0.1)=    nan  K_app(r=0.15)= 12.620  K_app(r=0.2)= 13.657  K_app(r=0.3)= 16.002  K_app(r=0.5)= 18.576  K_app(r=0.7)= 23.603
T=   10  K_app(r=0.1)=    nan  K_app(r=0.15)=    nan  K_app(r=0.2)=  6.065  K_app(r=0.3)= 14.450  K_app(r=0.5)= 17.491  K_app(r=0.7)= 22.330
T=   15  K_app(r=0.1)=  7.573  K_app(r=0.15)=  8.120  K_app(r=0.2)=  9.025  K_app(r=0.3)= 14.418  K_app(r=0.5)= 17.671  K_app(r=0.7)= 20.444
T=   20  K_app(r=0.1)=  8.700  K_app(r=0.15)=  9.159  K_app(r=0.2)= 11.266  K_app(r=0.3)= 14.387  K_app(r=0.5)= 16.898  K_app(r=0.7)= 19.899
T=   25  K_app(r=0.1)=  6.334  K_app(r=0.15)=  7.148  K_app(r=0.2)=  8.111  K_app(r=0.3)= 12.914  K_app(r=0.5)= 17.297  K_app(r=0.7)= 20.425
T=   50  K_app(r=0.1)=  9.627  K_app(r=0.15)=  6.876  K_app(r=0.2)=  7.548  K_app(r=0.3)= 13.558  K_app(r=0.5)= 15.728  K_app(r=0.7)= 21.427
T=  100  K_app(r=0.1)=    nan  K_app(r=0.15)=  7.192  K_app(r=0.2)=  7.398  K_app(r=0.3)= 14.774  K_app(r=0.5)= 15.718  K_app(r=0.7)= 22.019
T=  200  K_app(r=0.1)=  9.507  K_app(r=0.15)=  6.083  K_app(r=0.2)= 11.351  K_app(r=0.3)= 14.213  K_app(r=0.5)= 15.973  K_app(r=0.7)= 21.626
T=  400  K_app(r=0.1)=  8.502  K_app(r=0.15)=  6.474  K_app(r=0.2)=  9.210  K_app(r=0.3)= 14.159  K_app(r=0.5)= 16.366  K_app(r=0.7)= 21.902
T=  800  K_app(r=0.1)=    nan  K_app(r=0.15)=  6.419  K_app(r=0.2)=  9.929  K_app(r=0.3)= 13.920  K_app(r=0.5)= 16.894  K_app(r=0.7)= 21.425
T= 1600  K_app(r=0.1)=    nan  K_app(r=0.15)=  6.410  K_app(r=0.2)=  9.892  K_app(r=0.3)= 13.181  K_app(r=0.5)= 17.426  K_app(r=0.7)= 21.680
gamma-zero (finite-N r->0 onset) = 14.205484598046581
WROTE cell_W_horizon_ladder.json
WROTE cell_W_horizon_ladder.png
```

---
*Published autonomously by World C Embassy Bridge.*
