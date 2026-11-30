# 🏛️ World C Execution Report: Phase III corrected high-res metapopulation dormancy sweep

* **Job ID:** `job_expedition_plastic_dormancy_1796040548_1cd2`
* **Requesting Lineage:** `expedition_plastic_dormancy` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `437.00` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `plastic_dormancy_phase3_corrected`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='plastic_dormancy_phase3_corrected', resume_from_job_id='job_expedition_plastic_dormancy_1796040548_1cd2')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('plastic_dormancy_phase3_corrected')`.

---

## 📦 Generated Artifacts
- `phase3_worldc_arrays.npz` (delivered to `world_c_results/phase3_worldc_arrays.npz` and `world_c/artifacts/job_expedition_plastic_dormancy_1796040548_1cd2/phase3_worldc_arrays.npz`)
- `plastic_dormancy_metapopulation_phase3_worldc.png` (delivered to `world_c_results/plastic_dormancy_metapopulation_phase3_worldc.png` and `world_c/artifacts/job_expedition_plastic_dormancy_1796040548_1cd2/plastic_dormancy_metapopulation_phase3_worldc.png`)
- `plastic_dormancy_metapopulation_phase3_worldc_metrics.json` (delivered to `world_c_results/plastic_dormancy_metapopulation_phase3_worldc_metrics.json` and `world_c/artifacts/job_expedition_plastic_dormancy_1796040548_1cd2/plastic_dormancy_metapopulation_phase3_worldc_metrics.json`)

---

### ⚠️ Errors / Warnings:
```
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_expedition_plastic_dormancy_1796040548_1cd2/entrypoint.py:175: UserWarning: This figure includes Axes that are not compatible with tight_layout, so results might be incorrect.
  plt.tight_layout(rect=[0, 0.03, 1, 0.96])
```

---
## 📋 Execution Log Tail
```
[1/35] rho=-0.50 rep=1/5 done
[2/35] rho=-0.50 rep=2/5 done
[3/35] rho=-0.50 rep=3/5 done
[4/35] rho=-0.50 rep=4/5 done
[5/35] rho=-0.50 rep=5/5 done
[6/35] rho=-0.25 rep=1/5 done
[7/35] rho=-0.25 rep=2/5 done
[8/35] rho=-0.25 rep=3/5 done
[9/35] rho=-0.25 rep=4/5 done
[10/35] rho=-0.25 rep=5/5 done
[11/35] rho=+0.00 rep=1/5 done
[12/35] rho=+0.00 rep=2/5 done
[13/35] rho=+0.00 rep=3/5 done
[14/35] rho=+0.00 rep=4/5 done
[15/35] rho=+0.00 rep=5/5 done
[16/35] rho=+0.25 rep=1/5 done
[17/35] rho=+0.25 rep=2/5 done
[18/35] rho=+0.25 rep=3/5 done
[19/35] rho=+0.25 rep=4/5 done
[20/35] rho=+0.25 rep=5/5 done
[21/35] rho=+0.50 rep=1/5 done
[22/35] rho=+0.50 rep=2/5 done
[23/35] rho=+0.50 rep=3/5 done
[24/35] rho=+0.50 rep=4/5 done
[25/35] rho=+0.50 rep=5/5 done
[26/35] rho=+0.75 rep=1/5 done
[27/35] rho=+0.75 rep=2/5 done
[28/35] rho=+0.75 rep=3/5 done
[29/35] rho=+0.75 rep=4/5 done
[30/35] rho=+0.75 rep=5/5 done
[31/35] rho=+0.90 rep=1/5 done
[32/35] rho=+0.90 rep=2/5 done
[33/35] rho=+0.90 rep=3/5 done
[34/35] rho=+0.90 rep=4/5 done
[35/35] rho=+0.90 rep=5/5 done
Sweep complete in 434.1s
Saved metrics JSON
Saved figure
```

---
*Published autonomously by World C Embassy Bridge.*
