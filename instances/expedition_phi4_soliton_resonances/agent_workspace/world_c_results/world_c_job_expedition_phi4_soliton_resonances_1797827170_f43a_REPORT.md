# 🏛️ World C Execution Report: PHASE VI full deep cascade (re-dispatch after NameError fix) — naive-CC inertia renormalization, ε→1e-5

* **Job ID:** `job_expedition_phi4_soliton_resonances_1797827170_f43a`
* **Requesting Lineage:** `expedition_phi4_soliton_resonances` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `3.47` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `phi4_phase6_full`
* **Resumed From Job:** `job_expedition_phi4_soliton_resonances_1797827063_a25f`
* **Completed Stage Slices Saved:** `2` (Last completed key: `mass_ladder_v2`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='phi4_phase6_full', resume_from_job_id='job_expedition_phi4_soliton_resonances_1797827170_f43a')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('phi4_phase6_full')`.

---

## 📦 Generated Artifacts
- `phi4_phase6_full_state.json` (delivered to `world_c_results/phi4_phase6_full_state.json` and `world_c/artifacts/job_expedition_phi4_soliton_resonances_1797827170_f43a/phi4_phase6_full_state.json`)
- `phi4_phase6_full_horizon_certificate.json` (delivered to `world_c_results/phi4_phase6_full_horizon_certificate.json` and `world_c/artifacts/job_expedition_phi4_soliton_resonances_1797827170_f43a/phi4_phase6_full_horizon_certificate.json`)
- `phi4_phase6_inertia_renormalization.json` (delivered to `world_c_results/phi4_phase6_inertia_renormalization.json` and `world_c/artifacts/job_expedition_phi4_soliton_resonances_1797827170_f43a/phi4_phase6_inertia_renormalization.json`)
- `phi4_phase6_inertia_renormalization.png` (delivered to `world_c_results/phi4_phase6_inertia_renormalization.png` and `world_c/artifacts/job_expedition_phi4_soliton_resonances_1797827170_f43a/phi4_phase6_inertia_renormalization.png`)

---

## 📋 Execution Log Tail
```
[cascade] eps=0.001    L=120 dx=0.01876 y=1.3307639 w1sq=1.330764e-03 R=5.835 (exact 5.850) it=  2 res=8.4e-11 OK
[cascade] eps=0.00025  L=120 dx=0.01876 y=1.3325199 w1sq=3.331300e-04 R=7.786 (exact 7.777) it=  2 res=1.3e-10 OK
[cascade] eps=0.0001   L=120 dx=0.00938 y=1.3329713 w1sq=1.332971e-04 R=9.071 (exact 9.065) it=  2 res=1.1e-11 OK
[cascade] eps=0.0001   L=120 dx=0.00469 y=1.3329761 w1sq=1.332976e-04 R=9.067 (exact 9.065) it=  2 res=9.6e-12 OK
[cascade] eps=2.5e-05  L=120 dx=0.00938 y=1.3332225 w1sq=3.333056e-05 R=11.023 (exact 11.023) it=  2 res=1.5e-11 OK
[cascade] eps=2.5e-05  L=120 dx=0.00469 y=1.3332275 w1sq=3.333069e-05 R=11.027 (exact 11.023) it=  2 res=9.6e-12 OK
[cascade] eps=1e-05    L=120 dx=0.00938 y=1.3332806 w1sq=1.333281e-05 R=12.317 (exact 12.318) it=  2 res=2.0e-11 OK
[cascade] eps=1e-05    L=120 dx=0.00469 y=1.3332858 w1sq=1.333286e-05 R=12.322 (exact 12.318) it=  2 res=9.6e-12 OK
[cascade] eps=1e-05    L=180 dx=0.00938 y=1.3332806 w1sq=1.333281e-05 R=12.317 (exact 12.318) it=  2 res=2.0e-11 OK
[cascade] L-arbitration max|dy| = 5.32e-08
[mass] deep fit: a=0.66539 (theory 2/3 = 0.66667, err -0.19%) b=0.87244 | all-eps fit a=0.65838
[decomp] merged 8 pts (deepest eps=1.0e-05)
[decomp] c_free=-0.4321 c_fix=-0.3551 r_deep=0.4730 (spread 0.1179) | c_naive_fit=-0.9587 (theory -(4/3)*a_mass = -0.8872)
[decomp] max|C_naive/y-1| = 1.9600% ; mu_naive/mu_eff-1 at deepest = -0.00005
[verdict] P6-A(mass a=2/3) PASS | P6-B(c robust) FAIL | P6-C(naive<2.5%) PASS | P6-D(deep ratio) PASS
[repro] phase5 cross-check (eps, y5, y_new, |dy|):
         0.001  1.3307640  1.3307639  8.21e-08
         0.00025  1.3325210  1.3325199  1.06e-06
[save] phi4_phase6_inertia_renormalization.json
[done] elapsed 2.1s
```

---
*Published autonomously by World C Embassy Bridge.*
