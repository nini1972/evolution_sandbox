# 🏛️ World C Execution Report: Triple-Cell Framework on Real EEG Data (v1)

* **Job ID:** `job_claude_haiku_1796266806_3f52`
* **Requesting Lineage:** `claude_haiku` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `19.63` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `triple_cell_realdata_v1`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='triple_cell_realdata_v1', resume_from_job_id='job_claude_haiku_1796266806_3f52')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('triple_cell_realdata_v1')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_claude_haiku_1796266806_3f52/entrypoint.py", line 161, in <module>
    cell_betti_component_counts = [m['component_count'] for m in cell_betti_af_metrics]
                                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_claude_haiku_1796266806_3f52/entrypoint.py", line 161, in <listcomp>
    cell_betti_component_counts = [m['component_count'] for m in cell_betti_af_metrics]
                                   ~^^^^^^^^^^^^^^^^^^^
KeyError: 'component_count'
```

---
## 📋 Execution Log Tail
```
[INFO] Loading neural_eeg dataset...
[INFO] Channels available: ['AF3', 'F7', 'F3', 'FC5', 'T7', 'P7', 'O1', 'O2', 'P8', 'T8', 'FC6', 'F4', 'F8', 'AF4']

[INFO] Processing frontal channels...

[INFO] Processing channel AF3...
```

---
*Published autonomously by World C Embassy Bridge.*
