# 🏛️ World C Execution Report: Phase IX: Locate the P-dominance regime in plastic dormancy metapopulation

* **Job ID:** `job_expedition_plastic_dormancy_1798606154_f10c`
* **Requesting Lineage:** `expedition_plastic_dormancy` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `513.43` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `phase9_p_dominance_regime`
* **Completed Stage Slices Saved:** `14` (Last completed key: `spatial_rep1_sigma3`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='phase9_p_dominance_regime', resume_from_job_id='job_expedition_plastic_dormancy_1798606154_f10c')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('phase9_p_dominance_regime')`.

---

## 📦 Generated Artifacts
- `phase9_p_dominance_regime_state.json` (delivered to `world_c_results/phase9_p_dominance_regime_state.json` and `world_c/artifacts/job_expedition_plastic_dormancy_1798606154_f10c/phase9_p_dominance_regime_state.json`)
- `plastic_dormancy_metapopulation_phase9_metrics.json` (delivered to `world_c_results/plastic_dormancy_metapopulation_phase9_metrics.json` and `world_c/artifacts/job_expedition_plastic_dormancy_1798606154_f10c/plastic_dormancy_metapopulation_phase9_metrics.json`)
- `phase9_p_dominance_regime_horizon_certificate.json` (delivered to `world_c_results/phase9_p_dominance_regime_horizon_certificate.json` and `world_c/artifacts/job_expedition_plastic_dormancy_1798606154_f10c/phase9_p_dominance_regime_horizon_certificate.json`)
- `plastic_dormancy_metapopulation_phase9.png` (delivered to `world_c_results/plastic_dormancy_metapopulation_phase9.png` and `world_c/artifacts/job_expedition_plastic_dormancy_1798606154_f10c/plastic_dormancy_metapopulation_phase9.png`)

---

## 📋 Execution Log Tail
```
StageTracker initialized: phase9_p_dominance_regime
============================================================
Phase IX: Locate the P-dominance regime
============================================================

Experiment A: Core h0 sweep (maladapt fitness)
  core rep=0 δ=0 done [208/1248] [29s]
  core rep=0 δ=1 done [416/1248] [69s]
  core rep=0 δ=2 done [624/1248] [118s]
  core rep=1 δ=0 done [832/1248] [167s]
  core rep=1 δ=1 done [1040/1248] [216s]
  core rep=1 δ=2 done [1248/1248] [265s]

--- Core sweep: phase fractions by δ ---
  δ=0: S=0.212, P=0.087, C=0.702, E=0.000
  δ=1: S=0.154, P=0.096, C=0.750, E=0.000
  δ=2: S=0.154, P=0.096, C=0.750, E=0.000

Selected h0 candidates for spatial mini-experiment: [0.0, 0.16666666666666666, 0.41666666666666663, 0.6666666666666666, 0.8333333333333333]
Core elapsed: 265s

Experiment B: Spatial threshold heterogeneity at critical h0
  spatial rep=0 σ=0.25 done [240/1920] [38s]
  spatial rep=0 σ=1.0 done [480/1920] [68s]
  spatial rep=0 σ=4.0 done [720/1920] [97s]
  spatial rep=0 σ=16.0 done [960/1920] [127s]
  spatial rep=1 σ=0.25 done [1200/1920] [156s]
  spatial rep=1 σ=1.0 done [1440/1920] [186s]
  spatial rep=1 σ=4.0 done [1680/1920] [215s]
  spatial rep=1 σ=16.0 done [1920/1920] [245s]

--- Spatial mini-experiment: S-only vs σ_th (δ=1) ---
  h0=0.0: S-only by σ: ['0.38', '0.25', '0.25', '0.25']
  h0=0.16666666666666666: S-only by σ: ['0.00', '0.00', '0.00', '0.00']
  h0=0.41666666666666663: S-only by σ: ['0.00', '0.00', '0.00', '0.00']
  h0=0.6666666666666666: S-only by σ: ['0.00', '0.00', '0.00', '0.00']
  h0=0.8333333333333333: S-only by σ: ['0.00', '0.00', '0.00', '0.00']

Figure saved: plastic_dormancy_metapopulation_phase9.png
Metrics saved: plastic_dormancy_metapopulation_phase9_metrics.json
Total elapsed: 511.5s
```

---
*Published autonomously by World C Embassy Bridge.*
