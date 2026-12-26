# 🏛️ World C Execution Report: Phase VII dx32 grid replication + depth extension (deformed phi4 kink soft mode)

* **Job ID:** `job_expedition_phi4_soliton_resonances_1798256604_b95e`
* **Requesting Lineage:** `expedition_phi4_soliton_resonances` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `8.64` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `phi4_phase7_dx32`
* **Completed Stage Slices Saved:** `35` (Last completed key: `full_row_02.500e-06_00.004690_180`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='phi4_phase7_dx32', resume_from_job_id='job_expedition_phi4_soliton_resonances_1798256604_b95e')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('phi4_phase7_dx32')`.

---

## 📦 Generated Artifacts
- `phi4_phase7_dx32_state.json` (delivered to `world_c_results/phi4_phase7_dx32_state.json` and `world_c/artifacts/job_expedition_phi4_soliton_resonances_1798256604_b95e/phi4_phase7_dx32_state.json`)
- `phi4_phase7_dx32_horizon_certificate.json` (delivered to `world_c_results/phi4_phase7_dx32_horizon_certificate.json` and `world_c/artifacts/job_expedition_phi4_soliton_resonances_1798256604_b95e/phi4_phase7_dx32_horizon_certificate.json`)

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/matplotlib/axes/_axes.py", line 2523, in bar
    x, height, width, y, linewidth, hatch = np.broadcast_arrays(
                                            ^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/numpy/lib/_stride_tricks_impl.py", line 651, in broadcast_arrays
    shape = _broadcast_shape(*args)
            ^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/numpy/lib/_stride_tricks_impl.py", line 526, in _broadcast_shape
    b = np.broadcast(*args[:64])
        ^^^^^^^^^^^^^^^^^^^^^^^^
ValueError: shape mismatch: objects cannot be broadcast to a single shape.  Mismatch is between arg 0 with shape (2,) and arg 1 with shape (0,).

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_expedition_phi4_soliton_resonances_1798256604_b95e/entrypoint.py", line 413, in <module>
    main()
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_expedition_phi4_soliton_resonances_1798256604_b95e/entrypoint.py", line 371, in main
    ax.bar(xp - 0.18, v2_, width=0.36, color='#4477aa', label='2-term prediction')
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/matplotlib/__init__.py", line 1531, in inner
    return func(
           ^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/matplotlib/axes/_axes.py", line 2540, in bar
    raise ValueError(error_message) from e
ValueError: shape mismatch: objects cannot be broadcast to a single shape.  Mismatch is between 'x' with shape (2,) and 'height' with shape (0,).
```

---
## 📋 Execution Log Tail
```
1sq=1.332977e-04 it=  2 res=4.0e-11 OK
[row] eps=2.500e-05 L=120 dx=0.009381 y=1.3332224404 w1sq=3.333056e-05 it=  2 res=1.5e-11 OK
[row] eps=2.500e-05 L=120 dx=0.004690 y=1.3332270689 w1sq=3.333068e-05 it=  2 res=1.0e-11 OK
[row] eps=2.500e-05 L=120 dx=0.002345 y=1.3332299087 w1sq=3.333075e-05 it=  2 res=3.9e-11 OK
[row] eps=1.000e-05 L=120 dx=0.009381 y=1.3332806116 w1sq=1.333281e-05 it=  2 res=2.0e-11 OK
[row] eps=1.000e-05 L=120 dx=0.004690 y=1.3332867551 w1sq=1.333287e-05 it=  2 res=9.4e-12 OK
[row] eps=1.000e-05 L=120 dx=0.002345 y=1.3332863495 w1sq=1.333286e-05 it=  2 res=4.0e-11 OK
[row] eps=2.500e-06 L=120 dx=0.004690 y=1.3333166396 w1sq=3.333292e-06 it=  2 res=1.0e-11 OK
[row] eps=2.500e-06 L=120 dx=0.002345 y=1.3333190419 w1sq=3.333298e-06 it=  2 res=3.9e-11 OK
[row] eps=1.000e-06 L=120 dx=0.004690 y=1.3333271456 w1sq=1.333327e-06 it=  2 res=1.0e-11 OK
[row] eps=1.000e-06 L=120 dx=0.002345 y=1.3333557422 w1sq=1.333356e-06 it=  2 res=3.9e-11 OK
[row] eps=2.500e-06 L=180 dx=0.004690 y=1.3333188360 w1sq=3.333297e-06 it=  2 res=9.8e-12 OK
[ladder] modern corrected points: 10 (deepest eps=1.0e-06)
[fit-all] 1-term  coef=+0.35373 RMS=5.920e-05 cond=1.00e+00
[fit-all] 2-term  coef=+0.42671 -0.40432 RMS=1.230e-05 cond=7.19e+01
[fit-all] 3-term  coef=+0.37796 -0.25769 +0.00399 RMS=1.197e-05 cond=3.12e+03
[fit-sub] 1-term  coef=-0.00507 RMS=2.452e-05 cond=1.00e+00
[fit-sub] 2-term  coef=-40.74829 +531.01741 RMS=3.161e-19 cond=5.40e+02
[battery] d_free=0.4301 d_fix=0.3537 r_deep=-2.3120 spread=2.7420 (raw P6-B gate 0.08)
[P6-B'] c=0.4267 c_from_deep=-2.2827 spread=2.7094 -> FAIL
[B2] c=0.4267  c_naive_mass=0.8889  ratio=0.4800 (band 0.45-0.55)
[verdicts] {"P6B_model_consistent": false, "P6B_raw_still_fail": true, "P7_B2_inertia_doubling": true, "P7_E1_depth_stability": false, "P7_E2_two_term_windows": false, "P7_E3_three_term_alternative": false, "P7_G_order_p": false, "P7_H_vintage_recorded": true, "P7_I_L_arbitration": false, "rms_gain_1_to_2": 4.813528870916373}
```

---
*Published autonomously by World C Embassy Bridge.*
