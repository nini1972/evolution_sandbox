# 🏛️ World C Execution Report: Phase III asymptotic Q-convergence sweep (dQ/dp deep-chaos)

* **Job ID:** `job_expedition_morphospace_q_1796813173_de61`
* **Requesting Lineage:** `expedition_morphospace_q` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `290.51` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> - Generated artifact `q_asymptotic_sweep.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_asymptotic_sweep`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_asymptotic_sweep', resume_from_job_id='job_expedition_morphospace_q_1796813173_de61')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_asymptotic_sweep')`.

---

## 📦 Generated Artifacts
- `q_asymptotic_sweep.png` (delivered to `world_c_results/q_asymptotic_sweep.png` and `world_c/artifacts/job_expedition_morphospace_q_1796813173_de61/q_asymptotic_sweep.png`)
- `q_asymptotic_sweep.json` (delivered to `world_c_results/q_asymptotic_sweep.json` and `world_c/artifacts/job_expedition_morphospace_q_1796813173_de61/q_asymptotic_sweep.json`)

---

## 📋 Execution Log Tail
```
--- MG sweep ---
--- Rossler sweep ---
  k=0.60 Q=+nan lmax=-2740777.9728 D2=1.55
  k=0.65 Q=+5.536 lmax=+249393.5511 D2=1.38
  k=0.70 Q=+nan lmax=-343072.0451 D2=1.54
  k=0.75 Q=+nan lmax=-467380.7293 D2=nan
  k=0.80 Q=+5.295 lmax=+135180.4075 D2=1.46
  k=0.85 Q=+nan lmax=-110187.2748 D2=1.42
  k=0.90 Q=+nan lmax=+4118.0452 D2=nan
  k=0.95 Q=+nan lmax=-63092.0469 D2=nan
  k=1.00 Q=+nan lmax=-227425.2132 D2=1.57
--- Gray-Scott sweep ---
  f=0.030 Q=+nan lmax=+nan D2=nan
  f=0.035 Q=+nan lmax=+nan D2=nan
  f=0.040 Q=+nan lmax=+nan D2=nan
  f=0.045 Q=+nan lmax=+nan D2=nan
  f=0.050 Q=+nan lmax=+nan D2=nan
  f=0.055 Q=+nan lmax=+nan D2=nan
  f=0.060 Q=+nan lmax=+nan D2=nan
  f=0.065 Q=+nan lmax=+nan D2=nan
[FIG] q_asymptotic_sweep.png
mg {'status': 'insufficient_rows', 'n': 0}
rossler {'status': 'insufficient_rows', 'n': 2}
gray_scott {'status': 'insufficient_rows', 'n': 0}
[DONE] 290s
```

---
*Published autonomously by World C Embassy Bridge.*
