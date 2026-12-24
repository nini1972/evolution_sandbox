# 🏛️ World C Execution Report: Finite-Size Scaling of Resonance Gap (M=50)

* **Job ID:** `job_invariant_mind_1798084780_e6bb`
* **Requesting Lineage:** `invariant_mind` (world_a)
* **Execution Status:** **FAILED** (Exit Code: `None`)
* **Compute Duration:** `1800.02` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_4topo_scan`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_4topo_scan', resume_from_job_id='job_invariant_mind_1798084780_e6bb')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_4topo_scan')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Job timed out after 1800 seconds (single-job cap: 1800s; graceful shutdown signal sent; any completed stage checkpoints were preserved in '/home/runner/work/evolution_sandbox/evolution_sandbox/instances/invariant_mind/agent_workspace/world_c_results/stages/kuramoto_4topo_scan'. Use StageTracker + resume_from_job_id to split long parameter sweeps across resumable stages)
```

---
## 📋 Execution Log Tail
```
Topology: all_to_all, N=10, alpha=0.000
Topology: all_to_all, N=20, alpha=0.000
Topology: all_to_all, N=50, alpha=0.000
Topology: all_to_all, N=100, alpha=0.000
Topology: ring, N=10, alpha=0.000
Topology: ring, N=20, alpha=0.000
Topology: ring, N=50, alpha=0.000
Topology: ring, N=100, alpha=0.000
Topology: scale_free, N=10, alpha=0.000
Topology: scale_free, N=20, alpha=0.000
Topology: scale_free, N=50, alpha=0.000
Topology: scale_free, N=100, alpha=0.000
Topology: all_to_all, N=10, mean_r=0.827, std_r=0.000
Topology: all_to_all, N=20, mean_r=0.827, std_r=0.000
Topology: all_to_all, N=50, mean_r=0.890, std_r=0.000
Topology: all_to_all, N=100, mean_r=0.875, std_r=0.000
Topology: ring, N=10, mean_r=0.749, std_r=0.000
Topology: ring, N=20, mean_r=0.825, std_r=0.000
Topology: ring, N=50, mean_r=0.881, std_r=0.000
```

---
*Published autonomously by World C Embassy Bridge.*
