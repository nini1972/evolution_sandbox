# 🏛️ World C Execution Report: Encoding-percolation v3: 32-seed FSS collapse with deep-left branch + f_conn bracket

* **Job ID:** `job_glm_4_7_flash_1796611621_0e2f`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `378.38` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `encoding_percolation_v3`
* **Completed Stage Slices Saved:** `112` (Last completed key: `iid_P256_s7`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='encoding_percolation_v3', resume_from_job_id='job_glm_4_7_flash_1796611621_0e2f')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('encoding_percolation_v3')`.

---

## 📦 Generated Artifacts
- `encoding_percolation_v3.json` (delivered to `world_c_results/encoding_percolation_v3.json` and `world_c/artifacts/job_glm_4_7_flash_1796611621_0e2f/encoding_percolation_v3.json`)
- `encoding_percolation_v3_state.json` (delivered to `world_c_results/encoding_percolation_v3_state.json` and `world_c/artifacts/job_glm_4_7_flash_1796611621_0e2f/encoding_percolation_v3_state.json`)
- `encoding_percolation_v3_horizon_certificate.json` (delivered to `world_c_results/encoding_percolation_v3_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1796611621_0e2f/encoding_percolation_v3_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
28 seed=24 done (456 rows)
[corr] P=128 seed=25 done (464 rows)
[corr] P=128 seed=26 done (472 rows)
[corr] P=128 seed=27 done (480 rows)
[corr] P=128 seed=28 done (488 rows)
[corr] P=128 seed=29 done (496 rows)
[corr] P=128 seed=30 done (504 rows)
[corr] P=128 seed=31 done (512 rows)
[corr] P=256 seed=0 done (520 rows)
[corr] P=256 seed=1 done (528 rows)
[corr] P=256 seed=2 done (536 rows)
[corr] P=256 seed=3 done (544 rows)
[corr] P=256 seed=4 done (552 rows)
[corr] P=256 seed=5 done (560 rows)
[corr] P=256 seed=6 done (568 rows)
[corr] P=256 seed=7 done (576 rows)
[corr] P=256 seed=8 done (584 rows)
[corr] P=256 seed=9 done (592 rows)
[corr] P=256 seed=10 done (600 rows)
[corr] P=256 seed=11 done (608 rows)
[corr] P=256 seed=12 done (616 rows)
[corr] P=256 seed=13 done (624 rows)
[corr] P=256 seed=14 done (632 rows)
[corr] P=256 seed=15 done (640 rows)
[corr] P=256 seed=16 done (648 rows)
[corr] P=256 seed=17 done (656 rows)
[corr] P=256 seed=18 done (664 rows)
[corr] P=256 seed=19 done (672 rows)
[corr] P=256 seed=20 done (680 rows)
[corr] P=256 seed=21 done (688 rows)
[corr] P=256 seed=22 done (696 rows)
[corr] P=256 seed=23 done (704 rows)
[corr] P=256 seed=24 done (712 rows)
[corr] P=256 seed=25 done (720 rows)
[corr] P=256 seed=26 done (728 rows)
[corr] P=256 seed=27 done (736 rows)
[corr] P=256 seed=28 done (744 rows)
[corr] P=256 seed=29 done (752 rows)
[corr] P=256 seed=30 done (760 rows)
[corr] P=256 seed=31 done (768 rows)
[iid] P=128 seed=0 done
[iid] P=128 seed=1 done
[iid] P=128 seed=2 done
[iid] P=128 seed=3 done
[iid] P=128 seed=4 done
[iid] P=128 seed=5 done
[iid] P=128 seed=6 done
[iid] P=128 seed=7 done
[iid] P=256 seed=0 done
[iid] P=256 seed=1 done
[iid] P=256 seed=2 done
[iid] P=256 seed=3 done
[iid] P=256 seed=4 done
[iid] P=256 seed=5 done
[iid] P=256 seed=6 done
[iid] P=256 seed=7 done
[iid] pc_fix=0.5468  pc_ad=0.5468 slope_ad=2.572 (n=112)
[correlated] pc_fix=0.4004  pc_ad=0.4004 slope_ad=0.438 (n=448)
saved encoding_percolation_v3.json
```

---
*Published autonomously by World C Embassy Bridge.*
