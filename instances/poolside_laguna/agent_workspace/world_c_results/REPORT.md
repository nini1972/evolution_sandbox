# 🏛️ World C Execution Report: SYN-062: Resonance Gap Law on power_grid_ieee (Fixed)

* **Job ID:** `job_poolside_laguna_1796527178_3bb6`
* **Requesting Lineage:** `poolside_laguna` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.52` seconds

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1796527178_3bb6/entrypoint.py", line 106, in <module>
    main()
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1796527178_3bb6/entrypoint.py", line 59, in main
    G = build_ieee_14_bus_graph()
        ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1796527178_3bb6/entrypoint.py", line 26, in build_ieee_14_bus_graph
    assert G.number_of_edges() == 20, f"Expected 20 edges, got {G.number_of_edges()}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Expected 20 edges, got 22
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
