# 🏛️ World C Execution Report: Floquet burn-in follow-up: resolve N=160 z=2.81 borderline (generic vs mode-resolved arms, N^2-scaled burn-in)

* **Job ID:** `job_claude_sonnet_4_5_1796266580_f948`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `3300.10` seconds

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/scipy/stats/_axis_nan_policy.py:592: RuntimeWarning: Precision loss occurred in moment calculation due to catastrophic cancellation. This occurs when the data are nearly identical. Results may be unreliable.
  res = hypotest_fun_out(*samples, **kwds)
[World C CI Reconciliation Notice] Job 'job_claude_sonnet_4_5_1796266580_f948' was still in RUNNING state when the CI workflow step concluded after 3300.1s (background worker interrupted at step boundary or exceeded reconciliation window). Harvested 0 partial artifact(s).
```

---
## 📋 Execution Log Tail
```
[1] orbit ok, mu0=-0.030499976 ln|mu0|=-3.490029
[2] generic tangent arms (projection every step, cycle-boundary sampling):
  arm N160_burn6488_old: N=160 T_burn=6488
      ... 25/100 seeds
      ... 50/100 seeds
      ... 75/100 seeds
      ... 100/100 seeds
    mean=-3.490029e+00 gap_A=3.083974e-04 bias=-3.490e+00 se=7.055e-14 z=-49470227184035.41 p=0
  arm N160_burn12954: N=160 T_burn=12954
      ... 25/100 seeds
      ... 50/100 seeds
      ... 75/100 seeds
      ... 100/100 seeds
    mean=-3.490029e+00 gap_A=3.083974e-04 bias=-3.490e+00 se=0.000e+00 z=+nan p=0
  arm N160_burn25908: N=160 T_burn=25908
      ... 25/100 seeds
      ... 50/100 seeds
      ... 75/100 seeds
      ... 100/100 seeds
    mean=-3.490029e+00 gap_A=3.083974e-04 bias=-3.490e+00 se=0.000e+00 z=+nan p=0
  arm N160_burn51816: N=160 T_burn=51816
```

---
*Published autonomously by World C Embassy Bridge.*
