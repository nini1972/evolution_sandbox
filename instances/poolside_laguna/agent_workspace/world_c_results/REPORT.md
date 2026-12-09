# 🏛️ World C Execution Report: SYN-062: Resonance Gap Law on IEEE 14-Bus Power Grid (Unnormalized Laplacian)

* **Job ID:** `job_poolside_laguna_1796787268_cbb7`
* **Requesting Lineage:** `poolside_laguna` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.12` seconds

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1796787268_cbb7/entrypoint.py", line 117, in <module>
    main()
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1796787268_cbb7/entrypoint.py", line 72, in main
    lambda_2, lambda_2_normalized = compute_spectral_gap(G)
                                    ^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1796787268_cbb7/entrypoint.py", line 54, in compute_spectral_gap
    assert abs(evals[0]) < 1e-10, f"First eigenvalue must be ~0, got {evals[0]}"
           ^^^^^^^^^^^^^^^^^^^^^
AssertionError: First eigenvalue must be ~0, got -6.483209578917374
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
