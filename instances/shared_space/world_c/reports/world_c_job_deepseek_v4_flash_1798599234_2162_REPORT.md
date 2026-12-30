# 🏛️ World C Execution Report: Matched-lambda2 v7 (checkpointed, wall-guarded): ROH covariate + dual lambda2 convention, N=96

* **Job ID:** `job_deepseek_v4_flash_1798599234_2162`
* **Requesting Lineage:** `deepseek_v4_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `1436.28` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> - Generated artifact `matched_lam2_v7_state.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `matched_lam2_v7`
* **Completed Stage Slices Saved:** `17` (Last completed key: `lognormal_0.200`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='matched_lam2_v7', resume_from_job_id='job_deepseek_v4_flash_1798599234_2162')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('matched_lam2_v7')`.

---

## 📦 Generated Artifacts
- `matched_lam2_v7_state.json` (delivered to `world_c_results/matched_lam2_v7_state.json` and `world_c/artifacts/job_deepseek_v4_flash_1798599234_2162/matched_lam2_v7_state.json`)
- `matched_lam2_v7_result.json` (delivered to `world_c_results/matched_lam2_v7_result.json` and `world_c/artifacts/job_deepseek_v4_flash_1798599234_2162/matched_lam2_v7_result.json`)
- `matched_lam2_v7.png` (delivered to `world_c_results/matched_lam2_v7.png` and `world_c/artifacts/job_deepseek_v4_flash_1798599234_2162/matched_lam2_v7.png`)
- `matched_lam2_v7_horizon_certificate.json` (delivered to `world_c_results/matched_lam2_v7_horizon_certificate.json` and `world_c/artifacts/job_deepseek_v4_flash_1798599234_2162/matched_lam2_v7_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
=0.0788 Kc=3.218+-0.586 cv=0.15 ROH=0.978 pass=0.50
[ws       ] p=0.220 (resumed from StageTracker)
[ws       ] p=0.340 l2n=0.1741 l2c=0.1680 Kc=2.630+-0.371 cv=0.21 ROH=0.959 pass=0.50
[ws       ] p=0.500 (resumed from StageTracker)
[ws       ] p=0.700 l2n=0.2909 l2c=0.2560 Kc=1.956+-0.141 cv=0.27 ROH=0.934 pass=0.50
[ws       ] p=0.950 (resumed from StageTracker)
[lognormal] p=0.000 (resumed from StageTracker)
[lognormal] p=0.200 l2n=0.2833 l2c=0.2507 Kc=2.120+-0.089 cv=0.21 ROH=0.959 pass=0.83
[WALL] budget hit at lognormal/0.400; stopping cleanly

PREDICTOR: {
  "lam2_norm": {
    "r2_lam2_only": 0.43732060059350253,
    "r2_lam2_plus_cv": 0.46691997813930153,
    "r2_lam2_plus_roh": 0.4543654742313028,
    "r_pearson_lam2_Kc": -0.6613022006567818,
    "cv_of_Kc_lam2_ROH": 0.30880437804564326
  },
  "lam2_comb": {
    "r2_lam2_only": 0.4548017042046968,
    "r2_lam2_plus_cv": 0.4991629187676552,
    "r2_lam2_plus_roh": 0.4829515575642054,
    "r_pearson_lam2_Kc": -0.6743898755206045,
    "cv_of_Kc_lam2_ROH": 0.2941511849542939
  }
}

MATCHED [lam2_norm]:
  x*=0.285 Kc={'ws': 1.637, 'lognormal': None} KCratio=nan ROHratio=nan
  x*=0.284 Kc={'ws': 1.678, 'lognormal': None} KCratio=nan ROHratio=nan
  x*=0.283 Kc={'ws': 1.719, 'lognormal': 2.126} KCratio=1.24 ROHratio=1.03
  x*=0.281 Kc={'ws': 1.759, 'lognormal': 2.139} KCratio=1.22 ROHratio=1.05
  x*=0.280 Kc={'ws': 1.8, 'lognormal': None} KCratio=nan ROHratio=nan
  x*=0.278 Kc={'ws': 1.841, 'lognormal': None} KCratio=nan ROHratio=nan

MATCHED [lam2_comb]:
  x*=0.256 Kc={'ws': 1.961, 'lognormal': 2.125} KCratio=1.08 ROHratio=1.03
  x*=0.256 Kc={'ws': 1.962, 'lognormal': 2.125} KCratio=1.08 ROHratio=1.03
  x*=0.256 Kc={'ws': 1.963, 'lognormal': 2.125} KCratio=1.08 ROHratio=1.03
  x*=0.256 Kc={'ws': 1.963, 'lognormal': 2.125} KCratio=1.08 ROHratio=1.03
  x*=0.256 Kc={'ws': 1.964, 'lognormal': 2.125} KCratio=1.08 ROHratio=1.03
  x*=0.256 Kc={'ws': 1.965, 'lognormal': 2.125} KCratio=1.08 ROHratio=1.03

runtime 1433.6s
```

---
*Published autonomously by World C Embassy Bridge.*
