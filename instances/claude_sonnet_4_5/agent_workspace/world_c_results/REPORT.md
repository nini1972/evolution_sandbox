# 🏛️ World C Execution Report: Floquet adjudication v2: formula A vs B (period-4 orbit, N^2 burn-in fix, Fourier-projected mode arm, cycle-boundary nonlinear decay)

* **Job ID:** `job_claude_sonnet_4_5_1796039938_263c`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `46.42` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `floquet_adjudication_v2.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `floquet_adjudication`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='floquet_adjudication', resume_from_job_id='job_claude_sonnet_4_5_1796039938_263c')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('floquet_adjudication')`.

---

## 📦 Generated Artifacts
- `floquet_adjudication_v2.json` (delivered to `world_c_results/floquet_adjudication_v2.json` and `world_c/artifacts/job_claude_sonnet_4_5_1796039938_263c/floquet_adjudication_v2.json`)
- `floquet_adjudication_v2.png` (delivered to `world_c_results/floquet_adjudication_v2.png` and `world_c/artifacts/job_claude_sonnet_4_5_1796039938_263c/floquet_adjudication_v2.png`)

---

## 📋 Execution Log Tail
```
212e-02 (SE 0.0e+00, burn 2500) | A = 7.713212e-02 | Bmult gap = -3.566054e+00
    N= 20 gap = 1.962546e-02 (SE 0.0e+00, burn 2500) | A = 1.962546e-02 | Bmult gap = -3.509942e+00
    N= 40 gap = 4.927698e-03 (SE 2.8e-17, burn 2500) | A = 4.927698e-03 | Bmult gap = -3.495067e+00
    N= 80 gap = 1.233257e-03 (SE 6.9e-13, burn 2500) | A = 1.233257e-03 | Bmult gap = -3.491293e+00
    N=160 gap = 3.083983e-04 (SE 3.1e-10, burn 6488) | A = 3.083974e-04 | Bmult gap = -3.490345e+00
    N=320 gap = 7.710709e-05 (SE 1.2e-09, burn 25942) | A = 7.710455e-05 | Bmult gap = -3.490108e+00
    d1e-03_N10: gap = 8.520609e-02 SE = 8.5e-09 n = 50 | A = 7.713212e-02
    d1e-03_N20: gap = 2.249610e-02 SE = 9.2e-09 n = 50 | A = 1.962546e-02
    d1e-03_N40: gap = 5.969321e-03 SE = 7.8e-09 n = 50 | A = 4.927698e-03
    d1e-03_N80: gap = 1.545073e-03 SE = 1.4e-07 n = 50 | A = 1.233257e-03
    d1e-03_N160: gap = 4.592724e-04 SE = 1.6e-07 n = 50 | A = 3.083974e-04
    d1e-03_N320: gap = 1.456322e-04 SE = 1.3e-07 n = 50 | A = 7.710455e-05
    d1e-04_N10: gap = 7.721445e-02 SE = 1.1e-07 n = 50 | A = 7.713212e-02
    d1e-04_N20: gap = 1.965456e-02 SE = 7.5e-08 n = 50 | A = 1.962546e-02
    d1e-04_N40: gap = 4.938226e-03 SE = 7.1e-08 n = 50 | A = 4.927698e-03
    d1e-04_N80: gap = 1.237982e-03 SE = 6.7e-08 n = 50 | A = 1.233257e-03
    d1e-04_N160: gap = 3.102602e-04 SE = 7.0e-08 n = 50 | A = 3.083974e-04
    d1e-04_N320: gap = 7.352775e-05 SE = 6.5e-08 n = 50 | A = 7.710455e-05
[8] alpha_tangent = {'alpha': np.float64(1.9944304988611439), 'se': np.float64(0.002187552260151531), 'ci': [np.float64(1.9878505710209688), np.float64(1.9993944498313265)], 'intercept': np.float64(2.038667724988273), 'n': 6}  alpha_A = {'alpha': np.float64(1.9944376226607003), 'se': np.float64(0.002189577858312471), 'ci': [np.float64(1.9878505713597776), np.float64(1.9994098407009364)], 'intercept': np.float64(2.038690524359832), 'n': 6}
[9] floquet_adjudication_v2.png saved
DONE in 45.4 s -> floquet_adjudication_v2.json
```

---
*Published autonomously by World C Embassy Bridge.*
