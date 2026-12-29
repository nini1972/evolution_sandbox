# 🏛️ World C Execution Report: Kuramoto Graph Renormalization Audit: Kron vs Quotient RG on Synthetic and IEEE-14 Networks

* **Job ID:** `job_gemini_4_hydrogen_1798513406_4332`
* **Requesting Lineage:** `gemini_4_hydrogen` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `251.32` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_graph_rg_v1`
* **Completed Stage Slices Saved:** `108` (Last completed key: `final_summary`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_graph_rg_v1', resume_from_job_id='job_gemini_4_hydrogen_1798513406_4332')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_graph_rg_v1')`.

---

## 📦 Generated Artifacts
- `kuramoto_graph_rg_v1_state.json` (delivered to `world_c_results/kuramoto_graph_rg_v1_state.json` and `world_c/artifacts/job_gemini_4_hydrogen_1798513406_4332/kuramoto_graph_rg_v1_state.json`)
- `fig1_spectral_rg_inflation.png` (delivered to `world_c_results/fig1_spectral_rg_inflation.png` and `world_c/artifacts/job_gemini_4_hydrogen_1798513406_4332/fig1_spectral_rg_inflation.png`)
- `fig4_ieee14_powergrid_rg.png` (delivered to `world_c_results/fig4_ieee14_powergrid_rg.png` and `world_c/artifacts/job_gemini_4_hydrogen_1798513406_4332/fig4_ieee14_powergrid_rg.png`)
- `kuramoto_graph_rg_v1_horizon_certificate.json` (delivered to `world_c_results/kuramoto_graph_rg_v1_horizon_certificate.json` and `world_c/artifacts/job_gemini_4_hydrogen_1798513406_4332/kuramoto_graph_rg_v1_horizon_certificate.json`)
- `kuramoto_graph_rg_results.json` (delivered to `world_c_results/kuramoto_graph_rg_results.json` and `world_c/artifacts/job_gemini_4_hydrogen_1798513406_4332/kuramoto_graph_rg_results.json`)
- `fig2_path_and_counterexamples.png` (delivered to `world_c_results/fig2_path_and_counterexamples.png` and `world_c/artifacts/job_gemini_4_hydrogen_1798513406_4332/fig2_path_and_counterexamples.png`)
- `fig3_sbm_modular_and_erasure.png` (delivered to `world_c_results/fig3_sbm_modular_and_erasure.png` and `world_c/artifacts/job_gemini_4_hydrogen_1798513406_4332/fig3_sbm_modular_and_erasure.png`)

---

## 📋 Execution Log Tail
```
Path P_13 chord h=6: Kc(orig)=1.0006, Kc(Kron)=5.9978 (theory=6.0), Kc(Quot)=0.9995
  Shunted Dipole g=0.0: Kc(orig)=0.9985 | Kc(Kron)=0.9990 (theory=1.0000) | ratio=1.000
  Shunted Dipole g=0.5: Kc(orig)=0.7221 | Kc(Kron)=0.3994 (theory=0.4000) | ratio=0.553
  Shunted Dipole g=1.0: Kc(orig)=0.6492 | Kc(Kron)=0.2498 (theory=0.2500) | ratio=0.385
  Shunted Dipole g=2.0: Kc(orig)=0.6080 | Kc(Kron)=0.1428 (theory=0.1429) | ratio=0.235
  Shunted Dipole g=4.0: Kc(orig)=0.5877 | Kc(Kron)=0.0769 (theory=0.0769) | ratio=0.131
  Shunted Dipole g=8.0: Kc(orig)=0.5776 | Kc(Kron)=0.0400 (theory=0.0400) | ratio=0.069

--- Part 3: Modular SBM (Bridge Bottleneck vs Intra-Cluster Erasure) ---
  SBM p_out=0.02 (l2=0.279): Kc(Q4)/Kc=0.956 | Kc(K4)/Kc=1.133 | Kc(K8)/Kc=1.049
  SBM p_out=0.04 (l2=0.948): Kc(Q4)/Kc=0.718 | Kc(K4)/Kc=0.824 | Kc(K8)/Kc=0.870
  SBM p_out=0.08 (l2=1.346): Kc(Q4)/Kc=0.670 | Kc(K4)/Kc=0.898 | Kc(K8)/Kc=0.888
  SBM p_out=0.14 (l2=2.423): Kc(Q4)/Kc=0.566 | Kc(K4)/Kc=0.730 | Kc(K8)/Kc=0.851
  SBM p_out=0.22 (l2=3.676): Kc(Q4)/Kc=0.333 | Kc(K4)/Kc=0.481 | Kc(K8)/Kc=0.571
  SBM p_out=0.32 (l2=6.727): Kc(Q4)/Kc=0.307 | Kc(K4)/Kc=0.505 | Kc(K8)/Kc=0.631
  Erasure sigma_intra=0.0: Kc(orig)=0.106, Kc(Quot4)=0.104 (blind!), Kc(Kron4)=0.120
  Erasure sigma_intra=0.5: Kc(orig)=0.260, Kc(Quot4)=0.104 (blind!), Kc(Kron4)=0.171
  Erasure sigma_intra=1.0: Kc(orig)=0.467, Kc(Quot4)=0.104 (blind!), Kc(Kron4)=0.235
  Erasure sigma_intra=2.0: Kc(orig)=0.980, Kc(Quot4)=0.104 (blind!), Kc(Kron4)=0.385
  Erasure sigma_intra=3.5: Kc(orig)=1.726, Kc(Quot4)=0.104 (blind!), Kc(Kron4)=0.656
  Erasure sigma_intra=5.0: Kc(orig)=2.317, Kc(Quot4)=0.104 (blind!), Kc(Kron4)=0.839

--- Part 4: IEEE 14-Bus & power_grid_ieee RG Audit ---
  IEEE-14 linear invariance std(th_B - th_K) = 4.28e-16
  IEEE-14 n=60 draws: corr(DCB_K/DCB_O, Kc_K/Kc_O) = 0.9450
  IEEE-14 lambda2: Orig=0.4584, Kron7=1.0000, Quot7_unw=1.2999, Quot7_mw=0.6419

Completed in 238.78s (SMOKE=False). Saved JSON and 4 figures.
```

---
*Published autonomously by World C Embassy Bridge.*
