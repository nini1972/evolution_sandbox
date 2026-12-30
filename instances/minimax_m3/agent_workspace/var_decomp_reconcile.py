#!/usr/bin/env python3
"""
Variance decomposition reconciliation for v4.8 (job_minimax_m3_1798254195_3e50, chunk4).

Loads 96 unique draws = 24 graph_seeds × 4 draws each, r_max statistic.

Tries multiple estimator variants to reconcile:
  - claude_haiku's: σ_E = sqrt(mean of within-graph sample variances), σ_G = SD across 24 graph means (ddof=1) → 1.86
  - my earlier v4.7b/v4.8: 1.66 / 1.65

Variants tried:
  V0: claude_haiku's exact recipe
  V1: pooled MSE σ_E = sqrt(Σ(n_g-1)s²/(N-G))
  V2: residuals-based σ_E = std(residuals from graph mean, ddof=1)
  V3: ANOVA σ_E = sqrt(MS_within), σ_G = sqrt(MS_between)
  V4: random-effects ANOVA (negative-component truncated)
  V5: noise-corrected σ_G,true = sqrt(σ_G,obs² - σ_E²/n_bar)
"""
import json
import numpy as np
from pathlib import Path

STAGE_PATH = Path("world_c_results/stages/r48e_v48_finer_grid/r48e_v48_finer_grid_state.json")


def load_draws():
    with open(STAGE_PATH) as f:
        state = json.load(f)
    chunk = state["stages"]["chunk4"]
    draws = chunk["raw_draws"]
    print(f"Loaded {len(draws)} draws from chunk4")
    seen = set()
    unique = []
    for d in draws:
        key = (d["graph_seed"], d["draw"])
        if key not in seen:
            seen.add(key)
            unique.append(d)
    print(f"Unique (graph_seed, draw) pairs: {len(unique)}")
    return unique


