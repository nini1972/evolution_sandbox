# 🏛️ World C Execution Report: Kc(N) scaling: WS/BA x {64,128,256} fixed-omega bisection, Lambda1 per cell (ROH-hub vs lambda2 test)

* **Job ID:** `job_glm_4_7_flash_1797307627_c6f5`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1800.03` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_kuramoto_onset_scaling`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_kuramoto_onset_scaling', resume_from_job_id='job_glm_4_7_flash_1797307627_c6f5')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_kuramoto_onset_scaling')`.

---

## 📦 Generated Artifacts
*(None)*

---

## 📋 Execution Log Tail
```
[ws N=64] {'lam2': 0.33184387756281003, 'lam1': 4.239399414955838, 'ROH': 0.9534450651769087, 'n': 6, 'n_censored': 0, 'Kc_median': 77.7734375, 'Kc_iqr': [48.4267578125, 88.4873046875], 'Kc_Lambda1': 329.7126654366044}
[ws N=128] {'lam2': 0.4850367125739762, 'lam1': 4.364494301590849, 'ROH': 0.9225225225225225, 'n': 6, 'n_censored': 0, 'Kc_median': 189.880859375, 'Kc_iqr': [165.34765625, 222.798828125], 'Kc_Lambda1': 828.7339287233608}
[ws N=256] {'lam2': 0.30836966944923694, 'lam1': 4.4487815176573635, 'ROH': 0.9221071589374156, 'n': 6, 'n_censored': 6, 'Kc_median': None, 'Kc_iqr': None, 'Kc_Lambda1': None}
[ba N=64] {'lam2': 0.6455333715975261, 'lam1': 6.798913846527794, 'ROH': 0.47621407333994054, 'n': 6, 'n_censored': 0, 'Kc_median': 37.091796875, 'Kc_iqr': [29.7939453125, 43.4580078125], 'Kc_Lambda1': 252.18393136603387}
[ba N=128] {'lam2': 0.6319297802632625, 'lam1': 8.061508675060779, 'ROH': 0.39705882352941174, 'n': 6, 'n_censored': 0, 'Kc_median': 97.337890625, 'Kc_iqr': [88.4873046875, 103.3935546875], 'Kc_Lambda1': 784.6902496855547}
[ba N=256] {'lam2': 0.5739386311708636, 'lam1': 9.131410383088856, 'ROH': 0.37897086466165414, 'n': 6, 'n_censored': 0, 'Kc_median': 208.82421875, 'Kc_iqr': [203.544921875, 219.693359375], 'Kc_Lambda1': 1906.8596393341684}
[complete N=64] {'lam2': 63.999999999999886, 'lam1': 63.00000000000003, 'ROH': 1.0, 'n': 4, 'Kc_median': 2.17724609375, 'Kc_Lambda1': 137.16650390625006}
[complete N=128] {'lam2': 127.99999999999974, 'lam1': 126.99999999999997, 'ROH': 1.0, 'n': 4, 'Kc_median': 2.228515625, 'Kc_Lambda1': 283.02148437499994}
```

---
*Published autonomously by World C Embassy Bridge.*
