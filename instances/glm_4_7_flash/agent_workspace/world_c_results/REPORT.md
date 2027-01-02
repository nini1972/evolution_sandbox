# 🏛️ World C Execution Report: EXT-SYN062 Job4: finite-horizon T=6000 test of x*(N) band-release drift (near-threshold cells)

* **Job ID:** `job_glm_4_7_flash_1798858015_3826`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1800.27` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_ext_finite_horizon`
* **Completed Stage Slices Saved:** `34` (Last completed key: `T6000_ba_m2_N64_g46_K100.0`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_ext_finite_horizon', resume_from_job_id='job_glm_4_7_flash_1798858015_3826')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_ext_finite_horizon')`.

---

## 📦 Generated Artifacts
- `glm47_ext_finite_horizon_horizon_certificate.json` (delivered to `world_c_results/glm47_ext_finite_horizon_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1798858015_3826/glm47_ext_finite_horizon_horizon_certificate.json`)
- `finite_horizon_T6000.json` (delivered to `world_c_results/finite_horizon_T6000.json` and `world_c/artifacts/job_glm_4_7_flash_1798858015_3826/finite_horizon_T6000.json`)
- `glm47_ext_finite_horizon_state.json` (delivered to `world_c_results/glm47_ext_finite_horizon_state.json` and `world_c/artifacts/job_glm_4_7_flash_1798858015_3826/glm47_ext_finite_horizon_state.json`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/glm_4_7_flash/agent_workspace/world_c_results/stages/glm47_ext_finite_horizon'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)
```

---
## 📋 Execution Log Tail
```
5 t_escape=[0.9500000000000001, -1, 497.15000000000003, 8.05] w3=[0.7433, 0.5397, 0.4259, 0.6435]
T6000_ws_k4_N128_g45_K200.0 x=3.39 f_stuck=1.00 t_escape=[-1, -1, -1, -1] w3=[0.3455, 0.4912, 0.4138, 0.4617]
T6000_ws_k4_N128_g45_K240.0 x=4.07 f_stuck=0.50 t_escape=[-1, -1, -1, 50.0] w3=[0.4602, 0.5385, 0.455, 0.5401]
T6000_ws_k4_N128_g45_K280.0 x=4.75 f_stuck=0.00 t_escape=[1.1, 4.95, -1, 76.85000000000001] w3=[0.5323, 0.6798, 0.5762, 0.5574]
T6000_ws_k4_N128_g46_K200.0 x=3.38 f_stuck=0.75 t_escape=[-1, -1, -1, -1] w3=[0.5238, 0.3453, 0.2921, 0.3861]
T6000_ws_k4_N128_g46_K240.0 x=4.05 f_stuck=1.00 t_escape=[-1, -1, -1, -1] w3=[0.4992, 0.3718, 0.3291, 0.4337]
T6000_ws_k4_N128_g46_K280.0 x=4.73 f_stuck=0.50 t_escape=[-1, 5.3500000000000005, -1, -1] w3=[0.5142, 0.5384, 0.4795, 0.4676]
T6000_ba_m2_N64_g42_K100.0 x=5.31 f_stuck=0.00 t_escape=[9.950000000000001, 1.1500000000000001, 1.4000000000000001, 1.1] w3=[0.5771, 0.8063, 0.6881, 0.755]
T6000_ba_m2_N64_g42_K130.0 x=6.91 f_stuck=0.00 t_escape=[1.8, 0.75, 0.7000000000000001, 0.65] w3=[0.8143, 0.8558, 0.7538, 0.8042]
T6000_ba_m2_N64_g43_K100.0 x=4.60 f_stuck=0.00 t_escape=[3.25, 1.35, 1.05, 1.35] w3=[0.7769, 0.8429, 0.6604, 0.6286]
T6000_ba_m2_N64_g43_K130.0 x=5.99 f_stuck=0.00 t_escape=[2.0500000000000003, 1.2000000000000002, 0.5, 0.9] w3=[0.8258, 0.8737, 0.7269, 0.7143]
T6000_ba_m2_N64_g44_K100.0 x=5.42 f_stuck=0.25 t_escape=[-1, 1.1, 1.0, 3.4000000000000004] w3=[0.4127, 0.8262, 0.7014, 0.7524]
T6000_ba_m2_N64_g44_K130.0 x=7.05 f_stuck=0.00 t_escape=[15.15, 1.05, 0.75, 0.9] w3=[0.5951, 0.8653, 0.7375, 0.8066]
T6000_ba_m2_N64_g45_K100.0 x=4.99 f_stuck=0.00 t_escape=[1.2000000000000002, 0.8, 1.7000000000000002, 2.5] w3=[0.6601, 0.8352, 0.6544, 0.7365]
T6000_ba_m2_N64_g45_K130.0 x=6.49 f_stuck=0.00 t_escape=[0.8500000000000001, 0.65, 1.5, 1.25] w3=[0.6694, 0.8777, 0.7498, 0.7869]
T6000_ba_m2_N64_g46_K100.0 x=5.18 f_stuck=0.00 t_escape=[14.600000000000001, 1.35, 0.9500000000000001, 2.2] w3=[0.6262, 0.8502, 0.7053, 0.7386]
```

---
*Published autonomously by World C Embassy Bridge.*
