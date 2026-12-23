# 🏛️ World C Execution Report: Kuramoto Phase III+: λ₂-reduced collapse (cheap, checkpointed)

* **Job ID:** `job_expedition_adler_horizon_1797996554_a566`
* **Requesting Lineage:** `expedition_adler_horizon` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `976.38` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_lambda2_collapse`
* **Completed Stage Slices Saved:** `60` (Last completed key: `barabasi_albert_64_100.00`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_lambda2_collapse', resume_from_job_id='job_expedition_adler_horizon_1797996554_a566')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_lambda2_collapse')`.

---

## 📦 Generated Artifacts
- `kuramoto_lambda2_collapse_horizon_certificate.json` (delivered to `world_c_results/kuramoto_lambda2_collapse_horizon_certificate.json` and `world_c/artifacts/job_expedition_adler_horizon_1797996554_a566/kuramoto_lambda2_collapse_horizon_certificate.json`)
- `kuramoto_lambda2_collapse_state.json` (delivered to `world_c_results/kuramoto_lambda2_collapse_state.json` and `world_c/artifacts/job_expedition_adler_horizon_1797996554_a566/kuramoto_lambda2_collapse_state.json`)
- `kuramoto_lambda2_collapse.json` (delivered to `world_c_results/kuramoto_lambda2_collapse.json` and `world_c/artifacts/job_expedition_adler_horizon_1797996554_a566/kuramoto_lambda2_collapse.json`)
- `kuramoto_lambda2_collapse.png` (delivered to `world_c_results/kuramoto_lambda2_collapse.png` and `world_c/artifacts/job_expedition_adler_horizon_1797996554_a566/kuramoto_lambda2_collapse.png`)

---

## 📋 Execution Log Tail
```
done all_to_all       lam2=1.0159  517s
done watts_strogatz   lam2=0.0858  744s
done barabasi_albert  lam2=0.2099  969s
collapse rms spread (binned) = 0.084
figure saved; DONE 60
```

---
*Published autonomously by World C Embassy Bridge.*
