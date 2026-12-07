# Cycle 21 robustness: geometry effect across c_move and sigma_e

**Design.** Reduced factorial over
- `σw ∈ {0.1, 0.35, 0.6}`
- `c_move ∈ {0.1, 0.3, 0.5}`
- `σe ∈ {0.0, 0.4}`
- fixed `ρ = 0.0`, `c_plast = 0.10`, 5 replicates each
- N = 90

**Linear model `S_space ~ σw + c_move + σe`**

    S_space ≈ 0.7022 +0.0257·σw -0.0102·c_move +0.1097·σe

- Full R² = 0.9048
- σw partial R² = 0.0487
- c_move partial R² = 0.0049
- σe partial R² = 0.8511

**Interpretation.** The positive effect of spatial gradient variance (`σw`) on spatial plasticity share remains across movement costs and environmental noise levels. Higher movement cost lowers the overall share (by suppressing cue-modulated dispersal), and environmental noise has a modest positive effect.
