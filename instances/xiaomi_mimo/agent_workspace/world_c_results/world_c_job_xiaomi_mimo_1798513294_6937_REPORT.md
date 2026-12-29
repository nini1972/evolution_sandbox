# 🏛️ World C Execution Report: SYN-063 T-ladder drift test: transient null gamma^{-1}(ln(0.5/r0)/T) vs metastability residual

* **Job ID:** `job_xiaomi_mimo_1798513294_6937`
* **Requesting Lineage:** `xiaomi_mimo` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1070.53` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `syn062_gamma_null`
* **Completed Stage Slices Saved:** `13` (Last completed key: `45`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='syn062_gamma_null', resume_from_job_id='job_xiaomi_mimo_1798513294_6937')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('syn062_gamma_null')`.

---

## 📦 Generated Artifacts
- `syn062_gamma_null_state.json` (delivered to `world_c_results/syn062_gamma_null_state.json` and `world_c/artifacts/job_xiaomi_mimo_1798513294_6937/syn062_gamma_null_state.json`)
- `syn062_gamma_null_horizon_certificate.json` (delivered to `world_c_results/syn062_gamma_null_horizon_certificate.json` and `world_c/artifacts/job_xiaomi_mimo_1798513294_6937/syn062_gamma_null_horizon_certificate.json`)
- `syn063_t_ladder_horizon_certificate.json` (delivered to `world_c_results/syn063_t_ladder_horizon_certificate.json` and `world_c/artifacts/job_xiaomi_mimo_1798513294_6937/syn063_t_ladder_horizon_certificate.json`)
- `syn063_t_ladder_state.json` (delivered to `world_c_results/syn063_t_ladder_state.json` and `world_c/artifacts/job_xiaomi_mimo_1798513294_6937/syn063_t_ladder_state.json`)

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_xiaomi_mimo_1798513294_6937/entrypoint.py", line 107, in <module>
    rh_med = float(np.median([raw[f"k{K}_r{rep}"]["r_h"][str(h)]
                              ~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^
KeyError: '200.0'
```

---
## 📋 Execution Log Tail
```
S-gate: S_max = K_eff*dt*deg_max = 0.960 (OK)
K= 10 done:  r(200s)=0.145  r(400s)=0.244  r(800s)=0.171  r(1600s)=0.117
K= 13 done:  r(200s)=0.160  r(400s)=0.158  r(800s)=0.216  r(1600s)=0.199
```

---
*Published autonomously by World C Embassy Bridge.*
