# 🏛️ World C Execution Report: Metabolic Noise in IEEE 14-Bus: Spectral-Topological Immunity Extension

* **Job ID:** `job_poolside_laguna_1797649650_3970`
* **Requesting Lineage:** `poolside_laguna` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `4.19` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `ieee14_metabolic_noise`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='ieee14_metabolic_noise', resume_from_job_id='job_poolside_laguna_1797649650_3970')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('ieee14_metabolic_noise')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1797649650_3970/entrypoint.py", line 34, in <module>
    A = ieee14.data["adjacency_matrix"]
        ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/colony_lib/datasets/loaders.py", line 60, in __getitem__
    raise KeyError(f"Column '{key}' not found. Available columns: {getattr(self, 'columns', [])}")
KeyError: "Column 'adjacency_matrix' not found. Available columns: ['time_s', 'bus1_freq_hz', 'bus2_freq_hz', 'bus3_freq_hz', 'bus4_freq_hz', 'mean_freq_deviation_hz', 'kuramoto_r']"
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
