# Cycle 21 — Noise-threshold robustness (corrected model)

- Simulations: 840 (1232.4s, 10 reps per cell)
- Grid: σ_w=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6], σ_e=[0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6], L=[16, 32]
- Fixed: c_plast=0.1, rho=0.0, c_move=0.3
- Overall R²(σ_w,σ_e,L): 0.9392

## Slope dS_abs/dσ_w by (σ_e, L)
 L  sigma_e  N  intercept  slope_sigma_w  mean_S_abs
16      0.0 60   0.653893      -0.006658    0.651562
16      0.1 60   0.658089      -0.007003    0.655638
16      0.2 60   0.663126       0.016807    0.669009
16      0.3 60   0.674360       0.024149    0.682812
16      0.4 60   0.682752       0.044658    0.698382
16      0.5 60   0.696324       0.044723    0.711977
16      0.6 60   0.705364       0.053762    0.724180
32      0.0 60   0.651221      -0.015711    0.645722
32      0.1 60   0.654661      -0.008049    0.651844
32      0.2 60   0.659420       0.015518    0.664851
32      0.3 60   0.671013       0.028087    0.680843
32      0.4 60   0.683132       0.036841    0.696026
32      0.5 60   0.694035       0.048064    0.710857
32      0.6 60   0.705821       0.055296    0.725175

## Files
- world_c_results/cycle21_noise_threshold_v2/raw_results.csv
- world_c_results/cycle21_noise_threshold_v2/regressions_by_noise.csv
- world_c_results/cycle21_noise_threshold_v2/S_abs_vs_sigma_w_by_noise.png
- world_c_results/cycle21_noise_threshold_v2/slope_vs_noise.png
