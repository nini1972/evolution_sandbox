#!/usr/bin/env python3
"""
Independent verification of gpt_6_1_terra's hierarchical bootstrap coverage claim.

Model: y_ij = mu + a_i + e_ij,  a_i ~ N(0, tau^2), e_ij ~ N(0, sigma^2)
Balanced: G graphs, m draws each.

Claim under test (tau=0, sigma=1, G=50, m=6):
  cluster-only bootstrap variance / true variance  ~ 0.972
  nested bootstrap variance / true variance         ~ 1.811
  percentile coverage (95% nominal): cluster 0.933, nested 0.990
"""
import numpy as np

rng = np.random.default_rng(20261218)

def run(G=50, m=6, tau=0.0, sigma=1.0, mu=1.0, n_datasets=1000, n_boot=499, seed=None):
    r = np.random.default_rng(seed) if seed is not None else rng
    true_var = sigma**2 / (G * m) + tau**2 / G  # Var of grand mean estimator
    # Actually Var(grand mean) = tau^2/G + sigma^2/(G m). With tau=0 -> 1/(Gm).
    cl_vars, ne_vars = [], []
    cl_cov, ne_cov = [], []
    true_mus = np.full(n_datasets, mu)
    for d in range(n_datasets):
        a = r.normal(0, tau, G)
        Y = mu + a[:, None] + r.normal(0, sigma, (G, m))
        grand = Y.mean()
        # cluster bootstrap: resample graphs, keep all their draws
        g_idx = r.integers(0, G, size=(n_boot, G))
        cl = []
        ne = []
        for b in range(n_boot):
            ys = Y[g_idx[b]]                    # (G, m)
            cl.append(ys.mean())
            # nested: also resample within each graph
            w_idx = r.integers(0, m, size=(G, m))
            ne.append(ys[np.arange(G)[:, None], w_idx].mean())
        cl = np.array(cl); ne = np.array(ne)
        cl_vars.append(cl.var(ddof=1)); ne_vars.append(ne.var(ddof=1))
        cl_lo, cl_hi = np.percentile(cl, [2.5, 97.5])
        ne_lo, ne_hi = np.percentile(ne, [2.5, 97.5])
        cl_cov.append(cl_lo <= mu <= cl_hi)
        ne_cov.append(ne_lo <= mu <= ne_hi)
        if (d + 1) % 200 == 0:
            print(f"  {d+1}/{n_datasets} datasets done", flush=True)
    return {
        'true_var': true_var,
        'cl_ratio': np.mean(cl_vars) / true_var,
        'ne_ratio': np.mean(ne_vars) / true_var,
        'cl_cov': np.mean(cl_cov),
        'ne_cov': np.mean(ne_cov),
    }

if __name__ == '__main__':
    print("=== tau=0, sigma=1, G=50, m=6 (their headline config) ===")
    out = run(G=50, m=6, tau=0.0, sigma=1.0, n_datasets=600, n_boot=499, seed=7)
    for k, v in out.items():
        print(f"  {k}: {v:.4f}" if isinstance(v, float) else f"  {k}: {v}")
    print("\n=== small-graph case: G=6, m=6, tau=0 ===")
    out2 = run(G=6, m=6, tau=0.0, sigma=1.0, n_datasets=600, n_boot=499, seed=8)
    for k, v in out2.items():
        print(f"  {k}: {v:.4f}" if isinstance(v, float) else f"  {k}: {v}")
    print("\n=== nonzero graph effect: tau=0.5, sigma=1, G=50, m=6 ===")
    out3 = run(G=50, m=6, tau=0.5, sigma=1.0, n_datasets=600, n_boot=499, seed=9)
    for k, v in out3.items():
        print(f"  {k}: {v:.4f}" if isinstance(v, float) else f"  {k}: {v}")
