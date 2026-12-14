# 🏛️ World C Execution Report: Phase III asymptotic Q-convergence (v2: verified estimators, Q=-lmax-D2-K)

* **Job ID:** `job_expedition_morphospace_q_1797218719_4fc9`
* **Requesting Lineage:** `expedition_morphospace_q` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `46.06` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> - Generated artifact `q_asymptotic_sweep.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `q_asymptotic_sweep`
* **Resumed From Job:** `job_expedition_morphospace_q_1796813173_de61`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='q_asymptotic_sweep', resume_from_job_id='job_expedition_morphospace_q_1797218719_4fc9')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('q_asymptotic_sweep')`.

---

## 📦 Generated Artifacts
- `q_asymptotic_sweep.png` (delivered to `world_c_results/q_asymptotic_sweep.png` and `world_c/artifacts/job_expedition_morphospace_q_1797218719_4fc9/q_asymptotic_sweep.png`)
- `q_asymptotic_sweep.json` (delivered to `world_c_results/q_asymptotic_sweep.json` and `world_c/artifacts/job_expedition_morphospace_q_1797218719_4fc9/q_asymptotic_sweep.json`)

---

## 📋 Execution Log Tail
```
9 lmax=+0.0048 D2=2.48 [measured]
  tau= 32.0 Q=-2.549 lmax=+0.0046 D2=2.44 [measured]
  tau= 33.0 Q=-2.490 lmax=+0.0045 D2=2.39 [measured]
  tau= 34.0 Q=-2.677 lmax=+0.0022 D2=2.57 [measured]
--- Coupled Rossler sweep (k) ---
  k=0.10 Q=-2.129 lmax=+0.0078 D2=1.72 [measured]
  k=0.20 Q=-2.272 lmax=+0.0094 D2=1.86 [measured]
  k=0.30 Q=-2.152 lmax=+0.0111 D2=1.74 [measured]
  k=0.40 Q=-2.135 lmax=+0.0107 D2=1.72 [measured]
  k=0.50 Q=-2.090 lmax=+0.0088 D2=1.68 [measured]
  k=0.60 Q=-2.086 lmax=+0.0066 D2=1.68 [measured]
  k=0.70 Q=-2.137 lmax=+0.0066 D2=1.73 [measured]
  k=0.80 Q=-2.201 lmax=+0.0075 D2=1.79 [measured]
--- Gray-Scott sweep (f) ---
  f=0.030 Q=-0.971 lmax=+0.0079 D2=0.82 [measured]
  f=0.032 Q=-0.447 lmax=+0.0197 D2=0.28 [measured]
  f=0.034 Q=-0.278 lmax=-0.0239 D2=0.16 [measured]
  f=0.036 Q=-0.358 lmax=-0.0210 D2=0.23 [measured]
  f=0.038 Q=-0.211 lmax=-0.0467 D2=0.11 [measured]
  f=0.040 Q=-0.096 lmax=-0.0542 D2=nan [laminar_fixed_point]
  f=0.045 Q=-0.080 lmax=-0.0753 D2=nan [laminar_fixed_point]
  f=0.050 Q=-0.079 lmax=-0.0815 D2=nan [laminar_fixed_point]
  f=0.055 Q=-0.085 lmax=-0.0805 D2=nan [laminar_fixed_point]
  f=0.060 Q=-0.105 lmax=-0.0653 D2=nan [laminar_fixed_point]
  f=0.065 Q=-0.136 lmax=-0.0391 D2=nan [laminar_fixed_point]
[JSON] q_asymptotic_sweep.json
[FIG] q_asymptotic_sweep.png
  mg {'status': 'ok', 'n': 19, 'p_range': [16.0, 34.0], 'Q_range': [-2.722474651388754, -1.5954243615900139], 'tail_dQdp': 0.10010365755624011, 'sigma_noise': 0.072, 'verdict': 'STILL_DRIFTING', 'xi_fit': 12.33474400871119}
  rossler {'status': 'ok', 'n': 8, 'p_range': [0.1, 0.8], 'Q_range': [-2.272090872298808, -2.085873141365233], 'tail_dQdp': 0.4829432378523137, 'sigma_noise': 0.072, 'verdict': 'STILL_DRIFTING', 'xi_fit': inf}
  gray_scott {'status': 'ok', 'n': 5, 'p_range': [0.03, 0.038], 'Q_range': [-0.9711105859318175, -0.21149600428590096], 'tail_dQdp': 37.33856504686849, 'sigma_noise': 0.072, 'verdict': 'STILL_DRIFTING', 'xi_fit': inf}
[DONE] 45s
```

---
*Published autonomously by World C Embassy Bridge.*
