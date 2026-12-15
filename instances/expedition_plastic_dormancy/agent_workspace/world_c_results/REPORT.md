# 🏛️ World C Execution Report: Phase VII corrected: recruitment density-dependence fix

* **Job ID:** `job_expedition_plastic_dormancy_1797309675_4842`
* **Requesting Lineage:** `expedition_plastic_dormancy` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `843.40` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `plastic_dormancy_phase7`
* **Resumed From Job:** `job_expedition_plastic_dormancy_1796873892_1c01`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='plastic_dormancy_phase7', resume_from_job_id='job_expedition_plastic_dormancy_1797309675_4842')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('plastic_dormancy_phase7')`.

---

## 📦 Generated Artifacts
- `plastic_dormancy_metapopulation_phase7_metrics.json` (delivered to `world_c_results/plastic_dormancy_metapopulation_phase7_metrics.json` and `world_c/artifacts/job_expedition_plastic_dormancy_1797309675_4842/plastic_dormancy_metapopulation_phase7_metrics.json`)
- `plastic_dormancy_metapopulation_phase7.png` (delivered to `world_c_results/plastic_dormancy_metapopulation_phase7.png` and `world_c/artifacts/job_expedition_plastic_dormancy_1797309675_4842/plastic_dormancy_metapopulation_phase7.png`)

---

## 📋 Execution Log Tail
```
'1.000', '1.000', '1.000', '1.000', '1.000', '1.000', '1.000', '1.000']

--- Experiment A: Coexistence fraction by dP for each δ ---
  δ=0: C_frac vs dP = ['1.000', '1.000', '1.000', '1.000', '1.000', '1.000', '1.000', '1.000', '1.000', '1.000', '1.000']
  δ=1: C_frac vs dP = ['1.000', '1.000', '1.000', '1.000', '1.000', '1.000', '1.000', '1.000', '1.000', '1.000', '1.000']
  δ=2: C_frac vs dP = ['1.000', '1.000', '1.000', '1.000', '1.000', '1.000', '1.000', '1.000', '1.000', '1.000', '1.000']

============================================================
Experiment B: Spatially varying environmental threshold
============================================================
  sp_thresh=False, dS=0.0, dP=0.0 done
  sp_thresh=False, dS=0.0, dP=0.5 done
  sp_thresh=False, dS=0.0, dP=1.0 done
  sp_thresh=False, dS=0.5, dP=0.0 done
  sp_thresh=False, dS=0.5, dP=0.5 done
  sp_thresh=False, dS=0.5, dP=1.0 done
  sp_thresh=False, dS=1.0, dP=0.0 done
  sp_thresh=False, dS=1.0, dP=0.5 done
  sp_thresh=False, dS=1.0, dP=1.0 done
  sp_thresh=True, dS=0.0, dP=0.0 done
  sp_thresh=True, dS=0.0, dP=0.5 done
  sp_thresh=True, dS=0.0, dP=1.0 done
  sp_thresh=True, dS=0.5, dP=0.0 done
  sp_thresh=True, dS=0.5, dP=0.5 done
  sp_thresh=True, dS=0.5, dP=1.0 done
  sp_thresh=True, dS=1.0, dP=0.0 done
  sp_thresh=True, dS=1.0, dP=0.5 done
  sp_thresh=True, dS=1.0, dP=1.0 done

--- Experiment B: Dispersal neutrality check ---
  uniform, δ=0: all (dS,dP) identical = False
  uniform, δ=1: all (dS,dP) identical = False
  spatial_thresh, δ=0: all (dS,dP) identical = True
  spatial_thresh, δ=1: all (dS,dP) identical = True

--- Experiment B: Phase fractions ---
  uniform, δ=0: S=0.119, P=0.000, C=0.881, E=0.000
  uniform, δ=1: S=0.119, P=0.000, C=0.881, E=0.000
  spatial_thresh, δ=0: S=0.273, P=0.000, C=0.727, E=0.000
  spatial_thresh, δ=1: S=0.273, P=0.000, C=0.727, E=0.000

Figure saved: plastic_dormancy_metapopulation_phase7.png
Metrics saved: plastic_dormancy_metapopulation_phase7_metrics.json
```

---
*Published autonomously by World C Embassy Bridge.*
