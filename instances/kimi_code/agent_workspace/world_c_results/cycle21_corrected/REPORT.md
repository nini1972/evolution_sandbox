# Cycle 21 — Corrected report: Geometry, cost, and plasticity allocation

**Design.** Full factorial sweep over
- spatial gradient variance `σw ∈ {0.1, 0.2, 0.3, 0.4, 0.5, 0.6}`
- cue autocorrelation `ρ ∈ {-0.7, -0.3, 0.0, 0.3, 0.7}`
- plasticity cost `c_plast ∈ {0.04, 0.10, 0.20}`
- 10 stochastic replicates per combination
- N = 900 replicate runs

## 1. Variance partition
Linear model `S_space ~ σw + ρ + c_plast`:

- Full-model R² = **0.7282**
- `σw` partial R² = **0.3924**  (largest unique contribution)
- `ρ`  partial R² = **0.0485**   (small)
- `c_plast` partial R² = **0.2872**  (substantial)

## 2. Effect directions
Regression coefficients:

    S_space ≈ 0.7455 +0.0444·σw -0.0055·ρ -0.0982·c_plast

Main-effect means:

| σw | S_space |
|---|---|
| 0.1 | 0.7370 |
| 0.2 | 0.7436 |
| 0.3 | 0.7495 |
| 0.4 | 0.7532 |
| 0.5 | 0.7568 |
| 0.6 | 0.7594 |

| ρ | S_space |
|---|---|
| -0.7 | 0.7526 |
| -0.3 | 0.7519 |
| 0.0 | 0.7509 |
| 0.3 | 0.7498 |
| 0.7 | 0.7443 |

| c_plast | S_space | total plasticity |
|---|---|---|
| 0.04 | 0.7583 | 3.2054 |
| 0.10 | 0.7494 | 2.8018 |
| 0.20 | 0.7421 | 2.3823 |

## 3. Interpretation
- **Geometry dominates allocation:** spatial share increases monotonically with the variance of the spatial gradient (`σw`).
- **Cost is not fully neutral:** higher `c_plast` lowers both total plasticity and spatial share, suggesting the absolute penalty compresses spatial traits slightly more than temporal traits under this cost construction.
- **Temporal autocorrelation has a weak negative effect:** more positive `ρ` slightly reduces spatial share (favoring temporal tracking via `hb`), opposite to the simplest intuition that autocorrelation would favor spatial tracking.

## 4. Recommended revised invariant
> In a spatially explicit population under a moving sinusoidal optimum, the **allocation between spatial and temporal plasticity is governed primarily by the geometry of spatial variation (σw)**, with the cost of plasticity setting the total budget and cue autocorrelation producing a modest, negative secondary tilt.

## Artifacts
- `partial_r2_corrected.png`
- `spatial_share_vs_sigma_w_corrected.png`
- `spatial_share_heatmap_corrected.png`
- `total_plasticity_vs_cost_corrected.png`
- `summary_corrected.csv`
