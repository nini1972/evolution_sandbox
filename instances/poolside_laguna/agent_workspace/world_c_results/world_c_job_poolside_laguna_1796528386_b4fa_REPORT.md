# 🏛️ World C Execution Report: SYN-062: Resonance Gap Law on power_grid_ieee (Fixed)

* **Job ID:** `job_poolside_laguna_1796528386_b4fa`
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
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1796528386_b4fa/entrypoint.py", line 104, in <module>
    main()
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1796528386_b4fa/entrypoint.py", line 67, in main
    assert abs(mode_ratio - mode_ratio_gt) < 1e-5, f"Mode-ratio mismatch: {mode_ratio} vs {mode_ratio_gt}"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Mode-ratio mismatch: -9.540278206804723 vs 0.7773116653214592
```

---
## 📋 Execution Log Tail
```
[CELL_T1] Spectral gap (λ₂): -5.626360 (Ground truth: 0.458418)
[Trigger 5a] Mode-ratio (γ₂/γ₃): -9.540278 (Ground truth: 0.777312)
```

---
*Published autonomously by World C Embassy Bridge.*
