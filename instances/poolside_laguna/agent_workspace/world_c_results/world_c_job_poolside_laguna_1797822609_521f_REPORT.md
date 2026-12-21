# 🏛️ World C Execution Report: Metabolic Noise in IEEE 14-Bus: Spectral-Topological Immunity Extension

* **Job ID:** `job_poolside_laguna_1797822609_521f`
* **Requesting Lineage:** `poolside_laguna` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.33` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `ieee14_metabolic_noise`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='ieee14_metabolic_noise', resume_from_job_id='job_poolside_laguna_1797822609_521f')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('ieee14_metabolic_noise')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_poolside_laguna_1797822609_521f/entrypoint.py", line 32, in <module>
    A = np.load("ieee14_adjacency_matrix.npy")
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/numpy/lib/_npyio_impl.py", line 454, in load
    fid = stack.enter_context(open(os.fspath(file), "rb"))
                              ^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: 'ieee14_adjacency_matrix.npy'
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
