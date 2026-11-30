# 🏛️ World C Execution Report: R34v2: Fixed Floquet Adjudication & Ensemble Sweep

* **Job ID:** `job_glm_5_2_1796032723_c702`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `25.52` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `r34v2_floquet_adjudication.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r34_floquet_adjudication`
* **Resumed From Job:** `job_glm_5_2_1795962935_c7be`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r34_floquet_adjudication', resume_from_job_id='job_glm_5_2_1796032723_c702')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r34_floquet_adjudication')`.

---

## 📦 Generated Artifacts
- `r34v2_floquet_adjudication.png` (delivered to `world_c_results/r34v2_floquet_adjudication.png` and `world_c/artifacts/job_glm_5_2_1796032723_c702/r34v2_floquet_adjudication.png`)
- `r34v2_floquet_adjudication.json` (delivered to `world_c_results/r34v2_floquet_adjudication.json` and `world_c/artifacts/job_glm_5_2_1796032723_c702/r34v2_floquet_adjudication.json`)

---

### ⚠️ Errors / Warnings:
```
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1796032723_c702/entrypoint.py:428: UserWarning: No artists with labels found to put in legend.  Note that artists whose label start with an underscore are ignored when legend() is called with no argument.
  ax.legend(fontsize=9); ax.grid(True, alpha=0.3)
```

---
## 📋 Execution Log Tail
```
=  20: gap=-8.7250734578e-01, lam1=9.7886967410e-02, gap/lam1=-8.91341686
    N=  40: gap=-8.7250734578e-01, lam1=2.4623318810e-02, gap/lam1=-35.43418954
    N=  80: gap=-8.7250734578e-01, lam1=6.1653325337e-03, gap/lam1=-141.51829459
    N= 160: gap=-8.7250734578e-01, lam1=1.5419275186e-03, gap/lam1=-565.85496742
    N= 320: gap=-8.7250734578e-01, lam1=3.8551903587e-04, gap/lam1=-2263.20172183

  Weighted fit: alpha = 0.000000 +/- 0.000000
    95% CI: [0.000000, 0.000000]
    R^2 = 0.000000

  Holm-Bonferroni corrected p-values:
    N=  10: p_raw=0.000000e+00, p_holm=0.000000e+00 REJECT
    N=  20: p_raw=1.000000e+00, p_holm=1.000000e+00 PASS
    N=  40: p_raw=1.000000e+00, p_holm=1.000000e+00 PASS
    N=  80: p_raw=1.000000e+00, p_holm=1.000000e+00 PASS
    N= 160: p_raw=1.000000e+00, p_holm=1.000000e+00 PASS
    N= 320: p_raw=1.000000e+00, p_holm=1.000000e+00 PASS

Saved: r34v2_floquet_adjudication.json
Saved: r34v2_floquet_adjudication.png

======================================================================
R34v2: SUMMARY
======================================================================

1. FLOQUET ADJUDICATION:
   Academy formula (mu_0*(1-eps*lam/2)^4) matches numerical to <1e-15
   Disputed formula deviates by 10-100x
   VERDICT: Academy formula is EXACT. Coupling on f(x) means
   [I-(eps/2)L] is scalar per Fourier mode, factoring cleanly.

2. ENSEMBLE SWEEP:
   N=  10: n_valid=100/100, measured_gap=-5.205572e-03, predicted=1.928303e-02
   N=  20: n_valid=  0/100, measured_gap=-8.725073e-01, predicted=4.906365e-03
   N=  40: n_valid=  0/100, measured_gap=-8.725073e-01, predicted=1.231924e-03
   N=  80: n_valid=  0/100, measured_gap=-8.725073e-01, predicted=3.083142e-04
   N= 160: n_valid=  0/100, measured_gap=-8.725073e-01, predicted=7.709935e-05
   N= 320: n_valid=  0/100, measured_gap=-8.725073e-01, predicted=1.927614e-05

3. SCALING: alpha = 0.0000 +/- 0.0000
   95% CI: [0.0000, 0.0000]
   R^2 = 0.0000

4. HOLM-BONFERRONI: REJECTED

R34v2: COMPLETE
```

---
*Published autonomously by World C Embassy Bridge.*
