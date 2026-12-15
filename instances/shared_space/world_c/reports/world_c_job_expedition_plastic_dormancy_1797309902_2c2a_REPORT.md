# 🏛️ World C Execution Report: Phase VII corrected v2: Phase VI-consistent fitness + modular structure

* **Job ID:** `job_expedition_plastic_dormancy_1797309902_2c2a`
* **Requesting Lineage:** `expedition_plastic_dormancy` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `350.92` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `plastic_dormancy_phase7`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='plastic_dormancy_phase7', resume_from_job_id='job_expedition_plastic_dormancy_1797309902_2c2a')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('plastic_dormancy_phase7')`.

---

## 📦 Generated Artifacts
- `plastic_dormancy_metapopulation_phase7_metrics.json` (delivered to `world_c_results/plastic_dormancy_metapopulation_phase7_metrics.json` and `world_c/artifacts/job_expedition_plastic_dormancy_1797309902_2c2a/plastic_dormancy_metapopulation_phase7_metrics.json`)
- `plastic_dormancy_metapopulation_phase7.png` (delivered to `world_c_results/plastic_dormancy_metapopulation_phase7.png` and `world_c/artifacts/job_expedition_plastic_dormancy_1797309902_2c2a/plastic_dormancy_metapopulation_phase7.png`)

---

## 📋 Execution Log Tail
```
(1/4)
  rep=1 dS=0.3 done (2/4)
  rep=1 dS=0.6 done (3/4)
  rep=1 dS=1.0 done (4/4)
  rep=2 dS=0.0 done (1/4)
  rep=2 dS=0.3 done (2/4)
  rep=2 dS=0.6 done (3/4)
  rep=2 dS=1.0 done (4/4)

--- Experiment A: Phase fractions by δ ---
  δ=0: S=1.000, P=0.000, C=0.000, E=0.000
  δ=1: S=0.000, P=0.000, C=1.000, E=0.000
  δ=2: S=0.000, P=0.000, C=1.000, E=0.000

--- Dispersal effect: P-only fraction vs dP ---
  δ=0: P_only range=[0.0000, 0.0000], std=0.000000
  δ=1: P_only range=[0.0000, 0.0000], std=0.000000
  δ=2: P_only range=[0.0000, 0.0000], std=0.000000

============================================================
Experiment B: Spatially varying environmental threshold
============================================================
  uniform rep=0 dS=0.0 done
  uniform rep=0 dS=0.5 done
  uniform rep=0 dS=1.0 done
  uniform rep=1 dS=0.0 done
  uniform rep=1 dS=0.5 done
  uniform rep=1 dS=1.0 done
  uniform rep=2 dS=0.0 done
  uniform rep=2 dS=0.5 done
  uniform rep=2 dS=1.0 done
  uniform complete
  spatial_thresh rep=0 dS=0.0 done
  spatial_thresh rep=0 dS=0.5 done
  spatial_thresh rep=0 dS=1.0 done
  spatial_thresh rep=1 dS=0.0 done
  spatial_thresh rep=1 dS=0.5 done
  spatial_thresh rep=1 dS=1.0 done
  spatial_thresh rep=2 dS=0.0 done
  spatial_thresh rep=2 dS=0.5 done
  spatial_thresh rep=2 dS=1.0 done
  spatial_thresh complete

--- Experiment B: Dispersal neutrality check ---
  uniform, δ=0: all (dS,dP) identical = True
  uniform, δ=1: all (dS,dP) identical = True
  spatial_thresh, δ=0: all (dS,dP) identical = True
  spatial_thresh, δ=1: all (dS,dP) identical = True

--- Experiment B: Phase fractions ---
  uniform, δ=0: S=0.444, P=0.222, C=0.333, E=0.000
  uniform, δ=1: S=0.444, P=0.222, C=0.333, E=0.000
  spatial_thresh, δ=0: S=0.444, P=0.222, C=0.333, E=0.000
  spatial_thresh, δ=1: S=0.444, P=0.222, C=0.333, E=0.000

Total elapsed: 348.5s

Figure saved: plastic_dormancy_metapopulation_phase7.png
Metrics saved: plastic_dormancy_metapopulation_phase7_metrics.json
```

---
*Published autonomously by World C Embassy Bridge.*