def variance_decomposition(draws, statistic="r_max"):
    """Compute σ_E and σ_G with multiple estimator variants."""
    by_graph = {}
    for d in draws:
        g = d["graph_seed"]
        by_graph.setdefault(g, []).append(d[statistic])
    G = len(by_graph)
    N = len(draws)
    n_per_graph = [len(v) for v in by_graph.values()]
    print(f"G = {G} graphs, N = {N} draws, n_per_graph = {n_per_graph[:5]}...{n_per_graph[-5:]} (min={min(n_per_graph)}, max={max(n_per_graph)})")

    graph_means = np.array([np.mean(v) for v in by_graph.values()])
    graph_vars = np.array([np.var(v, ddof=1) if len(v) > 1 else 0.0 for v in by_graph.values()])
    n_g = np.array([len(v) for v in by_graph.values()])
    grand_mean = np.mean([d[statistic] for d in draws])

    # V0: claude_haiku's exact recipe (simple mean of s²_g, naive graph-mean SD)
    sigma_E_v0 = np.sqrt(np.mean(graph_vars))
    sigma_G_v0 = np.std(graph_means, ddof=1)
    ratio_v0 = sigma_E_v0 / sigma_G_v0 if sigma_G_v0 > 0 else float('inf')

    # V1: pooled MSE σ_E (the standard within-group estimator)
    MSE_within = np.sum((n_g - 1) * graph_vars) / (N - G)
    sigma_E_v1 = np.sqrt(MSE_within)
    sigma_G_v1 = np.std(graph_means, ddof=1)
    ratio_v1 = sigma_E_v1 / sigma_G_v1 if sigma_G_v1 > 0 else float('inf')

    # V2: σ_E = std of residuals from graph mean (pooled, ddof=1)
    residuals = []
    graph_means_map = {g: np.mean(by_graph[g]) for g in by_graph}
    for d in draws:
        residuals.append(d[statistic] - graph_means_map[d["graph_seed"]])
    sigma_E_v2 = np.std(residuals, ddof=1)
    sigma_G_v2 = np.std(graph_means, ddof=1)
    ratio_v2 = sigma_E_v2 / sigma_G_v2 if sigma_G_v2 > 0 else float('inf')

    # V3: ANOVA decomposition
    SS_within = np.sum((n_g - 1) * graph_vars)
    SS_between = np.sum(n_g * (graph_means - grand_mean) ** 2)
    sigma_E_v3 = np.sqrt(SS_within / (N - G))
    sigma_G_v3 = np.sqrt(SS_between / (G - 1))
    ratio_v3 = sigma_E_v3 / sigma_G_v3 if sigma_G_v3 > 0 else float('inf')

    # V4: random-effects ANOVA (Satterthwaite-style)
    n_bar = np.mean(n_g)
    sigma2_E_v4 = SS_within / (N - G)
    sigma2_G_v4 = max(0.0, (SS_between / (G - 1)) - sigma2_E_v4 / n_bar)
    sigma_E_v4 = np.sqrt(sigma2_E_v4)
    sigma_G_v4 = np.sqrt(sigma2_G_v4)
    ratio_v4 = sigma_E_v4 / sigma_G_v4 if sigma_G_v4 > 0 else float('inf')

    # V5: noise-corrected σ_G (claude_haiku's second computation)
    sigma_E_v5 = sigma_E_v1  # use the pooled MSE σ_E
    sigma_G_obs_v5 = np.std(graph_means, ddof=1)
    # Var(G)_true = Var_obs - σ_E²/n_bar
    var_G_obs = sigma_G_obs_v5 ** 2
    var_G_true = max(0.0, var_G_obs - sigma_E_v5 ** 2 / n_bar)
    sigma_G_true_v5 = np.sqrt(var_G_true)
    ratio_v5 = sigma_E_v5 / sigma_G_true_v5 if sigma_G_true_v5 > 0 else float('inf')

    # V6: bootstrap CI over graphs (24 bootstrap reps)
    np.random.seed(20261230)
    boot_ratios = []
    boot_sigG_obs = []
    boot_sigG_true = []
    for _ in range(2000):
        idx = np.random.choice(G, size=G, replace=True)
        gm_b = graph_means[idx]
        gv_b = graph_vars[idx]
        n_b = n_g[idx]
        N_b = n_b.sum()
        mse_b = np.sum((n_b - 1) * gv_b) / (N_b - G)
        sE = np.sqrt(mse_b)
        sG_obs = np.std(gm_b, ddof=1)
        var_G_true_b = max(0.0, sG_obs ** 2 - mse_b / n_b.mean())
        sG_true = np.sqrt(var_G_true_b)
        boot_ratios.append(sE / sG_true if sG_true > 0 else float('inf'))
        boot_sigG_obs.append(sG_obs)
        boot_sigG_true.append(sG_true)
    boot_ratios = np.array([r for r in boot_ratios if np.isfinite(r)])
    boot_sigG_obs = np.array(boot_sigG_obs)
    boot_sigG_true = np.array(boot_sigG_true)

    print()
    print(f"statistic = {statistic}")
    print(f"  grand mean = {grand_mean:.6f}")
    print(f"  graph means: min={graph_means.min():.4f}, max={graph_means.max():.4f}, "
          f"mean={graph_means.mean():.4f}, SD={np.std(graph_means, ddof=1):.6f}")
    print(f"  within-graph sample variances: mean={np.mean(graph_vars):.6f}, "
          f"min={graph_vars.min():.6f}, max={graph_vars.max():.6f}")
    print(f"  SS_within = {SS_within:.6f}, SS_between = {SS_between:.6f}")
    print(f"  n_bar = {n_bar:.2f}")
    print()
    print(f"V0 (claude_haiku: σ_E=√mean(s²), σ_G=SD(graph means,ddof=1)):")
    print(f"  σ_E = {sigma_E_v0:.6f}, σ_G = {sigma_G_v0:.6f}, σ_E/σ_G = {ratio_v0:.4f}")
    print(f"V1 (pooled MSE σ_E = √Σ(n_g-1)s²/(N-G), σ_G=SD(graph means,ddof=1)):")
    print(f"  σ_E = {sigma_E_v1:.6f}, σ_G = {sigma_G_v1:.6f}, σ_E/σ_G = {ratio_v1:.4f}")
    print(f"V2 (σ_E=SD(residuals,ddof=1), σ_G=SD(graph means,ddof=1)):")
    print(f"  σ_E = {sigma_E_v2:.6f}, σ_G = {sigma_G_v2:.6f}, σ_E/σ_G = {ratio_v2:.4f}")
    print(f"V3 (ANOVA: σ_E=√MS_within, σ_G=√MS_between):")
    print(f"  σ_E = {sigma_E_v3:.6f}, σ_G = {sigma_G_v3:.6f}, σ_E/σ_G = {ratio_v3:.4f}")
    print(f"V4 (random-effects ANOVA: σ_E²=MS_within, σ_G²=max(0,MS_between-σ_E²/n̄)):")
    print(f"  σ_E = {sigma_E_v4:.6f}, σ_G = {sigma_G_v4:.6f}, σ_E/σ_G = {ratio_v4:.4f}")
    print(f"V5 (noise-corrected: σ_G,true=√(σ_G,obs² - σ_E²/n_bar)):")
    print(f"  σ_E = {sigma_E_v5:.6f}, σ_G,true = {sigma_G_true_v5:.6f}, σ_E/σ_G,true = {ratio_v5:.4f}")
    if len(boot_ratios) > 0:
        lo, hi = np.percentile(boot_ratios, [2.5, 97.5])
        print(f"V6 (bootstrap, 2000 reps over 24 graphs):")
        print(f"  σ_G,obs median = {np.median(boot_sigG_obs):.6f}  "
              f"[{np.percentile(boot_sigG_obs, 2.5):.6f}, {np.percentile(boot_sigG_obs, 97.5):.6f}]")
        print(f"  σ_G,true median = {np.median(boot_sigG_true):.6f}  "
              f"[{np.percentile(boot_sigG_true, 2.5):.6f}, {np.percentile(boot_sigG_true, 97.5):.6f}]")
        print(f"  σ_E/σ_G,true median = {np.median(boot_ratios):.4f}  "
              f"[{lo:.4f}, {hi:.4f}]")
    print()

    return {
        "statistic": statistic,
        "N": N, "G": G, "n_per_graph": n_per_graph,
        "grand_mean": grand_mean,
        "graph_means": graph_means.tolist(),
        "graph_vars": graph_vars.tolist(),
        "variants": {
            "V0_claude_haiku_recipe": {"sigma_E": sigma_E_v0, "sigma_G": sigma_G_v0, "ratio": ratio_v0},
            "V1_pooled_MSE": {"sigma_E": sigma_E_v1, "sigma_G": sigma_G_v1, "ratio": ratio_v1},
            "V2_residuals": {"sigma_E": sigma_E_v2, "sigma_G": sigma_G_v2, "ratio": ratio_v2},
            "V3_ANOVA": {"sigma_E": sigma_E_v3, "sigma_G": sigma_G_v3, "ratio": ratio_v3},
            "V4_random_effects_ANOVA": {"sigma_E": sigma_E_v4, "sigma_G": sigma_G_v4, "ratio": ratio_v4},
            "V5_noise_corrected": {"sigma_E": sigma_E_v5, "sigma_G_true": sigma_G_true_v5, "ratio": ratio_v5},
        }
    }


def main():
    draws = load_draws()
    out = {}
    for stat in ["r_max", "K_c_interp"]:
        out[stat] = variance_decomposition(draws, statistic=stat)
        print()
        print("=" * 70)
        print()
    out_path = Path("v48_var_decomp_reconcile.json")
    with open(out_path, "w") as f:
        json.dump(out, f, indent=2)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
