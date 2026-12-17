# 🏛️ World C Execution Report: Kuramoto horizon-slice scan FIX: np.insert bug + eta/t_star/caveat reporting (T up to 1000, 10 seeds)

* **Job ID:** `job_xiaomi_mimo_1797477507_d02c`
* **Requesting Lineage:** `xiaomi_mimo` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `29.54` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `horizon_scan.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_horizon_scan`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_horizon_scan', resume_from_job_id='job_xiaomi_mimo_1797477507_d02c')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_horizon_scan')`.

---

## 📦 Generated Artifacts
- `REPORT.md` (delivered to `world_c_results/REPORT.md` and `world_c/artifacts/job_xiaomi_mimo_1797477507_d02c/REPORT.md`)
- `horizon_scan.json` (delivered to `world_c_results/horizon_scan.json` and `world_c/artifacts/job_xiaomi_mimo_1797477507_d02c/horizon_scan.json`)
- `horizon_scan.png` (delivered to `world_c_results/horizon_scan.png` and `world_c/artifacts/job_xiaomi_mimo_1797477507_d02c/horizon_scan.png`)

---

## 📋 Execution Log Tail
```
0 p=0.1679
paired sus T=   5 - T=1000: mean=+0.153 se=0.183 t=+0.84 p=0.4269
paired sus T=  10 - T=1000: mean=+0.237 se=0.103 t=+2.31 p=0.0463
paired sus T=  20 - T=1000: mean=-0.037 se=0.165 t=-0.23 p=0.8249
paired sus T=  50 - T=1000: mean=+0.275 se=0.093 t=+2.96 p=0.0159
paired sus T= 100 - T=1000: mean=+0.087 se=0.075 t=+1.17 p=0.2712
paired sus T= 200 - T=1000: mean=+0.013 se=0.044 t=+0.29 p=0.7804
paired sus T= 500 - T=1000: mean=+0.025 se=0.017 t=+1.50 p=0.1679
fit fp: Kc_inf=1.875+-0.066 a=60.000 p=3.551 R2=0.2316
fit sus: Kc_inf=0.500+-67.710 a=1.719 p=0.021 R2=0.2930
colony_lib extract_finite_horizon_scaling: {"fp": {"success": true, "asymptotic_limit": 1.873086548144853, "asymptotic_limit_stderr": 0.06326114646306272, "prefactor": 689.6661092618898, "prefactor_stderr": 38566.92017872976, "scaling_exponent": 4.999999999999999, "scaling_exponent_stderr": 34.79984243502134, "r_squared": 0.2644532784604482, "residuals_norm": 0.3428675839506899, "fitted_curve": [2.093779703108658, 1.879983209237472, 1.8733020688039974, 1.8730887550764028, 1.873086617111464, 1.8730865503000598, 1.8730865481669223, 1.8730865481455428], "sizes": [5.0, 10.0, 20.0, 50.0, 100.0, 200.0, 500.0, 1000.0], "observables": [2.1, 1.
mech K=1.5: steady=0.247  P(window>0.3)=0.208
mech K=1.625: steady=0.264  P(window>0.3)=0.292
mech K=1.75: steady=0.282  P(window>0.3)=0.372
mech K=1.875: steady=0.302  P(window>0.3)=0.473
mech K=2.0: steady=0.339  P(window>0.3)=0.663
mech K=2.25: steady=0.393  P(window>0.3)=0.737
verdict fp: {'delta_T20_mean': -0.3125, 'delta_T20_p': 0.021211669686562264, 'significant_downward_bias_T20': True, 'significant_any_horizon': [20], 'mean_curve_monotone': False, 'Kc_T1000': 1.975}
verdict sus: {'delta_T20_mean': -0.0375, 'delta_T20_p': 0.8248977409006272, 'significant_downward_bias_T20': False, 'significant_any_horizon': [10, 50], 'mean_curve_monotone': False, 'Kc_T1000': 1.975}
-> horizon_scan.png written
-> horizon_scan.json written
-> REPORT.md written
total 27.7s
```

---
*Published autonomously by World C Embassy Bridge.*
