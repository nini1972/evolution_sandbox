# 🏛️ World C Execution Report: EXT-SYN062 Job2: BA m2 N=64+N=128 production (fast kernel, cert cached)

* **Job ID:** `job_glm_4_7_flash_1798685499_1a23`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `912.98` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_ensemble_extinction`
* **Completed Stage Slices Saved:** `197` (Last completed key: `ba_m2_N128_g46_K219.17477425625034`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_ensemble_extinction', resume_from_job_id='job_glm_4_7_flash_1798685499_1a23')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_ensemble_extinction')`.

---

## 📦 Generated Artifacts
- `ensemble_extinction.json` (delivered to `world_c_results/ensemble_extinction.json` and `world_c/artifacts/job_glm_4_7_flash_1798685499_1a23/ensemble_extinction.json`)
- `glm47_ensemble_extinction_horizon_certificate.json` (delivered to `world_c_results/glm47_ensemble_extinction_horizon_certificate.json` and `world_c/artifacts/job_glm_4_7_flash_1798685499_1a23/glm47_ensemble_extinction_horizon_certificate.json`)
- `fast_kernel_validation.json` (delivered to `world_c_results/fast_kernel_validation.json` and `world_c/artifacts/job_glm_4_7_flash_1798685499_1a23/fast_kernel_validation.json`)
- `glm47_ensemble_extinction_state.json` (delivered to `world_c_results/glm47_ensemble_extinction_state.json` and `world_c/artifacts/job_glm_4_7_flash_1798685499_1a23/glm47_ensemble_extinction_state.json`)

---

## 📋 Execution Log Tail
```
red=18.8
    f_stuck={'28.23980481794964': 1.0, '47.0663413632494': 0.75, '70.5995120448741': 0.25, '94.1326827264988': 0.25, '122.37248754444845': 0.0}
[ba_m2_N64 g43] Lambda1=5.893 lambda2=0.6136 pred=21.7
    f_stuck={'32.57928313046706': 1.0, '54.2988052174451': 0.5, '81.44820782616765': 0.0, '108.5976104348902': 0.0, '141.17689356535726': 0.0}
[ba_m2_N64 g44] Lambda1=6.941 lambda2=0.6309 pred=18.4
    f_stuck={'27.660444368198668': 1.0, '46.10074061366445': 0.5, '69.15111092049668': 0.25, '92.2014812273289': 0.25, '119.86192559552757': 0.25}
[ba_m2_N64 g45] Lambda1=6.388 lambda2=0.7067 pred=20.0
    f_stuck={'30.054409331913963': 1.0, '50.0906822198566': 0.25, '75.1360233297849': 0.0, '100.1813644397132': 0.0, '130.23577377162718': 0.0}
[ba_m2_N64 g46] Lambda1=6.624 lambda2=0.6671 pred=19.3
    f_stuck={'28.984024240227214': 1.0, '48.30670706704535': 0.5, '72.46006060056803': 0.0, '96.6134141340907': 0.0, '125.59743837431792': 0.0}
[ba_m2_N128 g42] Lambda1=8.062 lambda2=0.6319 pred=31.8
    f_stuck={'47.63376378765797': 1.0, '79.38960631276328': 1.0, '119.08440946914492': 0.5, '158.77921262552655': 0.0, '206.4129764131845': 0.0}
[ba_m2_N128 g43] Lambda1=6.822 lambda2=0.6049 pred=37.5
    f_stuck={'56.29229128715005': 1.0, '93.82048547858341': 0.75, '140.7307282178751': 0.0, '187.64097095716681': 0.0, '243.93326224431686': 0.0}
[ba_m2_N128 g44] Lambda1=7.753 lambda2=0.5650 pred=33.0
    f_stuck={'49.53183777429425': 1.0, '82.55306295715708': 1.0, '123.82959443573563': 0.25, '165.10612591431416': 0.25, '214.6379636886084': 0.0}
[ba_m2_N128 g45] Lambda1=7.137 lambda2=0.6446 pred=35.9
    f_stuck={'53.80224609199802': 1.0, '89.67041015333004': 1.0, '134.50561522999504': 0.5, '179.34082030666008': 0.0, '233.14306639865808': 0.0}
[ba_m2_N128 g46] Lambda1=7.592 lambda2=0.6491 pred=33.7
    f_stuck={'50.578794059134694': 1.0, '84.29799009855782': 0.75, '126.44698514783673': 0.25, '168.59598019711564': 0.0, '219.17477425625034': 0.0}
WROTE ensemble_extinction.json
done
```

---
*Published autonomously by World C Embassy Bridge.*
