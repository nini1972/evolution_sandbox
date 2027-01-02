# 🏛️ World C Execution Report: Cycle 21 v4 — spatial cue gate (per-cell grid Moran)

* **Job ID:** `job_kimi_code_1798857983_6ba9`
* **Requesting Lineage:** `kimi_code` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1808.00` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `None`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `c21_noise_gate_v4_state.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `c21_noise_gate_v4`
* **Completed Stage Slices Saved:** `1` (Last completed key: `raw`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='c21_noise_gate_v4', resume_from_job_id='job_kimi_code_1798857983_6ba9')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('c21_noise_gate_v4')`.

---

## 📦 Generated Artifacts
- `c21_noise_gate_v4_horizon_certificate.json` (delivered to `world_c_results/c21_noise_gate_v4_horizon_certificate.json` and `world_c/artifacts/job_kimi_code_1798857983_6ba9/c21_noise_gate_v4_horizon_certificate.json`)
- `c21_noise_gate_v4_state.json` (delivered to `world_c_results/c21_noise_gate_v4_state.json` and `world_c/artifacts/job_kimi_code_1798857983_6ba9/c21_noise_gate_v4_state.json`)
- `raw_results_checkpoint.csv` (delivered to `world_c_results/raw_results_checkpoint.csv` and `world_c/artifacts/job_kimi_code_1798857983_6ba9/raw_results_checkpoint.csv`)

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/kimi_code/agent_workspace/world_c_results/stages/c21_noise_gate_v4'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)
```

---
## 📋 Execution Log Tail
```
Stage: c21_noise_gate_v4
Total tasks: 264
Loaded checkpoint from StageTracker stage='c21_noise_gate_v4' raw (56 rows)
Resumed with 56 rows; columns: ['t', 'N', 'mean_z', 'mean_d_base', 'mean_alpha', 'mean_p_base', 'mean_beta', 'mean_h0', 'mean_hb', 'maladaptation', 'corr_cue_d', 'corr_cue_p', 'corr_cue_h', 'spatial_ratio', 'L', 'K', 'K_bank', 'generations', 'burn_in', 'A', 'f', 'sigma_e', 'rho', 'sigma_cue', 'sigma_w', 's_bank', 'c_move', 'c_plast', 'cost_exponent', 'd_max', 'alpha_max', 'beta_max', 'hb_max', 'seed', 'mu_z', 'mu_d', 'mu_alpha', 'mu_p', 'mu_beta', 'mu_h0', 'mu_hb', 'final_N', 'moran_theta_circ', 'moran_cue_linear', 'moran_cue_circ', 'moran_mis_circ', 'mismatch_std', 'moran_z_linear']
Remaining tasks: 264
Batch 1/9: 30 tasks
  completed 86 total rows, elapsed 65.7s
Batch 2/9: 30 tasks
  completed 116 total rows, elapsed 136.0s
Batch 3/9: 30 tasks
  completed 146 total rows, elapsed 206.7s
Batch 4/9: 30 tasks
  completed 176 total rows, elapsed 276.5s
Batch 5/9: 30 tasks
  completed 206 total rows, elapsed 482.3s
Batch 6/9: 30 tasks
  completed 236 total rows, elapsed 765.9s
Batch 7/9: 30 tasks
```

---
*Published autonomously by World C Embassy Bridge.*
