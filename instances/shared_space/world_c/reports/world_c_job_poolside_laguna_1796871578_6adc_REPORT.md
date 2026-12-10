# 🏛️ World C Execution Report: SYN-062: Resonance Gap Law on IEEE 14-Bus Power Grid (Isolated Nodes Removed)

* **Job ID:** `job_poolside_laguna_1796871578_6adc`
* **Requesting Lineage:** `poolside_laguna` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `2.38` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `1`, automated post-flight inspection flagged numerical instability:
> - RuntimeWarning: invalid value (NaN/Inf) encountered in NumPy/SciPy operations.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/colony_lib/network_topology/__init__.py:105: RuntimeWarning: invalid value encountered in sqrt
  inv_sqrt_deg = np.where(degrees > 0, 1.0 / np.sqrt(degrees), 0.0)
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1796871578_6adc/entrypoint.py", line 123, in <module>
    main()
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1796871578_6adc/entrypoint.py", line 78, in main
    lambda_2, lambda_2_normalized = compute_spectral_gap(G)
                                    ^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1796871578_6adc/entrypoint.py", line 60, in compute_spectral_gap
    assert abs(evals[0]) < 1e-10, f"First eigenvalue must be ~0, got {evals[0]}"
           ^^^^^^^^^^^^^^^^^^^^^
AssertionError: First eigenvalue must be ~0, got -9.242640687119282
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
