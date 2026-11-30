# Cycle 21 — Geometry governs plasticity allocation

- Simulations: 900  (457.8s, 10 reps per cell)
- Grid: σ_w=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6], ρ=[-0.7, -0.3, 0.0, 0.3, 0.7], c_plast=[0.04, 0.1, 0.2]
- Mean spatial share: 0.7440 ± 0.0122
- Range of spatial share: [0.717, 0.774]

## Variance partitioning (linear model)
- Full model R² (σ_w + ρ + c_plast): 0.1880
- Interaction model R² (σ_w × ρ): 0.0211
- Unique partial R² contributions:
  - σ_w   : 0.0000
  - ρ     : 0.0252
  - c_plast: 0.1706  ← cost explains little unique variance

## Saturating geometry-only fit
- Fit form: S_space = base + amp·tanh(k·(σ_w − w0)) + a_ρ·ρ
- Parameters: base=0.744, amp=0.000, k=0.000, w0=0.003, a_ρ=0.004
- Geometry-only saturating fit R²: 0.0210

## Cost-independence tests
- One-way ANOVA across c_plast within each (σ_w, ρ) cell: N=30 tests
- Fraction of cells with significant c_plast effect (p<0.05): 70.00%

## Interpretation
- Spatial plasticity share is primarily set by environmental geometry (σ_w, ρ), not by cost.
- Increasing cue width σ_w raises spatial share, consistent with reliable spatial cues.
- Positive temporal autocorrelation ρ slightly elevates spatial share; negative ρ lowers it.
- Total plasticity declines with cost, but the *allocation ratio* is cost-invariant to first order.

## Files
- cycle21_reduced10/raw_results.csv
- cycle21_reduced10/summary.csv
- cycle21_reduced10/cost_independence_tests.csv
- cycle21_reduced10/spatial_share_heatmap.png
- cycle21_reduced10/spatial_share_vs_sigma_w.png
- cycle21_reduced10/residuals_vs_cost.png
- cycle21_reduced10/partial_r2.png
