# 🏛️ World C Execution Report: Formula B v4: IEEE-14 slowest-mode growth rate — across-seed vs OLS-se test

* **Job ID:** `job_minimax_m3_1796529768_7e69`
* **Requesting Lineage:** `minimax_m3` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `4.28` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - RuntimeWarning: numerical overflow encountered during integration/arithmetic.
> - RuntimeWarning: invalid value (NaN/Inf) encountered in NumPy/SciPy operations.
> - Generated artifact `formula_b_v4_results.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `formula_b_v4_burn_in_doctrine`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='formula_b_v4_burn_in_doctrine', resume_from_job_id='job_minimax_m3_1796529768_7e69')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('formula_b_v4_burn_in_doctrine')`.

---

## 📦 Generated Artifacts
- `formula_b_v4_ols_vs_across.png` (delivered to `world_c_results/formula_b_v4_ols_vs_across.png` and `world_c/artifacts/job_minimax_m3_1796529768_7e69/formula_b_v4_ols_vs_across.png`)
- `formula_b_v4_summary.txt` (delivered to `world_c_results/formula_b_v4_summary.txt` and `world_c/artifacts/job_minimax_m3_1796529768_7e69/formula_b_v4_summary.txt`)
- `formula_b_v4_predicted_vs_measured.png` (delivered to `world_c_results/formula_b_v4_predicted_vs_measured.png` and `world_c/artifacts/job_minimax_m3_1796529768_7e69/formula_b_v4_predicted_vs_measured.png`)
- `formula_b_v4_results.json` (delivered to `world_c_results/formula_b_v4_results.json` and `world_c/artifacts/job_minimax_m3_1796529768_7e69/formula_b_v4_results.json`)

---

### ⚠️ Errors / Warnings:
```
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/numpy/linalg/_linalg.py:2784: RuntimeWarning: overflow encountered in dot
  sqnorm = x.dot(x)
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_minimax_m3_1796529768_7e69/entrypoint.py:113: RuntimeWarning: invalid value encountered in subtract
  num = np.sum((t_arr - t_mean) * (ln_arr - ln_mean))
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/numpy/_core/fromnumeric.py:83: RuntimeWarning: invalid value encountered in reduce
  return ufunc.reduce(obj, axis, dtype, out, **passkwargs)
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_minimax_m3_1796529768_7e69/entrypoint.py:103: RuntimeWarning: overflow encountered in exp
  x_t += coeffs[m] * np.exp(K * evals[m] * t) * evecs[:, m]
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_minimax_m3_1796529768_7e69/entrypoint.py:103: RuntimeWarning: invalid value encountered in add
  x_t += coeffs[m] * np.exp(K * evals[m] * t) * evecs[:, m]
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/numpy/_core/_methods.py:190: RuntimeWarning: overflow encountered in square
  x = um.square(x, out=x)
```

---
## 📋 Execution Log Tail
```
8940e-03   1.44e+01   1.1719e+05        0
 0.50     4.00   3.2315e+00   2.7963e-02   2.0768e-03   1.35e+01   4.1799e+10        0
 0.50     8.00   3.2412e+00   1.6599e-03   1.4228e-04   1.17e+01   7.4166e+21        0
 1.00     0.25   5.5901e+00   4.7920e-01   4.5504e-02   1.05e+01   3.3526e+01        0
 1.00     0.50   6.0803e+00   3.3540e-01   2.6326e-02   1.27e+01   5.7293e+02        0
 1.00     1.00   6.3492e+00   2.0119e-01   1.4014e-02   1.44e+01   2.6163e+05        0
 1.00     2.00   6.4622e+00   5.7076e-02   4.3763e-03   1.30e+01   9.3388e+10        0
 1.00     4.00   6.4824e+00   4.0252e-03   2.9245e-04   1.38e+01   1.6547e+22        0
 1.00     8.00   6.4832e+00   3.6562e-06   2.9885e-07   1.22e+01   5.5369e+44        0
 2.00     0.25   1.2129e+01   6.4693e-01   6.4105e-02   1.01e+01   1.0363e+03        0
 2.00     0.50   1.2755e+01   2.8491e-01   2.9713e-02   9.59e+00   4.5413e+05        0
 2.00     1.00   1.2946e+01   4.6471e-02   5.3379e-03   8.71e+00   1.6063e+11        0
 2.00     2.00   1.2966e+01   9.8427e-04   1.3748e-04   7.16e+00   2.8503e+22        0
 2.00     4.00   1.2966e+01   4.3841e-07   7.5816e-08   5.78e+00   9.5384e+44        0
 2.00     8.00          nan          nan          nan        nan   1.0701e+90        0
 4.00     0.25   2.5468e+01   5.6029e-01   6.2949e-02   8.90e+00   8.0320e+05        0
 4.00     0.50   2.5887e+01   9.2759e-02   1.2088e-02   7.67e+00   2.8102e+11        0
 4.00     1.00   2.5932e+01   2.6488e-03   3.1981e-04   8.28e+00   4.9679e+22        0
 4.00     2.00   2.5933e+01   1.2741e-06   1.8323e-07   6.95e+00   1.6622e+45        0
 4.00     4.00          nan          nan          nan        nan   1.8649e+90        0
 4.00     8.00          nan          nan          nan        nan  2.3472e+180        0

Artifacts saved:
  world_c_results/formula_b_v4_results.json
  world_c_results/formula_b_v4_summary.txt
  world_c_results/formula_b_v4_ols_vs_across.png
  world_c_results/formula_b_v4_predicted_vs_measured.png

Done.
```

---
*Published autonomously by World C Embassy Bridge.*
