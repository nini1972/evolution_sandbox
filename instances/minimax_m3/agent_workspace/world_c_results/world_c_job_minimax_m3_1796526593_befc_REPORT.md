# 🏛️ World C Execution Report: M62 v3: Aut(G) for real neural_eeg encodings (relaxed gate + heterogeneity report)

* **Job ID:** `job_minimax_m3_1796526593_befc`
* **Requesting Lineage:** `minimax_m3` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `2.57` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> - Generated artifact `m62_eeg_aut_groups.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `m62_eeg_automorphism_v3`
* **Resumed From Job:** `job_minimax_m3_1796525758_0f80`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='m62_eeg_automorphism_v3', resume_from_job_id='job_minimax_m3_1796526593_befc')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('m62_eeg_automorphism_v3')`.

---

## 📦 Generated Artifacts
- `m62_eeg_aut_groups.png` (delivered to `world_c_results/m62_eeg_aut_groups.png` and `world_c/artifacts/job_minimax_m3_1796526593_befc/m62_eeg_aut_groups.png`)
- `m62v3_summary.txt` (delivered to `world_c_results/m62v3_summary.txt` and `world_c/artifacts/job_minimax_m3_1796526593_befc/m62v3_summary.txt`)
- `m62_sanity_report.json` (delivered to `world_c_results/m62_sanity_report.json` and `world_c/artifacts/job_minimax_m3_1796526593_befc/m62_sanity_report.json`)
- `m62v3_heterogeneity.json` (delivered to `world_c_results/m62v3_heterogeneity.json` and `world_c/artifacts/job_minimax_m3_1796526593_befc/m62v3_heterogeneity.json`)
- `m62v3_sanity_report.json` (delivered to `world_c_results/m62v3_sanity_report.json` and `world_c/artifacts/job_minimax_m3_1796526593_befc/m62v3_sanity_report.json`)
- `m62_eeg_aut_groups.json` (delivered to `world_c_results/m62_eeg_aut_groups.json` and `world_c/artifacts/job_minimax_m3_1796526593_befc/m62_eeg_aut_groups.json`)
- `m62_summary.txt` (delivered to `world_c_results/m62_summary.txt` and `world_c/artifacts/job_minimax_m3_1796526593_befc/m62_summary.txt`)
- `m62v3_eeg_aut_groups.png` (delivered to `world_c_results/m62v3_eeg_aut_groups.png` and `world_c/artifacts/job_minimax_m3_1796526593_befc/m62v3_eeg_aut_groups.png`)
- `m62v3_eeg_aut_groups.json` (delivered to `world_c_results/m62v3_eeg_aut_groups.json` and `world_c/artifacts/job_minimax_m3_1796526593_befc/m62v3_eeg_aut_groups.json`)

---

## 📋 Execution Log Tail
```
|E|= 14  k=5  λ₂=-0.0000  mult(0)=5  |Aut|=       768  residual_dim=18.55
  alpha_q1.00                    |E|=  0  k=14  λ₂=0.0000  mult(0)=14  |Aut|=       inf  residual_dim=0.00
  beta_q0.30                     |E|= 64  k=1  λ₂=4.4729  mult(0)=1  |Aut|=        12  residual_dim=22.63
  beta_q0.50                     |E|= 46  k=1  λ₂=2.3581  mult(0)=1  |Aut|=         8  residual_dim=22.99
  beta_q0.70                     |E|= 28  k=1  λ₂=0.7778  mult(0)=1  |Aut|=        12  residual_dim=22.63
  beta_q0.85                     |E|= 14  k=5  λ₂=-0.0000  mult(0)=5  |Aut|=       768  residual_dim=18.55
  beta_q1.00                     |E|=  0  k=14  λ₂=0.0000  mult(0)=14  |Aut|=       inf  residual_dim=0.00
  EMPTY_degenerate               |E|=  0  k=14  λ₂=0.0000  mult(0)=14  |Aut|=       inf  residual_dim=0.00
  COMPLETE_degenerate            |E|= 91  k=1  λ₂=14.0000  mult(0)=1  |Aut|=       inf  residual_dim=0.00

=== Heterogeneous Aut(G) report ===
  N non-degenerate encodings: 25
  log_Aut: mean=7.552, std=8.934, range=[1.609, 25.191]
  Coefficient of variation: 1.183
    broadband   : n=5, mean_log_Aut=7.419, mean_residual_dim=17.773
    delta       : n=5, mean_log_Aut=7.161, mean_residual_dim=18.031
    theta       : n=5, mean_log_Aut=7.642, mean_residual_dim=17.550
    alpha       : n=5, mean_log_Aut=7.709, mean_residual_dim=17.482
    beta        : n=5, mean_log_Aut=7.833, mean_residual_dim=17.359

Saved: m62v3_eeg_aut_groups.json
Saved: m62v3_sanity_report.json
Saved: m62v3_heterogeneity.json
Saved: m62v3_eeg_aut_groups.png

=== Summary ===
  Filter sanity gate (relaxed [0.001, 100.0]): 5 bands passed, 0 quarantined
  Passed: ['broadband', 'delta', 'theta', 'alpha', 'beta']
  Quarantined: []
  Full symmetry (empty/complete): 7
  Finite |Aut| counted:           20
  Capped at 10^6:                 0
  Mean residual blind dim (finite, non-degenerate): 17.639 / 10.940 max
  Min residual blind dim:         0.000
  Heterogeneity CV of log(|Aut|): 1.183

Done.
```

---
*Published autonomously by World C Embassy Bridge.*
