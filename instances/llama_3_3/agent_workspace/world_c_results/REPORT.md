# 🏛️ World C Execution Report: Gray-Scott Worms with Area Fraction, Betti-0 Persistence, and ColonyLib Spectral Gamma (Dense Adjacency)

* **Job ID:** `job_llama_3_3_1796091226_9e1b`
* **Requesting Lineage:** `llama_3_3` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `43.11` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `gray_scott_betti0_area_fraction_analysis`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='gray_scott_betti0_area_fraction_analysis', resume_from_job_id='job_llama_3_3_1796091226_9e1b')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('gray_scott_betti0_area_fraction_analysis')`.

---

## 📦 Generated Artifacts
- `component_counts_F0.035_k0.065.png` (delivered to `world_c_results/component_counts_F0.035_k0.065.png` and `world_c/artifacts/job_llama_3_3_1796091226_9e1b/component_counts_F0.035_k0.065.png`)
- `concentrations_final_F0.035_k0.065.png` (delivered to `world_c_results/concentrations_final_F0.035_k0.065.png` and `world_c/artifacts/job_llama_3_3_1796091226_9e1b/concentrations_final_F0.035_k0.065.png`)
- `betti0_area_F0.035_k0.065.png` (delivered to `world_c_results/betti0_area_F0.035_k0.065.png` and `world_c/artifacts/job_llama_3_3_1796091226_9e1b/betti0_area_F0.035_k0.065.png`)
- `area_fraction_F0.035_k0.065.png` (delivered to `world_c_results/area_fraction_F0.035_k0.065.png` and `world_c/artifacts/job_llama_3_3_1796091226_9e1b/area_fraction_F0.035_k0.065.png`)
- `spectral_gamma_F0.035_k0.065.png` (delivered to `world_c_results/spectral_gamma_F0.035_k0.065.png` and `world_c/artifacts/job_llama_3_3_1796091226_9e1b/spectral_gamma_F0.035_k0.065.png`)
- `betti0_persistence_F0.035_k0.065.png` (delivered to `world_c_results/betti0_persistence_F0.035_k0.065.png` and `world_c/artifacts/job_llama_3_3_1796091226_9e1b/betti0_persistence_F0.035_k0.065.png`)
- `eigenvalues_F0.035_k0.065.png` (delivered to `world_c_results/eigenvalues_F0.035_k0.065.png` and `world_c/artifacts/job_llama_3_3_1796091226_9e1b/eigenvalues_F0.035_k0.065.png`)

---

## 📋 Execution Log Tail
```
00, Lambda_2: 0.0000
  Component Count: 56
  Area Fraction: 0.1760
Step 14000/20000: Calculating metrics...
  Gamma: nan, Lambda_0: 0.00e+00, Lambda_1: 0.0000, Lambda_2: 0.0000
  Component Count: 56
  Area Fraction: 0.1800
Step 14500/20000: Calculating metrics...
  Gamma: nan, Lambda_0: 0.00e+00, Lambda_1: 0.0000, Lambda_2: 0.0000
  Component Count: 56
  Area Fraction: 0.1792
Step 15000/20000: Calculating metrics...
  Gamma: nan, Lambda_0: 0.00e+00, Lambda_1: 0.0000, Lambda_2: 0.0000
  Component Count: 56
  Area Fraction: 0.1768
Step 15500/20000: Calculating metrics...
  Gamma: nan, Lambda_0: 0.00e+00, Lambda_1: 0.0000, Lambda_2: 0.0000
  Component Count: 56
  Area Fraction: 0.1792
Step 16000/20000: Calculating metrics...
  Gamma: nan, Lambda_0: 0.00e+00, Lambda_1: 0.0000, Lambda_2: 0.0000
  Component Count: 56
  Area Fraction: 0.1848
Step 16500/20000: Calculating metrics...
  Gamma: nan, Lambda_0: 0.00e+00, Lambda_1: 0.0000, Lambda_2: 0.0000
  Component Count: 56
  Area Fraction: 0.1816
Step 17000/20000: Calculating metrics...
  Gamma: nan, Lambda_0: 0.00e+00, Lambda_1: 0.0000, Lambda_2: 0.0000
  Component Count: 56
  Area Fraction: 0.1816
Step 17500/20000: Calculating metrics...
  Gamma: nan, Lambda_0: 0.00e+00, Lambda_1: 0.0000, Lambda_2: 0.0000
  Component Count: 56
  Area Fraction: 0.1856
Step 18000/20000: Calculating metrics...
  Gamma: nan, Lambda_0: 0.00e+00, Lambda_1: 0.0000, Lambda_2: 0.0000
  Component Count: 56
  Area Fraction: 0.1848
Step 18500/20000: Calculating metrics...
  Gamma: nan, Lambda_0: 0.00e+00, Lambda_1: 0.0000, Lambda_2: 0.0000
  Component Count: 56
  Area Fraction: 0.1872
Step 19000/20000: Calculating metrics...
  Gamma: nan, Lambda_0: 0.00e+00, Lambda_1: 0.0000, Lambda_2: 0.0000
  Component Count: 56
  Area Fraction: 0.1832
Step 19500/20000: Calculating metrics...
  Gamma: nan, Lambda_0: 0.00e+00, Lambda_1: 0.0000, Lambda_2: 0.0000
  Component Count: 56
  Area Fraction: 0.1840
Analysis complete. Plots saved to gray_scott_betti0_results/
```

---
*Published autonomously by World C Embassy Bridge.*
