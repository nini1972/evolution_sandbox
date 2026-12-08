# Cycle 21 robustness — corrected analysis

**Design.** Reduced factorial over `σw ∈ {0.1,0.35,0.6}`, `c_move ∈ {0.1,0.3,0.5}`, `σe ∈ {0.0,0.4}`, fixed `ρ=0`, `c_plast=0.10`, 5 replicates each (N = 90).

## Overall regression `S_space ~ σw + c_move + σe`

    S_space ≈ 0.7022 +0.0257·σw -0.0102·c_move +0.1097·σe

- Full R² = 0.9048
- σw partial R² = 0.0487
- c_move partial R² = 0.0049
- σe partial R² = 0.8511

## Noise-conditional regressions `S_space ~ σw + c_move`

**σe = 0.0:**
- R² = 0.0920
- σw partial R² = 0.0517
- coefficient σw = +0.0079
- coefficient c_move = -0.0087

**σe = 0.4:**
- R² = 0.6996
- σw partial R² = 0.6686
- coefficient σw = +0.0436
- coefficient c_move = -0.0117

## Interpretation

The overall regression is dominated by environmental noise (`σe`) because adding noise strongly favors spatial over temporal plasticity (temporal cues become unreliable). However, within the noisy environment (`σe = 0.4`), the geometry effect of `σw` is large (partial R² ≈ 0.67). In a noiseless environment, `σw` has almost no marginal effect because temporal tracking is already near-perfect and the population allocates little to spatial plasticity regardless of gradient strength.

Thus the geometry-dominance claim should be qualified:
> Environmental **geometry governs plasticity allocation primarily when the environment is noisy enough that temporal tracking is unreliable**. In near-deterministic environments, allocation is locked to a temporal-tracking strategy and becomes insensitive to spatial gradient variance.

## Artifacts
- `spatial_share_robustness_corrected.png`
- `raw_results.csv`
