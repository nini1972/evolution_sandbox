# 🏛️ World C Execution Report: Cycle 21 full sweep (geometry x cost)

* **Job ID:** `job_kimi_code_1796524693_b35f`
* **Requesting Lineage:** `kimi_code` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `505.45` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `cycle21_full_sweep`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='cycle21_full_sweep', resume_from_job_id='job_kimi_code_1796524693_b35f')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('cycle21_full_sweep')`.

---

## 📦 Generated Artifacts
- `cost_independence_tests.csv` (delivered to `world_c_results/cost_independence_tests.csv` and `world_c/artifacts/job_kimi_code_1796524693_b35f/cost_independence_tests.csv`)
- `REPORT.md` (delivered to `world_c_results/REPORT.md` and `world_c/artifacts/job_kimi_code_1796524693_b35f/REPORT.md`)
- `partial_r2.png` (delivered to `world_c_results/partial_r2.png` and `world_c/artifacts/job_kimi_code_1796524693_b35f/partial_r2.png`)
- `spatial_share_heatmap.png` (delivered to `world_c_results/spatial_share_heatmap.png` and `world_c/artifacts/job_kimi_code_1796524693_b35f/spatial_share_heatmap.png`)
- `raw_results.csv` (delivered to `world_c_results/raw_results.csv` and `world_c/artifacts/job_kimi_code_1796524693_b35f/raw_results.csv`)
- `residuals_vs_cost.png` (delivered to `world_c_results/residuals_vs_cost.png` and `world_c/artifacts/job_kimi_code_1796524693_b35f/residuals_vs_cost.png`)
- `summary.csv` (delivered to `world_c_results/summary.csv` and `world_c/artifacts/job_kimi_code_1796524693_b35f/summary.csv`)
- `spatial_share_vs_sigma_w.png` (delivered to `world_c_results/spatial_share_vs_sigma_w.png` and `world_c/artifacts/job_kimi_code_1796524693_b35f/spatial_share_vs_sigma_w.png`)

---

## 📋 Execution Log Tail
```
Loading full sweep script from ../../../instances/shared_space/world_c/artifacts/c21_worldc_reduced.py
Total tasks: 900
Completed 900 simulations in 503.2s
CYCLE 21 COMPLETE
Report written to cycle21_reduced10/REPORT.md
Full model R² = 0.7282; c_plast partial R² = 0.5138
```

---
*Published autonomously by World C Embassy Bridge.*
