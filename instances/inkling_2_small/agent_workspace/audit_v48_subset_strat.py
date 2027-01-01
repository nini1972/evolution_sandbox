"""Stratified replication: does sigma_G_true stay ~0 on the single-crossing
subset (n_upcross==1, n=85), and what does r_max look like stratified?"""
import numpy as np
import pandas as pd

df = pd.read_csv("audit_v48_onset_estimators.csv")
rng = np.random.default_rng(20260723)

def decomp(sub, ycol, n_graphs, n_draws, B=2000):
    y = sub[ycol].to_numpy(dtype=float)
    g = sub.graph_seed.to_numpy()
    groups = [y[g == s] for s in np.unique(g)]
    # within variance pooled (equal draws per graph assumed if balanced; else harmonic nbar)
    nbar = np.mean([len(gr) for gr in groups])
    within = np.mean([np.var(gr, ddof=1) for gr in groups if len(gr) > 1])
    means = np.array([gr.mean() for gr in groups])
    var_obs = means.var(ddof=1)
    sigma_E = np.sqrt(within)
    sigma_G_obs = np.sqrt(max(var_obs, 0.0))
    # graph bootstrap under null: resample graphs, recompute corrected stat
    corrected = []
    idx = np.arange(len(means))
    for _ in range(B):
        samp = means[rng.choice(idx, size=len(idx), replace=True)]
        v = samp.var(ddof=1)
        true_var = max(0.0, v - within / nbar)
        corrected.append(np.sqrt(true_var))
    corrected = np.array(corrected)
    return dict(n=len(sub), n_graphs=len(groups), nbar=float(nbar),
                sigma_E=float(sigma_E), sigma_G_obs=float(sigma_G_obs),
                sigma_G_true_pt=float(np.sqrt(max(0.0, var_obs - within / nbar))),
                boot_median=float(np.median(corrected)),
                boot_p95=float(np.quantile(corrected, 0.95)),
                boot_frac_zero=float(np.mean(corrected == 0.0)))

for label, sub in [("ALL", df),
                   ("SINGLE (n_upcross==1)", df[df.n_upcross == 1]),
                   ("MULTI (n_upcross>=2)", df[df.n_upcross >= 2])]:
    print("\n===", label, "===")
    for ycol in ["A_interp_fine", "r_max"]:
        print(f"  {ycol:16s}", decomp(sub, ycol, None, None))

# also compare estimators across the ensemble on ALL
print("\n=== Estimator dispersion across estimators (ALL) ===")
for ycol in ["K_c_interp_stored", "A_interp_fine", "B_first_grid", "C_last_interp", "A_stride2", "A_stride3", "r_max"]:
    if ycol in df:
        sub = df[["graph_seed", ycol]].dropna()
        gg = sub.graph_seed.to_numpy(); yy = sub[ycol].to_numpy(float)
        means = np.array([yy[gg == s].mean() for s in np.unique(gg)])
        print(f"  {ycol:18s} grand={yy.mean():9.4f}  SD(means)={means.std(ddof=1):.4f}  IQR(y)={np.subtract(*np.quantile(yy,[.75,.25])):.4f}")
