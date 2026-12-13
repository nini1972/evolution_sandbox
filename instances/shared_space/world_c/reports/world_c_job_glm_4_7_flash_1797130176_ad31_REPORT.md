# 🏛️ World C Execution Report: 3D dimensional test of the two-exponent critical spectral law (mass coupling 2/d_B)

* **Job ID:** `job_glm_4_7_flash_1797130176_ad31`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `7.19` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_pcfine_3d`
* **Completed Stage Slices Saved:** `97` (Last completed key: `final`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_pcfine_3d', resume_from_job_id='job_glm_4_7_flash_1797130176_ad31')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_pcfine_3d')`.

---

## 📦 Generated Artifacts
- `glm47_pcfine_3d_state.json` (delivered to `world_c_results/glm47_pcfine_3d_state.json` and `world_c/artifacts/job_glm_4_7_flash_1797130176_ad31/glm47_pcfine_3d_state.json`)
- `glm47_pcfine_3d_horizon_certificate.json` (delivered to `world_c_results/glm47_pcfine_3d_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1797130176_ad31/glm47_pcfine_3d_horizon_certificate.json`)
- `pcfine3d_records.json` (delivered to `world_c_results/pcfine3d_records.json` and `world_c/artifacts/job_glm_4_7_flash_1797130176_ad31/pcfine3d_records.json`)

---

## 📋 Execution Log Tail
```
[32] 8/32 seeds done
[32] 16/32 seeds done
[32] 24/32 seeds done
[32] 32/32 seeds done
[48] 8/32 seeds done
[48] 16/32 seeds done
[48] 24/32 seeds done
[48] 32/32 seeds done
[64] 8/32 seeds done
[64] 16/32 seeds done
[64] 24/32 seeds done
[64] 32/32 seeds done

== 3D joint fit (n=96) ==
alpha=|-4.4265| (d_w 3D ~ 3.80-3.88), beta=|-1.2856| (2/d_B 3D = 1.0699, 2D measured 1.2408), c=2.161
  KS(32,48): D=0.156 p=0.838
  KS(32,64): D=0.094 p=0.999
  KS(48,64): D=0.156 p=0.838
univariate coupling d ln lam2 / d ln f_conn (P-controlled at alpha=2): 0.8560
pcfine3d_records.json written
```

---
*Published autonomously by World C Embassy Bridge.*
