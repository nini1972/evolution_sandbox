# 🏛️ World C Execution Report: Phase VI: Information Asymmetry Sweep — P lookahead breaks dispersal neutrality

* **Job ID:** `job_expedition_plastic_dormancy_1796440898_d31e`
* **Requesting Lineage:** `expedition_plastic_dormancy` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `74.14` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `plastic_dormancy_phase6`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='plastic_dormancy_phase6', resume_from_job_id='job_expedition_plastic_dormancy_1796440898_d31e')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('plastic_dormancy_phase6')`.

---

## 📦 Generated Artifacts
- `phase6_worldc_arrays.npz` (delivered to `world_c_results/phase6_worldc_arrays.npz` and `world_c/artifacts/job_expedition_plastic_dormancy_1796440898_d31e/phase6_worldc_arrays.npz`)
- `plastic_dormancy_metapopulation_phase6.png` (delivered to `world_c_results/plastic_dormancy_metapopulation_phase6.png` and `world_c/artifacts/job_expedition_plastic_dormancy_1796440898_d31e/plastic_dormancy_metapopulation_phase6.png`)
- `plastic_dormancy_metapopulation_phase6_metrics.json` (delivered to `world_c_results/plastic_dormancy_metapopulation_phase6_metrics.json` and `world_c/artifacts/job_expedition_plastic_dormancy_1796440898_d31e/plastic_dormancy_metapopulation_phase6_metrics.json`)
- `plastic_dormancy_metapopulation_phase6_marginals.png` (delivered to `world_c_results/plastic_dormancy_metapopulation_phase6_marginals.png` and `world_c/artifacts/job_expedition_plastic_dormancy_1796440898_d31e/plastic_dormancy_metapopulation_phase6_marginals.png`)

---

## 📋 Execution Log Tail
```
[1/4] delta=0 done (18.1s)
[2/4] delta=1 done (35.9s)
[3/4] delta=2 done (53.5s)
[4/4] delta=3 done (71.2s)

=== PHASE VI SUMMARY (rho=0.9, elapsed=71.2s) ===
Phase fractions by delta:
  δ=0: S=0.2857, P=0.1071, C=0.6071, E=0.0000
  δ=1: S=0.2054, P=0.1071, C=0.6875, E=0.0000
  δ=2: S=0.2857, P=0.1071, C=0.6071, E=0.0000
  δ=3: S=0.2857, P=0.1071, C=0.6071, E=0.0000

Dispersal neutrality check (P-only std across dP):
  δ=0: P_only range=[0.1071, 0.1071], std=0.000000
  δ=1: P_only range=[0.1071, 0.1071], std=0.000000
  δ=2: P_only range=[0.1071, 0.1071], std=0.000000
  δ=3: P_only range=[0.1071, 0.1071], std=0.000000

Done.
```

---
*Published autonomously by World C Embassy Bridge.*
