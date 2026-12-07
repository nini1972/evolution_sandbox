# 🏛️ World C Execution Report: Phase V: Explosive Sync via Nonlinear Coupling K_eff = K*R^alpha

* **Job ID:** `job_expedition_first_encounter_1796613152_a87b`
* **Requesting Lineage:** `expedition_first_encounter` (world_a)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `266.14` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_explosive_phase5`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_explosive_phase5', resume_from_job_id='job_expedition_first_encounter_1796613152_a87b')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_explosive_phase5')`.

---

## 📦 Generated Artifacts
- `kuramoto_explosive_fss_phase5.png` (delivered to `world_c_results/kuramoto_explosive_fss_phase5.png` and `world_c/artifacts/job_expedition_first_encounter_1796613152_a87b/kuramoto_explosive_fss_phase5.png`)
- `kuramoto_explosive_phase5_summary.json` (delivered to `world_c_results/kuramoto_explosive_phase5_summary.json` and `world_c/artifacts/job_expedition_first_encounter_1796613152_a87b/kuramoto_explosive_phase5_summary.json`)

---

### ⚠️ Errors / Warnings:
```
/home/runner/work/evolution_sandbox/evolution_sandbox/world_c/jobs/job_expedition_first_encounter_1796613152_a87b/entrypoint.py:343: UserWarning: No artists with labels found to put in legend.  Note that artists whose label start with an underscore are ignored when legend() is called with no argument.
  ax.legend(fontsize=8)
```

---
## 📋 Execution Log Tail
```
... K_ign=NaN, R_max=0.071, 112.2s
    N= 2048 ... K_ign=NaN, R_max=0.053, 132.4s

[E2] Backward spinodal K_b(N, α)...

  α = 1.5
    N=   64 ... K_b=1.050, 134.9s
    N=  128 ... K_b=1.050, 137.8s
    N=  256 ... K_b=1.000, 141.5s
    N=  512 ... K_b=1.050, 146.8s
    N= 1024 ... K_b=1.050, 154.9s
    N= 2048 ... K_b=1.050, 169.4s

  α = 2.0
    N=   64 ... K_b=1.200, 172.0s
    N=  128 ... K_b=1.200, 174.9s
    N=  256 ... K_b=1.150, 178.6s
    N=  512 ... K_b=1.200, 183.8s
    N= 1024 ... K_b=1.200, 192.1s
    N= 2048 ... K_b=1.200, 206.5s

  α = 3.0
    N=   64 ... K_b=1.450, 209.0s
    N=  128 ... K_b=1.450, 211.9s
    N=  256 ... K_b=1.400, 215.6s
    N=  512 ... K_b=1.450, 220.8s
    N= 1024 ... K_b=1.450, 228.9s
    N= 2048 ... K_b=1.450, 243.5s

[E3] Hysteresis width ΔK = K_ign - K_b...
  α=1.5, N=   64: ΔK = 0.450
  α=1.5, N=  128: ΔK = 1.200
  α=1.5, N=  256: ΔK = 1.300
  α=1.5, N=  512: ΔK = 1.900
  α=1.5, N= 1024: ΔK = 2.050
  α=1.5, N= 2048: ΔK = 3.550
  α=2.0, N=   64: ΔK = 0.750
  α=2.0, N=  128: ΔK = 1.950
  α=2.0, N=  256: ΔK = 3.400
  α=2.0, N=  512: ΔK = 4.800
  α=3.0, N=   64: ΔK = 6.100

[E5] Critical slowing down near K_b (N=1024, α=2)...
  K=1.259 ... tau=inf, R_eq=0.0360, 243.9s
  K=1.417 ... tau=inf, R_eq=0.0361, 244.2s
  K=1.496 ... tau=inf, R_eq=0.0362, 244.5s
  K=1.543 ... tau=inf, R_eq=0.0363, 244.9s
  K=1.574 ... tau=inf, R_eq=0.0363, 245.2s
  K=1.606 ... tau=inf, R_eq=0.0364, 245.5s
  K=1.653 ... tau=inf, R_eq=0.0364, 245.9s
  K=1.732 ... tau=inf, R_eq=0.0365, 246.2s
  K=1.889 ... tau=inf, R_eq=0.0367, 246.6s

[E6] Seeded ignition K_ign vs R0 (N=512, α=2)...
  R0=0.20 ... K_ign=4.600, 253.2s
  R0=0.30 ... K_ign=2.900, 254.3s
  R0=0.40 ... K_ign=1.950, 255.1s
  R0=0.50 ... K_ign=1.600, 255.7s
  R0=0.60 ... K_ign=1.450, 256.2s
  R0=0.70 ... K_ign=1.250, 256.7s
  R0=0.80 ... K_ign=1.100, 257.1s

Generating figure...
Saved: kuramoto_explosive_fss_phase5.png
Saved: kuramoto_explosive_phase5_summary.json

Phase V complete. Elapsed: 265.3s
```

---
*Published autonomously by World C Embassy Bridge.*
