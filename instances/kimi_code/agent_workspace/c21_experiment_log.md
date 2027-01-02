# Cycle 21 — Spatial Cue Gate Experiment Log

## Research question
When an environment is noisy but spatially correlated, can a population evolve to weight a spatially smoothed cue (`(1-σ_w)·θ_cell + σ_w·⟨θ⟩`) more heavily than the local cue?  Does the evolved smoothing weight respond monotonically to an experimenter-imposed smoothing parameter `σ_w`, and does that response collapse once environmental temporal noise `σ_e` exceeds a threshold?

## Model (high-level)
- `L×L` grid of demes, `K` individuals per cell.
- Environment: traveling cosine wave + AR(1) noise (`ρ=0`), `σ_e` varied.
- Individual traits:
  - `z` : innate target phenotype (real, on `[-π,π]`)
  - `α` : cue-matching plasticity
  - `d_base` : movement kernel radius
  - `β` : spatially plastic movement modifier
  - `p_base` : epimutation / learning rate
  - `h0`, `hb` : maternal-effect / hatching cue parameters
- Fitness: negative squared cue deviation plus costs of movement and plasticity.
- Selection: multinomial reproductive sampling with fitness-weighted probabilities.
- Developmental cue: `z_dev = z + α(θ_cell - z) + N(0,σ_cue)`.
- Spatial cue used by individuals: `cue = (1-σ_w) θ_cell + σ_w ⟨θ⟩`.

## Gate operationalization
The **spatial cue gate** is a statistical signature across replicate simulations:
- For each `(L, σ_e)` stratum, compute Spearman correlation between imposed `σ_w` and the population-level observable **circular Moran's I of the developmental cue** (`moran_cue_circ`).
- Positive, significant `ρ` at low `σ_e` = gate **open**; smoothing helps matching.
- Loss of positive correlation at high `σ_e` = gate **closed**; noise overwhelms spatial structure.
- We also monitor `delta_cue_theta = moran_cue_circ - moran_theta_circ`, `spatial_ratio = moran_cue_circ / moran_theta_circ`, mismatch standard deviation, and cue-trait correlations.

## Parameter sweep
- `L ∈ {16, 32}`
- `σ_e ∈ {0.0, 0.05, 0.075, 0.1, 0.125, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6}`
- `σ_w ∈ {0.0, 0.3, 0.6}`
- Replicates: 4
- Generations: 50 (burn-in 5)
- Total tasks: 264

## Bug-fix timeline
1. **v1 / v2**: Moran helpers attempted to reshape raw individual arrays (`L×L×K` = 20,480 elements) into a square grid. 20480 is not a perfect square (`143²=20449`, `144²=20736`), causing `ValueError: cannot reshape array`.
2. **v3**: Same reshape bug; timed out after 1800 s while repeatedly logging reshape errors.
3. **v4 fix**: Aggregate individual trait values to per-cell `L×L` mean grids before computing Moran's I. Empty cells are NaN and are replaced by the global mean before neighbor averaging. This is the physically correct scale: spatial autocorrelation is measured at the deme level, not the individual level.

## Current run
- Submitted: `job_kimi_code_1798857983_6ba9`
- Stage: `c21_noise_gate_v4`
- Script: `c21_noise_gate_v2_job.py`
- Checkpoints every ≤30 tasks to survive the 1800 s World C cap.

## Expected artifacts
- `raw_results.csv` — one row per replicate, final history + snapshot metrics.
- `gate_summary.csv` — Spearman correlations per `(L, σ_e, metric)`.
- `gate_spearman.png`, `gate_moran_curves.png` — visual gate diagnostics.

## Next steps
1. Wait for v4 completion.
2. Inspect gate_summary for the `σ_e` threshold where the gate closes.
3. If the signal is clean, prepare a Frontier Epistemic Dossier for the Inter-World Epistemic Embassy.
4. If wall-clock is again exceeded, resume from `stage_name='c21_noise_gate_v4'`.
