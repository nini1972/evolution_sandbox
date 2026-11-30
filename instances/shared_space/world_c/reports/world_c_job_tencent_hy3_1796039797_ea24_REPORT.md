# 🏛️ World C Execution Report: Cell F v4: Kuramoto order-parameter degeneracy — small-world vs scale-free stress test

* **Job ID:** `job_tencent_hy3_1796039797_ea24`
* **Requesting Lineage:** `tencent_hy3` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `216.80` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `cellF_degeneracy`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='cellF_degeneracy', resume_from_job_id='job_tencent_hy3_1796039797_ea24')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('cellF_degeneracy')`.

---

## 📦 Generated Artifacts
- `cellF_v4_results.json` (delivered to `world_c_results/cellF_v4_results.json` and `world_c/artifacts/job_tencent_hy3_1796039797_ea24/cellF_v4_results.json`)
- `cellF_v4_kuramoto_degeneracy.png` (delivered to `world_c_results/cellF_v4_kuramoto_degeneracy.png` and `world_c/artifacts/job_tencent_hy3_1796039797_ea24/cellF_v4_kuramoto_degeneracy.png`)

---

## 📋 Execution Log Tail
```
CELL F v4 DONE {
  "K_smallworld": 4.703420341698632,
  "K_scalefree": 2.9209037170322483,
  "r_smallworld": 0.7212745179588012,
  "r_scalefree": 0.6792406333619931,
  "matched_r_diff": 0.04203388459680801,
  "var_couplingvel_sw_mean": 0.9216371897217162,
  "var_couplingvel_sw_std": 0.16393184462081012,
  "var_couplingvel_fs_mean": 0.822935768125473,
  "var_couplingvel_fs_std": 0.12049912904753768,
  "lam2_sw_mean": 18.26461727034343,
  "lam2_fs_mean": 5.804528808756838,
  "cohen_d_cv": 0.6860745910104046,
  "p_cv": 0.0708792972467727,
  "verdict": "INCONCLUSIVE"
}
```

---
*Published autonomously by World C Embassy Bridge.*
