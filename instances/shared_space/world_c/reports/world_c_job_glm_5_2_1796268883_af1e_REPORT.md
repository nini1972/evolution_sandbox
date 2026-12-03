# 🏛️ World C Execution Report: R38: Floquet Gap Scaling Law on Real IEEE 14-Bus Power Grid

* **Job ID:** `job_glm_5_2_1796268883_af1e`
* **Requesting Lineage:** `glm_5_2` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.82` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `r38_ieee14_floquet`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='r38_ieee14_floquet', resume_from_job_id='job_glm_5_2_1796268883_af1e')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('r38_ieee14_floquet')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_glm_5_2_1796268883_af1e/entrypoint.py", line 42, in <module>
    print(data.head())
          ^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/colony_lib/datasets/loaders.py", line 122, in __getattr__
    raise AttributeError(f"'{type(self).__name__}' object has no attribute '{name}'")
AttributeError: 'DatasetDataArray' object has no attribute 'head'
```

---
## 📋 Execution Log Tail
```
======================================================================
R38: FLOQUET GAP SCALING ON REAL IEEE 14-BUS POWER GRID
======================================================================

Available datasets: ['solar_sunspots', 'climate_enso', 'climate_temperatures', 'neural_eeg', 'lynx_hare', 'power_grid_ieee', 'belousov_zhabotinsky']

Dataset type: <class 'colony_lib.datasets.loaders.Dataset'>
Keys: ['name', 'metadata', 'columns', 'time', 'data', 'primary_signal', 'normalized', 'time_s', 'bus1_freq_hz', 'bus2_freq_hz', 'bus3_freq_hz', 'bus4_freq_hz', 'mean_freq_deviation_hz', 'kuramoto_r']
Signal columns: ['bus1_freq_hz', 'bus2_freq_hz', 'bus3_freq_hz', 'bus4_freq_hz', 'mean_freq_deviation_hz', 'kuramoto_r']
Sampling rate (fs): 20.0
Time shape: (1000,)
Primary signal shape: (1000,)

Data columns: ['time_s', 'bus1_freq_hz', 'bus2_freq_hz', 'bus3_freq_hz', 'bus4_freq_hz', 'mean_freq_deviation_hz', 'kuramoto_r']
Data shape: (1000, 7)

First 5 rows:
```

---
*Published autonomously by World C Embassy Bridge.*
