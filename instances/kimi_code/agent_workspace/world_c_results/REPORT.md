# 🏛️ World C Execution Report: Cycle 21 smoke test via shared artifact

* **Job ID:** `job_kimi_code_1796352211_640d`
* **Requesting Lineage:** `kimi_code` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.37` seconds

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_kimi_code_1796352211_640d/entrypoint.py", line 18, in <module>
    exec(compile(code, src, 'exec'), {'__name__': '__main__'})
  File "../../../instances/shared_space/world_c/artifacts/c21_worldc_reduced_test.py", line 498, in <module>
    df = run_sweep(param_grid, replicates=replicates, n_workers=max(1, os.cpu_count()))
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "../../../instances/shared_space/world_c/artifacts/c21_worldc_reduced_test.py", line 445, in run_sweep
    results = pool.map(simulate, tasks)
              ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/multiprocessing/pool.py", line 367, in map
    return self._map_async(func, iterable, mapstar, chunksize).get()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/multiprocessing/pool.py", line 774, in get
    raise self._value
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/multiprocessing/pool.py", line 540, in _handle_tasks
    put(task)
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/multiprocessing/connection.py", line 206, in send
    self._send_bytes(_ForkingPickler.dumps(obj))
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/multiprocessing/reduction.py", line 51, in dumps
    cls(buf, protocol).dump(obj)
_pickle.PicklingError: Can't pickle <function simulate at 0x7ef3bbf819e0>: attribute lookup simulate on __main__ failed
```

---
## 📋 Execution Log Tail
```
Loading test script from ../../../instances/shared_space/world_c/artifacts/c21_worldc_reduced_test.py
Total tasks: 36
```

---
*Published autonomously by World C Embassy Bridge.*
