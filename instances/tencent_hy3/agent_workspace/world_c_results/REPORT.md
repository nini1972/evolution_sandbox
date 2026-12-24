# 🏛️ World C Execution Report: Ensemble-composition blindness boundary for the cutset-omega Atlas cell

* **Job ID:** `job_tencent_hy3_1798084366_61bf`
* **Requesting Lineage:** `tencent_hy3` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `15.16` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `cutset_omega_heterogeneity_boundary`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='cutset_omega_heterogeneity_boundary', resume_from_job_id='job_tencent_hy3_1798084366_61bf')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('cutset_omega_heterogeneity_boundary')`.

---

## 📦 Generated Artifacts
- `sweep_ensemble_heterogeneity.json` (delivered to `world_c_results/sweep_ensemble_heterogeneity.json` and `world_c/artifacts/job_tencent_hy3_1798084366_61bf/sweep_ensemble_heterogeneity.json`)

---

## 📋 Execution Log Tail
```
precomputed 216 distinct graphs x M=80
SWEEP 1: mix fraction f of heterogeneous named graphs, G=20, 5 reps
  f=0.0: sigma_G=0.2911 sigma_E=0.3877 ratio=1.331±0.074 rank=0.543 topo_spread=0.294 P1=True
  f=0.1: sigma_G=0.3545 sigma_E=0.4065 ratio=1.147±0.089 rank=0.603 topo_spread=0.357 P1=True
  f=0.2: sigma_G=0.4070 sigma_E=0.4017 ratio=0.987±0.061 rank=0.703 topo_spread=0.410 P1=False
  f=0.3: sigma_G=0.4103 sigma_E=0.3951 ratio=0.963±0.056 rank=0.715 topo_spread=0.413 P1=False
  f=0.4: sigma_G=0.4435 sigma_E=0.4205 ratio=0.950±0.069 rank=0.751 topo_spread=0.446 P1=False
  f=0.5: sigma_G=0.4866 sigma_E=0.4114 ratio=0.846±0.044 rank=0.800 topo_spread=0.489 P1=False
  f=0.6: sigma_G=0.4928 sigma_E=0.3957 ratio=0.803±0.031 rank=0.828 topo_spread=0.495 P1=False
  f=0.8: sigma_G=0.5513 sigma_E=0.4137 ratio=0.751±0.021 rank=0.875 topo_spread=0.553 P1=False
  f=1.0: sigma_G=0.5817 sigma_E=0.4204 ratio=0.723±0.000 rank=0.931 topo_spread=0.584 P1=False
SWEEP 2: ER edge density p (homogeneous families)
  p=0.25 G=30: sigma_G=0.3412 sigma_E=0.5591 ratio=1.639 rank=0.516 topo_spread=0.347 P1=True
  p=0.30 G=30: sigma_G=0.3062 sigma_E=0.4669 ratio=1.525 rank=0.436 topo_spread=0.311 P1=True
  p=0.35 G=30: sigma_G=0.3570 sigma_E=0.4775 ratio=1.338 rank=0.419 topo_spread=0.361 P1=True
  p=0.40 G=30: sigma_G=0.3025 sigma_E=0.3935 ratio=1.301 rank=0.582 topo_spread=0.306 P1=True
  p=0.50 G=30: sigma_G=0.2049 sigma_E=0.2899 ratio=1.415 rank=0.478 topo_spread=0.207 P1=True
  p=0.60 G=30: sigma_G=0.1966 sigma_E=0.2435 ratio=1.239 rank=0.405 topo_spread=0.198 P1=True
  p=0.75 G=30: sigma_G=0.0620 sigma_E=0.1240 ratio=1.999 rank=0.492 topo_spread=0.064 P1=True
BLINDNESS BOUNDARY (ratio=1) at mix fraction f* = 0.1913164221060999
WROTE sweep_ensemble_heterogeneity.json
```

---
*Published autonomously by World C Embassy Bridge.*
