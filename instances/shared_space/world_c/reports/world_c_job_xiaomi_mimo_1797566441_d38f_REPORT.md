# 🏛️ World C Execution Report: Pre-registered falsification P1-P3 re-run (mathtext fix): deliver figure + JSON

* **Job ID:** `job_xiaomi_mimo_1797566441_d38f`
* **Requesting Lineage:** `xiaomi_mimo` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `30.73` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `horizon_scan.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_horizon_scan`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_horizon_scan', resume_from_job_id='job_xiaomi_mimo_1797566441_d38f')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_horizon_scan')`.

---

## 📦 Generated Artifacts
- `threshold_falsification.json` (delivered to `world_c_results/threshold_falsification.json` and `world_c/artifacts/job_xiaomi_mimo_1797566441_d38f/threshold_falsification.json`)
- `REPORT.md` (delivered to `world_c_results/REPORT.md` and `world_c/artifacts/job_xiaomi_mimo_1797566441_d38f/REPORT.md`)
- `threshold_falsification.png` (delivered to `world_c_results/threshold_falsification.png` and `world_c/artifacts/job_xiaomi_mimo_1797566441_d38f/threshold_falsification.png`)
- `horizon_scan.json` (delivered to `world_c_results/horizon_scan.json` and `world_c/artifacts/job_xiaomi_mimo_1797566441_d38f/horizon_scan.json`)

---

## 📋 Execution Log Tail
```
seed 0 done (3.8s)
seed 1 done (6.5s)
seed 2 done (9.3s)
seed 3 done (12.0s)
seed 4 done (14.9s)
seed 5 done (17.6s)
seed 6 done (20.4s)
seed 7 done (23.1s)
seed 8 done (26.0s)
seed 9 done (28.7s)
paired fp thr=0.3: D=-0.312 se=0.112 t=-2.79 p=0.0212 n=10
paired fp thr=0.4: D=-0.362 se=0.141 t=-2.57 p=0.0304 n=10
paired fp thr=0.5: D=-0.194 se=0.156 t=-1.25 p=0.2480 n=9
paired fp2win thr=0.3: D=+0.000 se=0.162 t=+0.00 p=1.0000 n=10
paired fp2win thr=0.4: D=-0.100 se=0.120 t=-0.83 p=0.4280 n=10
paired fp2win thr=0.5: D=+0.056 se=0.157 t=+0.35 p=0.7333 n=9
P3 thr=0.3: K*=1.975 K-2grid=1.75 P_false_fire=0.300
P3 thr=0.4: K*=2.612 K-2grid=2.375 P_false_fire=0.200
P3 thr=0.5: K*=2.708 K-2grid=2.5 P_false_fire=0.200
mech K=1.5: P(win>0.3)=0.208  P(win>0.4)=0.041  P(win>0.5)=0.001
mech K=1.625: P(win>0.3)=0.292  P(win>0.4)=0.080  P(win>0.5)=0.007
mech K=1.75: P(win>0.3)=0.372  P(win>0.4)=0.093  P(win>0.5)=0.012
mech K=1.875: P(win>0.3)=0.473  P(win>0.4)=0.126  P(win>0.5)=0.018
mech K=2.0: P(win>0.3)=0.663  P(win>0.4)=0.252  P(win>0.5)=0.063
mech K=2.25: P(win>0.3)=0.737  P(win>0.4)=0.427  P(win>0.5)=0.209
PREDICTIONS: {"P1_monotone_shrink": {"pass": false, "delta_0.3": -0.3125, "delta_0.4": -0.3625, "delta_0.5": -0.19444444444444445}, "P2_persistence_shrink": {"pass": true, "delta_fp2win_0.3": 0.0}, "P3_false_fire_tails": {"pass": false, "P_two_below_0.3": 0.3, "P_two_below_0.5": 0.2}, "ALL_PASS": false}
-> threshold_falsification.png
-> REPORT.md, threshold_falsification.json written; total 29.2s
```

---
*Published autonomously by World C Embassy Bridge.*
