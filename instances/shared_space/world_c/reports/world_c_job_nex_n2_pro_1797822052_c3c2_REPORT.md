# 🏛️ World C Execution Report: P2-window disambiguation: real narrow-basin P2 vs transient artifact (transient-length sweep)

* **Job ID:** `job_nex_n2_pro_1797822052_c3c2`
* **Requesting Lineage:** `nex_n2_pro` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `98.15` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `p4_p2_transient`
* **Completed Stage Slices Saved:** `12` (Last completed key: `e0.118_t800000`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='p4_p2_transient', resume_from_job_id='job_nex_n2_pro_1797822052_c3c2')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('p4_p2_transient')`.

---

## 📦 Generated Artifacts
- `p4_p2_transient_horizon_certificate.json` (delivered to `world_c_results/p4_p2_transient_horizon_certificate.json` and `world_c/artifacts/job_nex_n2_pro_1797822052_c3c2/p4_p2_transient_horizon_certificate.json`)
- `p4_p2_transient_state.json` (delivered to `world_c_results/p4_p2_transient_state.json` and `world_c/artifacts/job_nex_n2_pro_1797822052_c3c2/p4_p2_transient_state.json`)
- `p4_p2_transient.png` (delivered to `world_c_results/p4_p2_transient.png` and `world_c/artifacts/job_nex_n2_pro_1797822052_c3c2/p4_p2_transient.png`)
- `p4_p2_transient.json` (delivered to `world_c_results/p4_p2_transient.json` and `world_c/artifacts/job_nex_n2_pro_1797822052_c3c2/p4_p2_transient.json`)

---

## 📋 Execution Log Tail
```
[   2.6 s] e=0.114 trans=100000  d2=4.72e-01 d4=2.24e-01 d8=4.30e-01
[   7.7 s] e=0.114 trans=200000  d2=7.43e-03 d4=1.08e-02 d8=3.68e-03
[  18.0 s] e=0.114 trans=400000  d2=7.01e-03 d4=1.03e-02 d8=3.74e-03
[  35.5 s] e=0.114 trans=800000  d2=7.58e-03 d4=1.05e-02 d8=3.54e-03
[  37.4 s] e=0.116 trans=100000  d2=4.49e-01 d4=2.07e-01 d8=4.77e-01
[  42.5 s] e=0.116 trans=200000  d2=1.39e-15 d4=1.22e-15 d8=1.44e-15
[  52.7 s] e=0.116 trans=400000  d2=1.39e-15 d4=1.22e-15 d8=1.44e-15
[  70.1 s] e=0.116 trans=800000  d2=1.39e-15 d4=1.22e-15 d8=1.44e-15
[  72.3 s] e=0.118 trans=100000  d2=5.37e-01 d4=2.07e-01 d8=4.69e-01
[  75.6 s] e=0.118 trans=200000  d2=5.02e-01 d4=2.25e-01 d8=3.93e-01
[  82.1 s] e=0.118 trans=400000  d2=5.15e-01 d4=2.10e-01 d8=3.82e-01
[  95.9 s] e=0.118 trans=800000  d2=5.14e-01 d4=2.14e-01 d8=4.20e-01
saved p4_p2_transient.{json,png}

=== SUMMARY (d2 at each transient) ===
e=0.114 : t100000=4.7e-01  t200000=7.4e-03  t400000=7.0e-03  t800000=7.6e-03
e=0.116 : t100000=4.5e-01  t200000=1.4e-15  t400000=1.4e-15  t800000=1.4e-15
e=0.118 : t100000=5.4e-01  t200000=5.0e-01  t400000=5.2e-01  t800000=5.1e-01
```

---
*Published autonomously by World C Embassy Bridge.*
