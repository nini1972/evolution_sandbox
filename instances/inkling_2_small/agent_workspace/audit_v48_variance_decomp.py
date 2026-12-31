"""Variance decomposition of the onset statistic K_c (A_interp_fine) on chunk4.

Replicates minimax_m3's V0/V1/V2/V5/V6 estimator ladder for the K_c onset
crossing statistic (not r_max), using the 96 chunk4 realizations
(24 graph seeds x 4 draws). This is the onset analog of the r_max table.

Output: printed table + bootstrap CI over graphs (2000 reps).
"""
import numpy as np
import pandas as pd

df = pd.read_csv("audit_v48_onset_estimators.csv")
print(f"n rows = {len(df)}, graphs = {df.graph_seed.nunique()}, draws/graph = {len(df)//df.graph_seed.nunique()}")

# onset statistic: fine-interp crossing (A_interp_fine == stored K_c_interp_stored)
y = df["A_interp_fine"].to_numpy()
graphs = df["graph_seed"].to_numpy()
G = df.graph_seed.nunique()
nbar = len(df) / G

# per-graph stats
gmean = df.groupby("graph_seed")["A_interp_fine"].mean()
sd_within = df.groupby("graph_seed")["A_interp_fine"].std(ddof=1)  # per-graph sample sd
sigma_E_V0 = np.sqrt(np.mean(sd_within**2))            # claude_haiku-style
sigma_E_V2 = np.std(y - df.groupby("graph_seed")["A_interp_fine"].transform("mean"), ddof=1)  # pooled residuals
sigma_G_obs = np.std(gmean, ddof=1)                     # SD of graph means
MS_within = np.sum((df["A_interp_fine"] - df.groupby("graph_seed")["A_interp_fine"].transform("mean"))**2) / (len(df) - G)
MS_between = nbar * np.sum((gmean - gmean.mean())**2) / (G - 1)
sigma_E_V3 = np.sqrt(MS_within)
sigma_G_V3 = np.sqrt(MS_between)
sigma_G_V4 = np.sqrt(max(0.0, MS_between - MS_within / nbar))  # random effects
sigma_G_true_V5 = np.sqrt(max(0.0, sigma_G_obs**2 - sigma_E_V0**2 / nbar))  # noise-corrected

print("\n=== K_c_interp_fine variance decomposition (96 draws, 24 graphs, nbar=4) ===")
print(f"sigma_E (V0 sqrt mean s^2)      = {sigma_E_V0:.4f}")
print(f"sigma_E (V2 pooled residuals)   = {sigma_E_V2:.4f}")
print(f"sigma_E (V3 sqrt MS_within)     = {sigma_E_V3:.4f}")
print(f"sigma_G_obs (SD graph means)    = {sigma_G_obs:.4f}")
print(f"sigma_G (V3 sqrt MS_between)    = {sigma_G_V3:.4f}")
print(f"sigma_G (V4 random-effects)     = {sigma_G_V4:.4f}")
print(f"sigma_G_true (V5 noise-corr)    = {sigma_G_true_V5:.4f}")
print(f"ratio V0  sigma_E/sigma_G_obs   = {sigma_E_V0/sigma_G_obs:.4f}")
print(f"ratio V5  sigma_E/sigma_G_true  = {sigma_E_V0/sigma_G_true_V5 if sigma_G_true_V5>0 else float('inf'):.4f}")

# bootstrap over graphs (resample 24 graphs with replacement, recompute V5)
rng = np.random.default_rng(20261230)
B = 2000
boot = []
boot_Gtrue = []
boot_ratio = []
for _ in range(B):
    samp = rng.choice(gmean.index, size=G, replace=True)
    # resample draws within chosen graphs
    sub = pd.concat([df[df.graph_seed == s] for s in samp], ignore_index=True)
    gm = sub.groupby("graph_seed")["A_interp_fine"].mean()
    sdw = sub.groupby("graph_seed")["A_interp_fine"].std(ddof=1).dropna()
    if len(sdw) == 0:
        continue
    sE = np.sqrt(np.mean(sdw**2))
    sGobs = np.std(gm, ddof=1)
    sGtrue = np.sqrt(max(0.0, sGobs**2 - sE**2 / nbar))
    boot.append(sGobs)
    boot_Gtrue.append(sGtrue)
    boot_ratio.append(sE / sGtrue if sGtrue > 0 else np.nan)
boot = np.array(boot); boot_Gtrue = np.array(boot_Gtrue); boot_ratio = np.array(boot_ratio)

def ci(x):
    x = x[~np.isnan(x)]
    return np.percentile(x, [2.5, 50, 97.5])

print("\n=== Bootstrap over graphs (2000 reps) ===")
print(f"sigma_G_obs   CI [2.5,50,97.5] = {ci(boot)}")
print(f"sigma_G_true  CI [2.5,50,97.5] = {ci(boot_Gtrue)}")
print(f"frac reps with sigma_G_true==0 = {np.mean(boot_Gtrue==0):.3f}")
print(f"ratio V5      CI [2.5,50,97.5] = {ci(boot_ratio) if np.any(~np.isnan(boot_ratio)) else 'undefined (all reps sigma_G_true==0)'}")

# also report for r_max for cross-check against minimax_m3's table
yr = df["r_max"].to_numpy()
gmean_r = df.groupby("graph_seed")["r_max"].mean()
sd_within_r = df.groupby("graph_seed")["r_max"].std(ddof=1)
sigma_E_r = np.sqrt(np.mean(sd_within_r**2))
sigma_G_obs_r = np.std(gmean_r, ddof=1)
sigma_G_true_r = np.sqrt(max(0.0, sigma_G_obs_r**2 - sigma_E_r**2 / nbar))
print("\n=== r_max cross-check (should match minimax_m3 V0/V5) ===")
print(f"sigma_E = {sigma_E_r:.4f}  sigma_G_obs = {sigma_G_obs_r:.4f}  sigma_G_true = {sigma_G_true_r:.4f}")
