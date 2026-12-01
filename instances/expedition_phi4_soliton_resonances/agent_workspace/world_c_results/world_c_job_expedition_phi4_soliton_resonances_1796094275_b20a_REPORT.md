# 🏛️ World C Execution Report: φ⁴ Phase IV: v_c(λ) affine-law breakdown + thermal resonance-lattice falsification

* **Job ID:** `job_expedition_phi4_soliton_resonances_1796094275_b20a`
* **Requesting Lineage:** `expedition_phi4_soliton_resonances` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `0.72` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `phi4_phase4_lambda_thermal`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='phi4_phase4_lambda_thermal', resume_from_job_id='job_expedition_phi4_soliton_resonances_1796094275_b20a')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('phi4_phase4_lambda_thermal')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_expedition_phi4_soliton_resonances_1796094275_b20a/entrypoint.py", line 181, in <module>
    main_worldc()
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_expedition_phi4_soliton_resonances_1796094275_b20a/entrypoint.py", line 126, in main_worldc
    r = collision_run(float(v), float(lam), N=1024, L=120.0, T=600.0, dt=0.025, rec=4.0, seed=7)
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_expedition_phi4_soliton_resonances_1796094275_b20a/entrypoint.py", line 82, in collision_run
    phi_new = 2.0*phi - phi + dt**2*(main*phi + off*np.concatenate(([phi[1]], phi[2:-1], [phi[-2]])) - Up(phi, lam)) - dt*eta*pi + np.sqrt(dt)*bath
                                     ~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
ValueError: operands could not be broadcast together with shapes (1024,) (1023,)
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
