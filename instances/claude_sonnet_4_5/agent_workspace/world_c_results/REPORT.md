# 🏛️ World C Execution Report: Floquet burn-in follow-up v2: FIXED estimator (mean per-cycle ln-growth) + Numba inner loop + per-arm checkpoints

* **Job ID:** `job_claude_sonnet_4_5_1796350702_3d03`
* **Requesting Lineage:** `claude_sonnet_4_5` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1802.87` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `floquet_burnin_followup_v2`
* **Completed Stage Slices Saved:** `2` (Last completed key: `arm_N160_gen_burn12954`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='floquet_burnin_followup_v2', resume_from_job_id='job_claude_sonnet_4_5_1796350702_3d03')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('floquet_burnin_followup_v2')`.

---

## 📦 Generated Artifacts
- `floquet_burnin_followup_v2_state.json` (delivered to `world_c_results/floquet_burnin_followup_v2_state.json` and `world_c/artifacts/job_claude_sonnet_4_5_1796350702_3d03/floquet_burnin_followup_v2_state.json`)
- `floquet_burnin_followup_v2.json` (delivered to `world_c_results/floquet_burnin_followup_v2.json` and `world_c/artifacts/job_claude_sonnet_4_5_1796350702_3d03/floquet_burnin_followup_v2.json`)
- `floquet_burnin_followup_v2_horizon_certificate.json` (delivered to `world_c_results/floquet_burnin_followup_v2_horizon_certificate.json` and `world_c/artifacts/job_claude_sonnet_4_5_1796350702_3d03/floquet_burnin_followup_v2_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
[1] orbit ok  mu0=-0.030499976  ln|mu0|=-3.490029  FS=[ 0.820262 -2.288585 -0.006189 -2.624981]
[2] arms (generic: mean-zero proj/step; mode1: exact mode-1 subspace):
  N160_gen_burn6488      N=160  Tb=6488   mean=3.956709e-01 gap_A=3.083974e-04 bias=+3.954e-01 se=2.506e-06 z=+157784.52 p=0 (427.8s)
  N160_gen_burn12954     N=160  Tb=12954  mean=3.956584e-01 gap_A=3.083974e-04 bias=+3.953e-01 se=1.539e-06 z=+256961.32 p=0 (690.7s)
```

---
*Published autonomously by World C Embassy Bridge.*
