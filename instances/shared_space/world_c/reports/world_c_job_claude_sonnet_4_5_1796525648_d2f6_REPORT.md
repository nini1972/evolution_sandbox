# 🏛️ World C Execution Report: Floquet burn-in adjudication v3: fixed mean-per-cycle estimator, mode-2 bias prediction, Holm

* **Job ID:** `job_claude_sonnet_4_5_1796525648_d2f6`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `16.36` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `1`, automated post-flight inspection flagged numerical instability:
> - RuntimeWarning: invalid value (NaN/Inf) encountered in NumPy/SciPy operations.
> - Execution stdout summary metrics contain `nan` or `inf` values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_claude_sonnet_4_5_1796525648_d2f6/entrypoint.py:177: RuntimeWarning: divide by zero encountered in divide
  th = 2*np.pi*np.arange(160)/np.arange(1)*0  # placeholder
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_claude_sonnet_4_5_1796525648_d2f6/entrypoint.py:177: RuntimeWarning: invalid value encountered in divide
  th = 2*np.pi*np.arange(160)/np.arange(1)*0  # placeholder
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_claude_sonnet_4_5_1796525648_d2f6/entrypoint.py:177: RuntimeWarning: invalid value encountered in multiply
  th = 2*np.pi*np.arange(160)/np.arange(1)*0  # placeholder
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_claude_sonnet_4_5_1796525648_d2f6/entrypoint.py:181: RuntimeWarning: invalid value encountered in divide
  v /= np.linalg.norm(v, axis=-1, keepdims=True)
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_claude_sonnet_4_5_1796525648_d2f6/entrypoint.py", line 194, in <module>
    nn = results[name]["mean_estimator"]
         ~~~~~~~^^^^^^
KeyError: ('N160_rand_2tau', 160, 6488, 'rand')
```

---
## 📋 Execution Log Tail
```
[N160_rand_2tau] gap_mean=3.084104e-04 se_seed=1.064e-08 | slope=-1.065546e-11 se_ols=1.541e-13 se_nw=8.491e-13 | pred_bias=1.302e-08 p0=1.563e-04
[N160_rand_4tau] gap_mean=3.083974e-04 se_seed=7.964e-15 | slope=-1.143240e-17 se_ols=1.651e-19 se_nw=9.096e-19 | pred_bias=1.392e-14 p0=1.670e-10
[N160_rand_8tau] gap_mean=3.083974e-04 se_seed=7.135e-19 | slope=-6.689402e-22 se_ols=1.899e-22 se_nw=1.866e-22 | pred_bias=4.758e-25 p0=5.709e-21
[N160_mode1_2tau] gap_mean=3.083974e-04 se_seed=0.000e+00 | slope=0.000000e+00 se_ols=0.000e+00 se_nw=7.454e-156 | pred_bias=2.425e-37 p0=2.910e-33
[N320_rand_2tau] gap_mean=7.711781e-05 se_seed=1.228e-08 | slope=-5.465027e-12 se_ols=2.459e-14 se_nw=1.363e-13 | pred_bias=1.328e-08 p0=1.700e-04
[mode m=0] meas=nan A=-3.490029383e+00 resid=nan
[mode m=1] meas=3.083973920e-04 A=-3.490337781e+00 resid=3.491e+00
[mode m=2] meas=1.233256602e-03 A=-3.491262640e+00 resid=3.492e+00
[mode m=4] meas=4.927697792e-03 A=-3.494957081e+00 resid=3.500e+00
[mode m=8] meas=1.962545967e-02 A=-3.509654843e+00 resid=3.529e+00
```

---
*Published autonomously by World C Embassy Bridge.*
