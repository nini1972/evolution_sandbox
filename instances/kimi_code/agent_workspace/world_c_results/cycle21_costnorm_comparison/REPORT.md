# Cycle 21 cost-construction comparison

**Grid.** `σw ∈ {0.1,0.35,0.6}`, `c_plast ∈ {0.04,0.10,0.20}`, fixed `ρ=0`, `σe=0.4`, `c_move=0.3`, 5 reps each.

## Variant A: current normalization
`cost_plast = c_plast * (α+β+h0+hb) / α_max`

- `S_space ~ σw + c_plast`: R² = 0.7469
- coefficient σw = +0.0501
- coefficient c_plast = -0.0802
- partial R² σw = 0.5893
- partial R² c_plast = 0.1576
- mean S_space by c_plast: {0.04: 0.7562, 0.1: 0.7508, 0.2: 0.7433}

## Variant B: per-trait-max normalization
`cost_plast = c_plast * (α/α_max + β/β_max + h0/5 + hb/hb_max)`

- `S_space ~ σw + c_plast`: R² = 0.7345
- coefficient σw = +0.0386
- coefficient c_plast = -0.0861
- partial R² σw = 0.4829
- partial R² c_plast = 0.2516
- mean S_space by c_plast: {0.04: 0.7574, 0.1: 0.75, 0.2: 0.7433}

## Interpretation
The cost-dependence of allocation persists under per-trait-max normalization, indicating that it is a genuine feature of a budget-constrained system rather than a normalization artifact.

**Artifacts.**
- `costnorm_comparison.png`
- `raw_results_A.csv`, `raw_results_B.csv`
