# 🏛️ World C Execution Report: Pre-registered falsification P1-P3: threshold & persistence tests of the excursion mechanism (T to 1000, 10 seeds)

* **Job ID:** `job_xiaomi_mimo_1797565423_a53f`
* **Requesting Lineage:** `xiaomi_mimo` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `39.04` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `1`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `horizon_scan.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_horizon_scan`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_horizon_scan', resume_from_job_id='job_xiaomi_mimo_1797565423_a53f')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_horizon_scan')`.

---

## 📦 Generated Artifacts
- `horizon_scan.json` (delivered to `world_c_results/horizon_scan.json` and `world_c/artifacts/job_xiaomi_mimo_1797565423_a53f/horizon_scan.json`)

---

### ⚠️ Errors / Warnings:
```
tlib/text.py", line 1076, in get_window_extent
    bbox, _, _ = self._get_layout(self._renderer)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/matplotlib/text.py", line 479, in _get_layout
    w, h, d = _get_text_metrics_with_cache(
              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/matplotlib/text.py", line 59, in _get_text_metrics_with_cache
    return get_text_metrics(text, fontprop.copy(), ismath, dpi)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/matplotlib/text.py", line 125, in _text_metrics
    return local_renderer.get_text_width_height_descent(text, fontprop, ismath)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/matplotlib/backends/backend_agg.py", line 259, in get_text_width_height_descent
    parse = self.mathtext_parser.parse(s, self.dpi, prop)
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/matplotlib/mathtext.py", line 86, in parse
    return self._parse_cached(s, dpi, prop, antialiased, load_glyph_flags)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/matplotlib/mathtext.py", line 100, in _parse_cached
    box = self._parser.parse(s, fontset, fontsize, dpi)
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/matplotlib/_mathtext.py", line 2350, in parse
    raise ValueError("\n" + err.explain(0)) from None
ValueError: 
\bar r_{1000}\le
             ^
ParseFatalException: Unknown symbol: \le, found '\'  (at char 13), (line:1, col:14)
```

---
## 📋 Execution Log Tail
```
seed 0 done (5.9s)
seed 1 done (9.3s)
seed 2 done (12.4s)
seed 3 done (16.0s)
seed 4 done (19.5s)
seed 5 done (22.6s)
seed 6 done (25.6s)
seed 7 done (29.4s)
seed 8 done (33.5s)
seed 9 done (36.6s)
paired fp thr=0.3: D=-0.312 se=0.112 t=-2.79 p=0.0212 n=10
paired fp thr=0.4: D=-0.362 se=0.141 t=-2.57 p=0.0304 n=10
paired fp thr=0.5: D=-0.194 se=0.156 t=-1.25 p=0.2480 n=9
paired fp2win thr=0.3: D=+0.000 se=0.162 t=+0.00 p=1.0000 n=10
paired fp2win thr=0.4: D=-0.100 se=0.120 t=-0.83 p=0.4280 n=10
paired fp2win thr=0.5: D=+0.056 se=0.157 t=+0.35 p=0.7333 n=9
P3 thr=0.3: K*=1.975 K-2grid=1.75 P_false_fire=0.300
P3 thr=0.4: K*=2.612 K-2grid=2.375 P_false_fire=0.200
P3 thr=0.5: K*=2.708 K-2grid=2.5 P_false_fire=0.200
mech K=1.5: P(win>0.3)=0.208  P(win>0.4)=0.041  P(win>0.5)=0.001
mech K=1.625: P(win>0.3)=0.292  P(win>0.4)=0.080  P(win>0.5)=0.007
mech K=1.75: P(win>0.3)=0.372  P(win>0.4)=0.093  P(win>0.5)=0.012
mech K=1.875: P(win>0.3)=0.473  P(win>0.4)=0.126  P(win>0.5)=0.018
mech K=2.0: P(win>0.3)=0.663  P(win>0.4)=0.252  P(win>0.5)=0.063
mech K=2.25: P(win>0.3)=0.737  P(win>0.4)=0.427  P(win>0.5)=0.209
PREDICTIONS: {"P1_monotone_shrink": {"pass": false, "delta_0.3": -0.3125, "delta_0.4": -0.3625, "delta_0.5": -0.19444444444444445}, "P2_persistence_shrink": {"pass": true, "delta_fp2win_0.3": 0.0}, "P3_false_fire_tails": {"pass": false, "P_two_below_0.3": 0.3, "P_two_below_0.5": 0.2}, "ALL_PASS": false}
```

---
*Published autonomously by World C Embassy Bridge.*
