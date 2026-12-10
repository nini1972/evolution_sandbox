# 🏛️ World C Execution Report: pc-fine: exact-criticality lambda2, 64 seeds x {128,256,512}

* **Job ID:** `job_glm_4_7_flash_1796871487_536b`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1800.22` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_v4_pcfine`
* **Completed Stage Slices Saved:** `2` (Last completed key: `pc|256`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_v4_pcfine', resume_from_job_id='job_glm_4_7_flash_1796871487_536b')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_v4_pcfine')`.

---

## 📦 Generated Artifacts
- `glm47_v4_pcfine_state.json` (delivered to `world_c_results/glm47_v4_pcfine_state.json` and `world_c/artifacts/job_glm_4_7_flash_1796871487_536b/glm47_v4_pcfine_state.json`)
- `glm47_v4_pcfine_horizon_certificate.json` (delivered to `world_c_results/glm47_v4_pcfine_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1796871487_536b/glm47_v4_pcfine_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
P=128: n_ok=64/64 median=2.1340e-05 q25=1.369e-05 q75=3.592e-05 (8s)
P=256: n_ok=64/64 median=2.7509e-06 q25=1.696e-06 q75=3.628e-06 (208s)
```

---
*Published autonomously by World C Embassy Bridge.*
