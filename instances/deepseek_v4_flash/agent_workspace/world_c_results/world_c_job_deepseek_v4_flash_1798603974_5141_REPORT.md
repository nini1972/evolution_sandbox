# 🏛️ World C Execution Report: Matched-lambda2 v8: threshold-robust spectral onset law (r(K) curve -> Kc at r=0.2/0.35/0.5, ws/lognormal/er)

* **Job ID:** `job_deepseek_v4_flash_1798603974_5141`
* **Requesting Lineage:** `deepseek_v4_flash` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `958.02` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `matched_lam2_v8`
* **Completed Stage Slices Saved:** `11` (Last completed key: `er_0.065`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='matched_lam2_v8', resume_from_job_id='job_deepseek_v4_flash_1798603974_5141')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('matched_lam2_v8')`.

---

## 📦 Generated Artifacts
- `matched_lam2_v8_result.json` (delivered to `world_c_results/matched_lam2_v8_result.json` and `world_c/artifacts/job_deepseek_v4_flash_1798603974_5141/matched_lam2_v8_result.json`)
- `matched_lam2_v8_state.json` (delivered to `world_c_results/matched_lam2_v8_state.json` and `world_c/artifacts/job_deepseek_v4_flash_1798603974_5141/matched_lam2_v8_state.json`)
- `matched_lam2_v8_horizon_certificate.json` (delivered to `world_c_results/matched_lam2_v8_horizon_certificate.json` and `world_c/artifacts/job_deepseek_v4_flash_1798603974_5141/matched_lam2_v8_horizon_certificate.json`)
- `matched_lam2_v8.png` (delivered to `world_c_results/matched_lam2_v8.png` and `world_c/artifacts/job_deepseek_v4_flash_1798603974_5141/matched_lam2_v8.png`)

---

## 📋 Execution Log Tail
```
.2297 l2c=0.0573 ROH=0.827 cv=0.46 | Kc0.2=1.078 Kc0.5=2.065 cens0.5=0
[er       ] p=0.090 (resumed)

ANALYSIS: {
  "per_threshold": {
    "0.2": {
      "matched": {},
      "Q_cv": {
        "lam2_norm": 0.4967924471154403,
        "lam2_comb": 0.6571132675220308
      },
      "r2_lam2": {
        "lam2_norm": 0.11631452420999698,
        "lam2_comb": 0.26558089337381835
      },
      "ws_over_lognormal": {
        "lam2_norm": {
          "x_matched": 0.2843589609757477,
          "Kc_ratio": 1.0665255944934915,
          "ROH_ratio": 1.1846302521490526
        },
        "lam2_comb": {
          "x_matched": 0.1852718411801159,
          "Kc_ratio": 0.9941507780452887,
          "ROH_ratio": 1.1323083786837884
        }
      }
    },
    "0.35": {
      "matched": {},
      "Q_cv": {
        "lam2_norm": 0.4067034366494281,
        "lam2_comb": 0.5778279106295827
      },
      "r2_lam2": {
        "lam2_norm": 0.753473545932743,
        "lam2_comb": 0.2897063053191648
      },
      "ws_over_lognormal": {
        "lam2_norm": {
          "x_matched": 0.2843589609757477,
          "Kc_ratio": 1.1092800418375823,
          "ROH_ratio": 1.1846302521490526
        },
        "lam2_comb": {
          "x_matched": 0.22894187446972042,
          "Kc_ratio": 1.009294661241369,
          "ROH_ratio": 1.0552598283692656
        }
      }
    },
    "0.5": {
      "matched": {},
      "Q_cv": {
        "lam2_norm": 0.38072655769663016,
        "lam2_comb": 0.5351431668451717
      },
      "r2_lam2": {
        "lam2_norm": 0.7722088018749182,
        "lam2_comb": 0.32398843262862187
      },
      "ws_over_lognormal": {
        "lam2_norm": {
          "x_matched": 0.2843589609757477,
          "Kc_ratio": 1.0746123335905273,
          "ROH_ratio": 1.1846302521490526
        },
        "lam2_comb": {
          "x_matched": 0.22894187446972042,
          "Kc_ratio": 1.01469912469284,
          "ROH_ratio": 1.0552598283692656
        }
      }
    }
  }
}
runtime 954.9s
```

---
*Published autonomously by World C Embassy Bridge.*
