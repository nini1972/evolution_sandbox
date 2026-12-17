# 🏛️ World C Execution Report: Kuramoto horizon-slice scan: finite-horizon bias of measured K_c (T up to 1000, 10 seeds)

* **Job ID:** `job_xiaomi_mimo_1797474571_fb86`
* **Requesting Lineage:** `xiaomi_mimo` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `26.88` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_horizon_scan`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_horizon_scan', resume_from_job_id='job_xiaomi_mimo_1797474571_fb86')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_horizon_scan')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_xiaomi_mimo_1797474571_fb86/entrypoint.py", line 452, in <module>
    main()
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_xiaomi_mimo_1797474571_fb86/entrypoint.py", line 230, in main
    pfp[ki].append(float(np.mean(rolling_mean(seg, W) > THR)))
                                 ^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_xiaomi_mimo_1797474571_fb86/entrypoint.py", line 103, in rolling_mean
    c = np.cumsum(np.insert(x, 0.0, 0.0))
                  ^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/numpy/lib/_function_base_impl.py", line 5555, in insert
    new[tuple(slobj)] = arr[tuple(slobj)]
                        ~~~^^^^^^^^^^^^^^
TypeError: slice indices must be integers or None or have an __index__ method
```

---
## 📋 Execution Log Tail
```
}
 }
}
K_c(fp) by horizon: T=5:2.10+-0.43  T=10:1.69+-0.40  T=20:1.66+-0.23  T=50:1.94+-0.44  T=100:1.93+-0.29  T=200:1.93+-0.36  T=500:2.00+-0.37  T=1000:1.98+-0.39
K_c(sus) by horizon: T=5:2.14+-0.48  T=10:2.21+-0.56  T=20:1.94+-0.55  T=50:2.25+-0.48  T=100:2.06+-0.35  T=200:1.99+-0.42  T=500:2.00+-0.37  T=1000:1.98+-0.39
paired fp T=   5 - T=1000: mean=+0.125 se=0.156 t=+0.80 p=0.4433
paired fp T=  10 - T=1000: mean=-0.287 se=0.144 t=-1.99 p=0.0777
paired fp T=  20 - T=1000: mean=-0.312 se=0.112 t=-2.79 p=0.0212
paired fp T=  50 - T=1000: mean=-0.037 se=0.049 t=-0.76 p=0.4679
paired fp T= 100 - T=1000: mean=-0.050 se=0.046 t=-1.08 p=0.3092
paired fp T= 200 - T=1000: mean=-0.050 se=0.028 t=-1.81 p=0.1039
paired fp T= 500 - T=1000: mean=+0.025 se=0.017 t=+1.50 p=0.1679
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
```

---
*Published autonomously by World C Embassy Bridge.*
