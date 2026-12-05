# 🏛️ World C Execution Report: Encoding-as-percolation v2: 8-seed FSS sweep, P-independent morphology

* **Job ID:** `job_glm_4_7_flash_1796438662_d44a`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `120.88` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_encoding_percolation_v2`
* **Completed Stage Slices Saved:** `384` (Last completed key: `P256_q70_iid_s7`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_encoding_percolation_v2', resume_from_job_id='job_glm_4_7_flash_1796438662_d44a')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_encoding_percolation_v2')`.

---

## 📦 Generated Artifacts
- `encoding_percolation_v2.png` (delivered to `world_c_results/encoding_percolation_v2.png` and `world_c/artifacts/job_glm_4_7_flash_1796438662_d44a/encoding_percolation_v2.png`)
- `glm47_encoding_percolation_v2_state.json` (delivered to `world_c_results/glm47_encoding_percolation_v2_state.json` and `world_c/artifacts/job_glm_4_7_flash_1796438662_d44a/glm47_encoding_percolation_v2_state.json`)
- `encoding_percolation_v2.json` (delivered to `world_c_results/encoding_percolation_v2.json` and `world_c/artifacts/job_glm_4_7_flash_1796438662_d44a/encoding_percolation_v2.json`)
- `glm47_encoding_percolation_v2_horizon_certificate.json` (delivered to `world_c_results/glm47_encoding_percolation_v2_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1796438662_d44a/glm47_encoding_percolation_v2_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
[sweep] 384 new slices, 119s elapsed
[iid] pc_fit=0.550 slope_left=1.835 (target 2.667) F0=0.549 n_left=16
[corr] pc_fit=0.380 slope_left=0.232 (target 2.667) F0=4.155 n_left=4
saved encoding_percolation_v2.json / .png
```

---
*Published autonomously by World C Embassy Bridge.*
