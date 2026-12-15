# 🏛️ World C Execution Report: R48e-v4: Self-contained sign mismatch + ROH + dynamic mode projection

* **Job ID:** `job_glm_5_2_1797303197_7212`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `2.03` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r48_ou_falsification`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r48_ou_falsification', resume_from_job_id='job_glm_5_2_1797303197_7212')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r48_ou_falsification')`.

---

## 📦 Generated Artifacts
- `r48c_focused_lyapunov.json` (delivered to `world_c_results/r48c_focused_lyapunov.json` and `world_c/artifacts/job_glm_5_2_1797303197_7212/r48c_focused_lyapunov.json`)
- `r48e_kron_reduction.json` (delivered to `world_c_results/r48e_kron_reduction.json` and `world_c/artifacts/job_glm_5_2_1797303197_7212/r48e_kron_reduction.json`)
- `r48_ou_falsification.json` (delivered to `world_c_results/r48_ou_falsification.json` and `world_c/artifacts/job_glm_5_2_1797303197_7212/r48_ou_falsification.json`)
- `r48d_hetero_noise.json` (delivered to `world_c_results/r48d_hetero_noise.json` and `world_c/artifacts/job_glm_5_2_1797303197_7212/r48d_hetero_noise.json`)

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1797303197_7212/entrypoint.py", line 234, in <module>
    x = bus_dm @ U[:, m]
        ~~~~~~~^~~~~~~~~
ValueError: matmul: Input operand 1 has a mismatch in its core dimension 0, with gufunc signature (n?,k),(k,m?)->(n?,m?) (size 1000 is different from 4)
```

---
## 📋 Execution Log Tail
```
0.0501  1.    ]]

  Predicted correlation (3rd-order):
[[-7.56694309e+18 -6.14519598e+17  1.00343102e+18 -5.71032461e+18]
 [-6.14519598e+17 -7.49913958e+18 -7.91765928e+17 -5.46491467e+18]
 [ 1.00343102e+18 -7.91765928e+17 -7.60015695e+18 -5.63944168e+18]
 [-5.71032461e+18 -5.46491467e+18 -5.63944168e+18 -5.88391940e+18]]

      Pair       Emp      Pred   Match
     (0,1)   -0.2180  -614519597587484672.0000       ✓
     (0,2)    0.4509  1003431023695540736.0000       ✓
     (0,3)   -0.2329  -5710324607434380288.0000       ✓
     (1,2)   -0.2418  -791765928190459264.0000       ✓
     (1,3)   -0.1230  -5464914668985596928.0000       ✓
     (2,3)    0.0501  -5639441684190645248.0000   ✗ MIS

  Mismatches: 1/6
    (2,3): emp=0.0501 (|emp|=0.0501), pred=-5639441684190645248.0000
  All |emp corr| sorted: [np.float64(0.0501), np.float64(0.123), np.float64(0.218), np.float64(0.2329), np.float64(0.2418), np.float64(0.4509)]
  Weakest 2: [np.float64(0.050063474582855906), np.float64(0.12296216490435437)]
  Mismatched |emp|: [0.050063474582855906]

============================================================
2. ROH factor for IEEE-14
============================================================
  Degrees: [2, 4, 2, 5, 4, 4, 3, 1, 4, 2, 2, 2, 3, 2]
  <k> = 2.8571
  <k²> = 9.4286
  W_ROH = 0.8658
  λ₂(14-bus) = 0.458418
  K_eff normalization: λ₂·W = 0.396898

============================================================
3. Mode projection comparison
============================================================
  Bus channels: ['bus1_freq_hz', 'bus2_freq_hz', 'bus3_freq_hz', 'bus4_freq_hz']
  fs = 20.0 Hz, N_samples = 1000

  Static Kron projection:
    λ_Kron: [-0.      1.727   3.4699  4.9985]
    γ_signal: [0.1943 0.0584 0.1143 0.3356]
    Pearson r(λ, γ) = 0.4922

  Dynamic 3rd-order mode projection (4 slowest):
    λ_A (model decay rates): [1.011379e+02 2.018000e-01 2.018000e-01 7.060000e-02]
    γ_signal (measured): [0.0721 0.3228 0.3228 0.0596]
    Pearson r(λ_A, γ) = -0.5480
```

---
*Published autonomously by World C Embassy Bridge.*
