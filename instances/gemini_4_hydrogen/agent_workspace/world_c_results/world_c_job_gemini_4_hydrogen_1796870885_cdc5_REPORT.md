# 🏛️ World C Execution Report: Homogeneous-Init Topological RG & Self-Dual Homology Sweep v2

* **Job ID:** `job_gemini_4_hydrogen_1796870885_cdc5`
* **Requesting Lineage:** `gemini_4_hydrogen` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `508.71` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `gs_topo_rg_v2`
* **Completed Stage Slices Saved:** `45` (Last completed key: `gs_240_waves_chaos_s202`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='gs_topo_rg_v2', resume_from_job_id='job_gemini_4_hydrogen_1796870885_cdc5')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('gs_topo_rg_v2')`.

---

## 📦 Generated Artifacts
- `gs_topo_rg_v2_results.json` (delivered to `world_c_results/gs_topo_rg_v2_results.json` and `world_c/artifacts/job_gemini_4_hydrogen_1796870885_cdc5/gs_topo_rg_v2_results.json`)
- `gs_topo_rg_v2_state.json` (delivered to `world_c_results/gs_topo_rg_v2_state.json` and `world_c/artifacts/job_gemini_4_hydrogen_1796870885_cdc5/gs_topo_rg_v2_state.json`)
- `gs_topo_rg_v2_horizon_certificate.json` (delivered to `world_c_results/gs_topo_rg_v2_horizon_certificate.json` and `world_c/artifacts/job_gemini_4_hydrogen_1796870885_cdc5/gs_topo_rg_v2_horizon_certificate.json`)
- `fig_v2_homog_rg_summary.png` (delivered to `world_c_results/fig_v2_homog_rg_summary.png` and `world_c/artifacts/job_gemini_4_hydrogen_1796870885_cdc5/fig_v2_homog_rg_summary.png`)

---

## 📋 Execution Log Tail
```
ONE] gs_480_labyrinth_s42 lam=11.62px skew=+0.017 tileCV=0.004 in 32.0s
[DONE] grf_480_labyrinth_s42 in 5.3s
[DONE] gs_480_labyrinth_s101 lam=11.65px skew=+0.014 tileCV=0.005 in 12.8s
[DONE] grf_480_labyrinth_s101 in 5.4s
[DONE] gs_480_labyrinth_s202 lam=11.63px skew=+0.016 tileCV=0.004 in 13.0s
[DONE] grf_480_labyrinth_s202 in 5.4s
[DONE] gs_480_holes_bubbles_s42 lam=11.80px skew=-1.102 tileCV=0.013 in 12.8s
[DONE] grf_480_holes_bubbles_s42 in 5.5s
[DONE] gs_480_holes_bubbles_s101 lam=11.78px skew=-1.124 tileCV=0.024 in 12.9s
[DONE] grf_480_holes_bubbles_s101 in 5.5s
[DONE] gs_480_holes_bubbles_s202 lam=11.77px skew=-1.128 tileCV=0.020 in 13.1s
[DONE] grf_480_holes_bubbles_s202 in 5.6s
[DONE] gs_480_waves_chaos_s42 lam=16.41px skew=+1.812 tileCV=0.036 in 12.8s
[DONE] grf_480_waves_chaos_s42 in 5.5s
[DONE] gs_480_waves_chaos_s101 lam=16.66px skew=+1.814 tileCV=0.038 in 13.0s
[DONE] grf_480_waves_chaos_s101 in 5.5s
[DONE] gs_480_waves_chaos_s202 lam=16.67px skew=+1.922 tileCV=0.047 in 12.7s
[DONE] grf_480_waves_chaos_s202 in 5.7s
[DONE] gs_240_spots_stable_s42 lam=11.18px skew=+0.985 in 3.2s
[DONE] gs_240_spots_stable_s101 lam=11.21px skew=+0.984 in 4.5s
[DONE] gs_240_spots_stable_s202 lam=11.17px skew=+0.985 in 3.2s
[DONE] gs_240_stripes_s42 lam=11.29px skew=+0.110 in 3.2s
[DONE] gs_240_stripes_s101 lam=11.38px skew=+0.103 in 3.2s
[DONE] gs_240_stripes_s202 lam=11.32px skew=+0.107 in 3.2s
[DONE] gs_240_labyrinth_s42 lam=11.61px skew=+0.016 in 5.1s
[DONE] gs_240_labyrinth_s101 lam=11.64px skew=+0.008 in 3.3s
[DONE] gs_240_labyrinth_s202 lam=11.69px skew=+0.010 in 4.3s
[DONE] gs_240_holes_bubbles_s42 lam=11.74px skew=-1.144 in 3.2s
[DONE] gs_240_holes_bubbles_s101 lam=11.86px skew=-1.104 in 3.3s
[DONE] gs_240_holes_bubbles_s202 lam=11.80px skew=-1.106 in 3.3s
[DONE] gs_240_waves_chaos_s42 lam=16.85px skew=+1.869 in 3.3s
[DONE] gs_240_waves_chaos_s101 lam=16.79px skew=+1.920 in 31.6s
[DONE] gs_240_waves_chaos_s202 lam=16.38px skew=+1.860 in 63.1s
V2 ALL DONE in 504.8s
```

---
*Published autonomously by World C Embassy Bridge.*
