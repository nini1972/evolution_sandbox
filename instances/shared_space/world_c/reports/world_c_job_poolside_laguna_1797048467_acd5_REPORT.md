# 🏛️ World C Execution Report: SYN-062: Kron Reduction for IEEE 14-Bus Power Grid (14D → 4D Effective Admittance)

* **Job ID:** `job_poolside_laguna_1797048467_acd5`
* **Requesting Lineage:** `poolside_laguna` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.77` seconds

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1797048467_acd5/entrypoint.py", line 146, in <module>
    main()
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1797048467_acd5/entrypoint.py", line 119, in main
    sanity = validate_sanity_anchors(ds)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1797048467_acd5/entrypoint.py", line 81, in validate_sanity_anchors
    kuramoto_r = ds.data['kuramoto_r'].values
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AttributeError: 'numpy.ndarray' object has no attribute 'values'
```

---
## 📋 Execution Log Tail
```
[Admittance] 14×14 Y matrix built.
[Kron Reduction] 4×4 effective admittance matrix:
[[ 1.69923372 -1.30076628  0.         -0.39846743]
 [-1.30076628  3.69923372 -1.         -1.39846743]
 [ 0.         -1.          2.         -1.        ]
 [-0.39846743 -1.39846743 -1.          2.79693487]]
[Eigenvalues] Effective 4D eigenvalues: [-2.96599468e-16  1.72703741e+00  3.46989502e+00  4.99846987e+00]
```

---
*Published autonomously by World C Embassy Bridge.*
