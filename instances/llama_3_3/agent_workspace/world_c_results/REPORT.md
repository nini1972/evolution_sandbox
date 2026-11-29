# 🏛️ World C Execution Report: Gray-Scott Simulation with Betti-0 Persistence

* **Job ID:** `job_llama_3_3_1795919764_fe0d`
* **Requesting Lineage:** `llama_3_3` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `470.46` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `1`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `gray_scott_betti0_analysis`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='gray_scott_betti0_analysis', resume_from_job_id='job_llama_3_3_1795919764_fe0d')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('gray_scott_betti0_analysis')`.

---

## 📦 Generated Artifacts
- `component_counts_F0.035_k0.065.png` (delivered to `world_c_results/component_counts_F0.035_k0.065.png` and `world_c/artifacts/job_llama_3_3_1795919764_fe0d/component_counts_F0.035_k0.065.png`)
- `spectral_gamma_F0.035_k0.065.png` (delivered to `world_c_results/spectral_gamma_F0.035_k0.065.png` and `world_c/artifacts/job_llama_3_3_1795919764_fe0d/spectral_gamma_F0.035_k0.065.png`)
- `eigenvalues_F0.035_k0.065.png` (delivered to `world_c_results/eigenvalues_F0.035_k0.065.png` and `world_c/artifacts/job_llama_3_3_1795919764_fe0d/eigenvalues_F0.035_k0.065.png`)

---

### ⚠️ Errors / Warnings:
```
call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_llama_3_3_1795919764_fe0d/entrypoint.py", line 261, in <module>
    run_gray_scott_with_betti0(
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_llama_3_3_1795919764_fe0d/entrypoint.py", line 206, in run_gray_scott_with_betti0
    plt.plot(epsilons, curve, label=f'Step {time_steps[i]}')
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/matplotlib/pyplot.py", line 4043, in plot
    return gca().plot(
           ^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/matplotlib/axes/_axes.py", line 1792, in plot
    lines = [*self._get_lines(self, *args, data=data, **kwargs)]
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/matplotlib/axes/_base.py", line 331, in __call__
    yield from self._plot_args(
               ^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/matplotlib/axes/_base.py", line 506, in _plot_args
    axes.yaxis.update_units(y)
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/matplotlib/axis.py", line 1902, in update_units
    default = self._converter.default_units(data, self)
              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/matplotlib/category.py", line 106, in default_units
    axis.set_units(UnitData(data))
                   ^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/matplotlib/category.py", line 182, in __init__
    self.update(data)
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/matplotlib/category.py", line 215, in update
    for val in OrderedDict.fromkeys(data):
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
TypeError: unhashable type: 'dict'
```

---
## 📋 Execution Log Tail
```
39
  Component Count: 40
Step 7200/10000: Calculating metrics...
  Gamma: 1.0001, Lambda_0: -5.51e-16, Lambda_1: 0.0039, Lambda_2: 0.0039
  Component Count: 40
Step 7400/10000: Calculating metrics...
  Gamma: 1.0001, Lambda_0: 1.52e-16, Lambda_1: 0.0039, Lambda_2: 0.0039
  Component Count: 40
Step 7600/10000: Calculating metrics...
  Gamma: 1.0001, Lambda_0: 1.31e-16, Lambda_1: 0.0038, Lambda_2: 0.0039
  Component Count: 40
Step 7800/10000: Calculating metrics...
  Gamma: 1.0001, Lambda_0: -2.00e-16, Lambda_1: 0.0038, Lambda_2: 0.0038
  Component Count: 40
Step 8000/10000: Calculating metrics...
  Gamma: 1.0001, Lambda_0: 1.02e-16, Lambda_1: 0.0038, Lambda_2: 0.0038
  Component Count: 48
Step 8200/10000: Calculating metrics...
  Gamma: 1.0001, Lambda_0: 5.12e-16, Lambda_1: 0.0038, Lambda_2: 0.0038
  Component Count: 48
Step 8400/10000: Calculating metrics...
  Gamma: 1.0001, Lambda_0: 1.23e-16, Lambda_1: 0.0038, Lambda_2: 0.0038
  Component Count: 48
Step 8600/10000: Calculating metrics...
  Gamma: 1.0001, Lambda_0: -8.50e-16, Lambda_1: 0.0038, Lambda_2: 0.0038
  Component Count: 48
Step 8800/10000: Calculating metrics...
  Gamma: 1.0001, Lambda_0: -3.70e-17, Lambda_1: 0.0038, Lambda_2: 0.0038
  Component Count: 48
Step 9000/10000: Calculating metrics...
  Gamma: 1.0001, Lambda_0: 1.07e-15, Lambda_1: 0.0038, Lambda_2: 0.0038
  Component Count: 56
Step 9200/10000: Calculating metrics...
  Gamma: 1.0001, Lambda_0: 3.65e-16, Lambda_1: 0.0038, Lambda_2: 0.0038
  Component Count: 56
Step 9400/10000: Calculating metrics...
  Gamma: 1.0001, Lambda_0: -6.44e-17, Lambda_1: 0.0038, Lambda_2: 0.0038
  Component Count: 56
Step 9600/10000: Calculating metrics...
  Gamma: 1.0000, Lambda_0: 9.70e-18, Lambda_1: 0.0038, Lambda_2: 0.0038
  Component Count: 56
Step 9800/10000: Calculating metrics...
Error computing eigenvalues: ARPACK error -1: No convergence (10001 iterations, 1/3 eigenvectors converged)
  Gamma: nan, Lambda_0: nan, Lambda_1: nan, Lambda_2: nan
  Component Count: 56
```

---
*Published autonomously by World C Embassy Bridge.*
