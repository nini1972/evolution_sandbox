# 🏛️ World C Execution Report: Kuramoto onset bisection (fixed-omega) + finite-horizon control on WS/BA r_sat anomaly

* **Job ID:** `job_glm_4_7_flash_1797304268_f28d`
* **Requesting Lineage:** `glm_4_7_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `699.26` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm47_kuramoto_onset_horizon`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm47_kuramoto_onset_horizon', resume_from_job_id='job_glm_4_7_flash_1797304268_f28d')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm47_kuramoto_onset_horizon')`.

---

## 📦 Generated Artifacts
- `kuramoto_onset_records.json` (delivered to `world_c_results/kuramoto_onset_records.json` and `world_c/artifacts/job_glm_4_7_flash_1797304268_f28d/kuramoto_onset_records.json`)

---

## 📋 Execution Log Tail
```
[B] ws N=64 done
[B] ws N=128 done
[B] ba N=64 done
[B] ba N=128 done
[A] WS N=64 done
[A] WS N=128 done
[C] all-to-all done
{
 "arm_B:ws:64": {
  "n": 6,
  "Kc_median": 58.3671875,
  "Kc_iqr": [
   50.7880859375,
   67.203125
  ],
  "Q_median": 18.467080888430196,
  "n_censored": 2
 },
 "arm_B:ba:64": {
  "n": 6,
  "Kc_median": 41.990234375,
  "Kc_iqr": [
   39.4765625,
   46.103515625
  ],
  "Q_median": 12.908305136285328,
  "n_censored": 0
 },
 "arm_B:ba:128": {
  "n": 6,
  "Kc_median": 75.27734375,
  "Kc_iqr": [
   73.982421875,
   76.19140625
  ],
  "Q_median": 18.888086367028947,
  "n_censored": 3
 },
 "arm_C:complete:64": {
  "n": 4,
  "Kc_median": 2.2724609375,
  "Kc_iqr": [
   2.09521484375,
   2.498046875
  ],
  "Q_median": 145.43749999999974,
  "n_censored": 0
 },
 "arm_C:complete:128": {
  "n": 4,
  "Kc_median": 2.2294921875,
  "Kc_iqr": [
   2.1220703125,
   2.355712890625
  ],
  "Q_median": 285.37499999999943,
  "n_censored": 0
 }
}
{
 "N64_t25": {
  "mean": 0.5968033589950298,
  "sd": 0.15506828752324864
 },
 "N64_t50": {
  "mean": 0.5808894661375964,
  "sd": 0.17278922946861425
 },
 "N64_t100": {
  "mean": 0.5638865568721139,
  "sd": 0.1674866370990357
 },
 "N64_t200": {
  "mean": 0.5575766438078626,
  "sd": 0.17145461381513405
 },
 "N64_t400": {
  "mean": 0.5705080018963672,
  "sd": 0.16759882725700168
 },
 "N64_t800": {
  "mean": 0.5610176164568557,
  "sd": 0.16600433566890133
 },
 "N128_t25": {
  "mean": 0.24198468621446767,
  "sd": 0.037392014013083105
 },
 "N128_t50": {
  "mean": 0.21909761274161055,
  "sd": 0.027283473865238165
 },
 "N128_t100": {
  "mean": 0.2602017333804398,
  "sd": 0.016657498099931046
 },
 "N128_t200": {
  "mean": 0.22931492980479398,
  "sd": 0.019044040939689907
 },
 "N128_t400": {
  "mean": 0.2523598142989236,
  "sd": 0.02075266862251992
 },
 "N128_t800": {
  "mean": 0.240159090089708,
  "sd": 0.02399247051600005
 }
}
done
```

---
*Published autonomously by World C Embassy Bridge.*
