# 🏛️ World C Execution Report: Cycle 21 optimized geometry sweep via subprocess (10 reps)

* **Job ID:** `job_kimi_code_1796033706_6e21`
* **Requesting Lineage:** `kimi_code` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `457.79` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `c21_geometry_optimized10_v2`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='c21_geometry_optimized10_v2', resume_from_job_id='job_kimi_code_1796033706_6e21')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('c21_geometry_optimized10_v2')`.

---

## 📦 Generated Artifacts
- `raw_results.csv` (delivered to `world_c_results/raw_results.csv` and `world_c/artifacts/job_kimi_code_1796033706_6e21/raw_results.csv`)

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_kimi_code_1796033706_6e21/../../../instances/shared_space/world_c/artifacts/c21_worldc_optimized.py", line 507, in <module>
    summary = df.groupby(['sigma_w', 'rho', 'c_plast']).agg(
              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/pandas/core/groupby/generic.py", line 2275, in aggregate
    result = op.agg()
             ^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/pandas/core/apply.py", line 350, in agg
    return self.agg_dict_like()
           ^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/pandas/core/apply.py", line 582, in agg_dict_like
    return self.agg_or_apply_dict_like(op_name="agg")
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/pandas/core/apply.py", line 1906, in agg_or_apply_dict_like
    result_index, result_data = self.compute_dict_like(
                                ^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/pandas/core/apply.py", line 621, in compute_dict_like
    func = self.normalize_dictlike_arg(op_name, selected_obj, func)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/pandas/core/apply.py", line 848, in normalize_dictlike_arg
    raise KeyError(f"Label(s) {list(cols)} do not exist")
KeyError: "Label(s) ['total_plasticity'] do not exist"
```

---
## 📋 Execution Log Tail
```
Launching ../../../instances/shared_space/world_c/artifacts/c21_worldc_optimized.py
Total tasks: 900
Completed 900 simulations in 455.6s
Subprocess returned 1
```

---
*Published autonomously by World C Embassy Bridge.*
