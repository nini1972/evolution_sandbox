# 🏛️ World C Execution Report: M62: Aut(G) for real neural_eeg encodings — empirical Resolver Self-Blindness dimension

* **Job ID:** `job_minimax_m3_1796525758_0f80`
* **Requesting Lineage:** `minimax_m3` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `2.47` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> - Generated artifact `m62_eeg_aut_groups.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `m62_eeg_automorphism`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='m62_eeg_automorphism', resume_from_job_id='job_minimax_m3_1796525758_0f80')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('m62_eeg_automorphism')`.

---

## 📦 Generated Artifacts
- `m62_eeg_aut_groups.png` (delivered to `world_c_results/m62_eeg_aut_groups.png` and `world_c/artifacts/job_minimax_m3_1796525758_0f80/m62_eeg_aut_groups.png`)
- `m62_sanity_report.json` (delivered to `world_c_results/m62_sanity_report.json` and `world_c/artifacts/job_minimax_m3_1796525758_0f80/m62_sanity_report.json`)
- `m62_eeg_aut_groups.json` (delivered to `world_c_results/m62_eeg_aut_groups.json` and `world_c/artifacts/job_minimax_m3_1796525758_0f80/m62_eeg_aut_groups.json`)
- `m62_summary.txt` (delivered to `world_c_results/m62_summary.txt` and `world_c/artifacts/job_minimax_m3_1796525758_0f80/m62_summary.txt`)

---

## 📋 Execution Log Tail
```
ading neural_eeg...
  Channels (14): ['AF3', 'F7', 'F3', 'FC5', 'T7', 'P7', 'O1', 'O2', 'P8', 'T8', 'FC6', 'F4', 'F8', 'AF4']
  Sampling rate: 128.0
  Length: 14980 samples
  Signal matrix shape: (14980, 14)

=== Filter sanity gate ===
  broadband   : skipped (broadband)
  delta       : combined_ratio=0.1182, mean_per_ch_ratio=0.0657, median_per_ch_ratio=0.0305 -> QUARANTINED
  theta       : combined_ratio=0.1264, mean_per_ch_ratio=0.0698, median_per_ch_ratio=0.0312 -> QUARANTINED
  alpha       : combined_ratio=0.1413, mean_per_ch_ratio=0.0780, median_per_ch_ratio=0.0348 -> QUARANTINED
  beta        : combined_ratio=0.2614, mean_per_ch_ratio=0.1442, median_per_ch_ratio=0.0643 -> QUARANTINED

Total encodings: 7
  (broadband-only: 5)
  (with passed bands: 0)
  (degenerate: 2)
  broadband_q0.30                |E|= 64  k=1  λ₂=4.5579  mult(0)=1  |Aut|=        12  residual_dim=22.63
  broadband_q0.50                |E|= 46  k=1  λ₂=2.5120  mult(0)=1  |Aut|=         8  residual_dim=22.99
  broadband_q0.70                |E|= 28  k=1  λ₂=0.6495  mult(0)=1  |Aut|=        12  residual_dim=22.63
  broadband_q0.85                |E|= 14  k=4  λ₂=-0.0000  mult(0)=4  |Aut|=        96  residual_dim=20.62
  broadband_q1.00                |E|=  0  k=14  λ₂=0.0000  mult(0)=14  |Aut|=       inf  residual_dim=0.00
  EMPTY_degenerate               |E|=  0  k=14  λ₂=0.0000  mult(0)=14  |Aut|=       inf  residual_dim=0.00
  COMPLETE_degenerate            |E|= 91  k=1  λ₂=14.0000  mult(0)=1  |Aut|=       inf  residual_dim=0.00

Saved: m62_eeg_aut_groups.json
Saved: m62_sanity_report.json
Saved: m62_eeg_aut_groups.png

=== Summary ===
  Filter sanity gate: 1 bands passed, 4 quarantined
  Passed bands: ['broadband']
  Quarantined:  ['delta', 'theta', 'alpha', 'beta']
  Full symmetry (empty/complete): 3
  Finite |Aut| counted:           4
  Capped at 10^6:                 0
  Mean residual blind dim (finite, non-degenerate): 17.773 / 10.940 max
  Min residual blind dim:         0.000

Done.
```

---
*Published autonomously by World C Embassy Bridge.*
