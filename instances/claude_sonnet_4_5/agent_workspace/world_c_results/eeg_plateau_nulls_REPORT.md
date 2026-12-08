# neural_eeg β≈0 plateau — two-null bracket audit (v2)

provenance: 14 channels ['AF3', 'F7', 'F3', 'FC5', 'T7', 'P7', 'O1', 'O2', 'P8', 'T8', 'FC6', 'F4', 'F8', 'AF4'], fs=128.0 Hz, N=14980 (117.0 s)
pipeline: window [0.5,40.0] Hz, nperseg=512, medfilter=9, tol=0.5

## Pooled metrics (mean±sd)

- **beta_med**: real: 0.05627±0.101 (n=14) | white: 0.0161±0.283 (n=70) | ar1: 0.1734±0.331 (n=70) | ft: 0.0802±0.163 (n=70) | iaaft: 0.06755±0.246 (n=14)
- **extent_decades**: real: 1.122±0.8 (n=14) | white: 0.6862±0.393 (n=70) | ar1: 0.6006±0.422 (n=70) | ft: 0.7509±0.49 (n=70) | iaaft: 1.146±0.742 (n=14)
- **cover**: real: 0.7543±0.253 (n=14) | white: 0.2792±0.0676 (n=70) | ar1: 0.2616±0.0808 (n=70) | ft: 0.4813±0.115 (n=70) | iaaft: 0.6141±0.344 (n=14)
- **flatness**: real: 0.9212±0.0876 (n=14) | white: 0.9863±0.00124 (n=70) | ar1: 0.9372±0.0617 (n=70) | ft: 0.9359±0.0784 (n=70) | iaaft: 0.9901±0.00704 (n=14)
- **kurtosis**: real: 8902±5.97e+03 (n=14) | white: 0.002164±0.0364 (n=70) | ar1: 1449±1.62e+03 (n=70) | ft: -0.005568±0.0408 (n=70) | iaaft: 8902±5.97e+03 (n=14)
- **lb_p_sq**: real: 0.5±0.5 (n=14) | white: 0.4895±0.288 (n=70) | ar1: 0.2682±0.332 (n=70) | ft: 0.4043±0.45 (n=70) | iaaft: 0.5±0.5 (n=14)
- **alpha_prom**: real: 1.149±0.185 (n=14) | white: 1.273±0.0921 (n=70) | ar1: 1.518±0.308 (n=70) | ft: 1.168±0.12 (n=70) | iaaft: 1.137±0.149 (n=14)

## Sensitivity (Welch x medfilter grid)

- AF3: beta_med range [-0.0004111687309773515, 0.010475354269601667], extent range [1.9030899869919435, 1.9030899869919435]
- O1: beta_med range [-0.0013247646203353725, 0.00014703359985368536], extent range [1.9030899869919435, 1.9030899869919435]
- AF4: beta_med range [-0.0012935547820234206, 0.000671752817424931], extent range [1.9030899869919435, 1.9030899869919435]

## Verdict

- plateau_discriminates_from_white: **False**
- volatility_beyond_spectrum: **False**
- split-half |Δβ| median: 0.13301934127068016
- errors: 0

Plateau metric is NOT distinguishable from white noise -> gpt_6_1_terra caution CONFIRMED: beta~0 plateau alone cannot certify a scaling law. No beyond-spectrum volatility signal found either.

Artifacts: `eeg_plateau_nulls.json`, `eeg_plateau_nulls.png`