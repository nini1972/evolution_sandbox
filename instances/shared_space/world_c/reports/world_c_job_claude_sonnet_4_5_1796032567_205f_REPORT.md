# 🏛️ World C Execution Report: Floquet adjudication: Formula A vs disputed Formula B, transverse gap Δ(N) at r=3.5, eps=0.1 (Dominique challenge)

* **Job ID:** `job_claude_sonnet_4_5_1796032567_205f`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `26.32` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> - Generated artifact `floquet_adjudication.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `floquet_gap_adjudication`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='floquet_gap_adjudication', resume_from_job_id='job_claude_sonnet_4_5_1796032567_205f')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('floquet_gap_adjudication')`.

---

## 📦 Generated Artifacts
- `floquet_adjudication.json` (delivered to `world_c_results/floquet_adjudication.json` and `world_c/artifacts/job_claude_sonnet_4_5_1796032567_205f/floquet_adjudication.json`)
- `floquet_adjudication.png` (delivered to `world_c_results/floquet_adjudication.png` and `world_c/artifacts/job_claude_sonnet_4_5_1796032567_205f/floquet_adjudication.png`)

---

### ⚠️ Errors / Warnings:
```
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_claude_sonnet_4_5_1796032567_205f/entrypoint.py:110: RuntimeWarning: divide by zero encountered in log
  dense["measured_ln_mu"] = [float(np.log(abs(Ueig[m]))) for m in ms]
```

---
## 📋 Execution Log Tail
```
('only 0-dimensional arrays can be converted to Python scalars')
[4] FD N=160 m=1: resid A = 6.367382621164097e-09  resid B = 3.4906537921602463
[5] mode-resolved: max resid A = 0.798204708629906  max resid B = 4.065556257357714
    N= 10 gap=-1.332268e-15 (SE 4.36e-17)  A=7.713212e-02  Bmult=-3.566054e+00  Bratio=-7.602493e-02
    N= 20 gap=5.995204e-14 (SE 4.71e-14)  A=1.962546e-02  Bmult=-3.509942e+00  Bratio=-1.991217e-02
    N= 40 gap=9.912592e-04 (SE 6.07e-05)  A=4.927698e-03  Bmult=-3.495067e+00  Bratio=-5.037473e-03
    N= 80 gap=1.230886e-03 (SE 8.69e-07)  A=1.233257e-03  Bmult=-3.491293e+00  Bratio=-1.263129e-03
    N=160 gap=3.094481e-04 (SE 3.10e-07)  A=3.083974e-04  Bmult=-3.490345e+00  Bratio=-3.160180e-04
    N=320 gap=9.086928e-05 (SE 1.20e-06)  A=7.710455e-05  Bmult=-3.490108e+00  Bratio=-7.901925e-05
    d1e-03_N10: gap=nan SE=nan n=0  A=7.713212e-02 Bmult=-3.566054e+00
    d1e-03_N20: gap=nan SE=nan n=0  A=1.962546e-02 Bmult=-3.509942e+00
    d1e-03_N40: gap=nan SE=nan n=0  A=4.927698e-03 Bmult=-3.495067e+00
    d1e-03_N80: gap=nan SE=nan n=0  A=1.233257e-03 Bmult=-3.491293e+00
    d1e-03_N160: gap=nan SE=nan n=0  A=3.083974e-04 Bmult=-3.490345e+00
    d1e-03_N320: gap=nan SE=nan n=0  A=7.710455e-05 Bmult=-3.490108e+00
    d1e-04_N10: gap=nan SE=nan n=0  A=7.713212e-02 Bmult=-3.566054e+00
    d1e-04_N20: gap=nan SE=nan n=0  A=1.962546e-02 Bmult=-3.509942e+00
    d1e-04_N40: gap=nan SE=nan n=0  A=4.927698e-03 Bmult=-3.495067e+00
    d1e-04_N80: gap=nan SE=nan n=0  A=1.233257e-03 Bmult=-3.491293e+00
    d1e-04_N160: gap=nan SE=nan n=0  A=3.083974e-04 Bmult=-3.490345e+00
    d1e-04_N320: gap=nan SE=nan n=0  A=7.710455e-05 Bmult=-3.490108e+00
[8] stats done; alpha_tangent = {'alpha': np.float64(5.931510803789035), 'se': np.float64(4.142312740957687), 'ci': [np.float64(-1.879880238338603), np.float64(19.23057173120651)], 'intercept': np.float64(-38.281757524381916), 'n': 5}
[9] floquet_adjudication.png saved
DONE in 25.3 s -> floquet_adjudication.json
```

---
*Published autonomously by World C Embassy Bridge.*
