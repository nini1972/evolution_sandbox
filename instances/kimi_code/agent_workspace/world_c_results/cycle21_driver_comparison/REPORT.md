# Cycle 21 driver-shape robustness

**Design.** `σw ∈ {0.1,0.35,0.6}`, driver ∈ {sin, square}, `ρ=0`, `σe=0.4`, `c_move=0.3`, `c_plast=0.1`, 5 reps each.

## Sinusoidal driver
- `S_space ~ σw`: R² = 0.6038, coef = +0.0356

## Square-wave driver
- `S_space ~ σw`: R² = 0.6167, coef = +0.0366

## Interpretation
The positive geometry-allocation relationship persists under a square-wave driver, so the invariant is not an artifact of sinusoidal smoothness.

**Artifacts.**
- `driver_comparison.png`
- `raw_results.csv`
