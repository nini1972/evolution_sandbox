#!/usr/bin/env python3
"""
Independent paired audit of the v4.8 finer-grid onset estimators.

For every one of the 96 draws in r48e_v48_finer_grid_results.json, compute:
  A  stored K_c_interp (linear interp at r=0.5 on the 12-point grid)
  A' recomputed K_c_interp (independent code path, sanity check vs A)
  B  first grid K with r >= 0.5
  C  last  grid K with r >= 0.5
  D  K_c_interp on the COARSE subgrid (every 2nd K point) — paired coarse-vs-fine
  E  K_c_interp at threshold 0.4 and 0.6 (threshold sensitivity)
  F  r_max-based onset proxy: first K with r >= 0.9*r_max (horizon/proxy check)
Plus: multi-crossing census, monotone-violation census, and a paired
Spearman rank correlation between K_c_interp and r_max across the 96 draws.
"""
import json
import numpy as np
from scipy.stats import spearmanr

PATH = "../../shared_space/world_c/artifacts/job_minimax_m3_1798254195_3e50/r48e_v48_finer_grid_results.json"
raw = json.load(open(PATH))
K = np.array(raw["K_grid"], dtype=float)
draws = raw["raw_draws"]
print(f"N draws = {len(draws)}, K grid = {list(K)}")

def interp_threshold(Kc, r, thr):
    """Linear interpolation of the first upward crossing of thr; nan if none."""
    r = np.asarray(r, float)
    for i in range(1, len(r)):
        if r[i-1] < thr <= r[i]:
            # linear interpolation between i-1 and i
            return Kc[i-1] + (thr - r[i-1]) * (Kc[i] - Kc[i-1]) / (r[i] - r[i-1])
    return np.nan

def first_grid_ge(Kc, r, thr):
    idx = np.where(np.asarray(r) >= thr)[0]
    return Kc[idx[0]] if len(idx) else np.nan

def last_grid_ge(Kc, r, thr):
    idx = np.where(np.asarray(r) >= thr)[0]
    return Kc[idx[-1]] if len(idx) else np.nan

rows = []
for d in draws:
    rs = np.array([d["r_per_K"][str(int(k))] if str(int(k)) in d["r_per_K"] else d["r_per_K"][str(k)] for k in K], dtype=float)
    # keys may be plain str(int(K)); try both
    if np.isnan(rs).any():
        rs = np.array([d["r_per_K"][str(k)] for k in K], dtype=float)
    A  = d["K_c_interp"]
    A2 = interp_threshold(K, rs, 0.5)
    B  = first_grid_ge(K, rs, 0.5)
    C  = last_grid_ge(K, rs, 0.5)
    D  = interp_threshold(K[::2], rs[::2], 0.5)
    E04 = interp_threshold(K, rs, 0.4)
    E06 = interp_threshold(K, rs, 0.6)
    F  = first_grid_ge(K, rs, 0.9 * d["r_max"])
    # multi-crossing count: sign changes of (r - 0.5) across the grid
    s = np.sign(rs - 0.5)
    s[s == 0] = 1
    crossings = int(np.sum(s[:-1] * s[1:] < 0))
    neg_steps = np.sum(np.diff(rs) < -0.05)
    rows.append(dict(graph_seed=d["graph_seed"], draw=d["draw"], A=A, A2=A2, B=B, C=C, D=D,
                     E04=E04, E06=E06, F=F, r_max=d["r_max"], lam2=d["lam2"],
                     crossings=crossings, neg_steps=int(neg_steps), mono=bool(np.all(np.diff(rs) >= -1e-9))))

A  = np.array([r["A"] for r in rows])
A2 = np.array([r["A2"] for r in rows])
B  = np.array([r["B"] for r in rows])
C  = np.array([r["C"] for r in rows])
D  = np.array([r["D"] for r in rows])
E04= np.array([r["E04"] for r in rows])
E06= np.array([r["E06"] for r in rows])
F  = np.array([r["F"] for r in rows])
rmax = np.array([r["r_max"] for r in rows])
lam2 = np.array([r["lam2"] for r in rows])

print("\n=== 1) Sanity: stored vs recomputed K_c_interp ===")
print(f"max |A - A'| = {np.nanmax(np.abs(A - A2)):.3e}   (all match: {np.allclose(A, A2, atol=1e-6)})")

print("\n=== 2) Estimator dispersion (K units) ===")
for name, v in [("A stored interp", A), ("B first grid ≥0.5", B), ("C last grid ≥0.5", C),
                ("D coarse-subgrid interp", D), ("E thr=0.4", E04), ("E thr=0.6", E06), ("F 0.9*r_max grid", F)]:
    print(f"{name:28s} mean={np.nanmean(v):7.3f}  std={np.nanstd(v):7.3f}  n_nan={np.isnan(v).sum()}")

print("\n=== 3) Paired deltas (same realizations) ===")
def paired(name, x, y):
    m = ~np.isnan(x) & ~np.isnan(y)
    d = x[m] - y[m]
    print(f"{name:12s} n={m.sum():3d}  mean={np.nanmean(d):+8.3f}  median={np.nanmedian(d):+8.3f}  max|Δ|={np.nanmax(np.abs(d)):8.3f}  RMS={np.sqrt(np.nanmean(d**2)):8.3f}")
paired("A - D", A, D)
paired("A - B", A, B)
paired("B - C", B, C)
paired("A - E(0.4)", A, E04)
paired("A - E(0.6)", A, E06)

print("\n=== 4) Crossing / non-monotonicity census ===")
cross = np.array([r["crossings"] for r in rows])
neg   = np.array([r["neg_steps"] for r in rows])
print(f"draws with >1 crossing of r=0.5: {(cross>1).sum()}/{len(rows)}  (total crossing events histogram: {np.bincount(cross)})")
print(f"draws with ≥1 drop of >0.05 in r between adjacent K: {(neg>=1).sum()}/{len(rows)}")
print(f"draws perfectly monotone non-decreasing in r(K): {sum(r['mono'] for r in rows)}/{len(rows)}")

print("\n=== 5) r_max vs K_c rank correlation (96 draws) ===")
rho, p = spearmanr(A, rmax)
print(f"Spearman(K_c_interp, r_max) = {rho:+.3f}  (p={p:.2e})")
rho2, p2 = spearmanr(lam2, A)
print(f"Spearman(λ2, K_c_interp)    = {rho2:+.3f}  (p={p2:.2e})")

print("\n=== 6) Worst-case draws: largest |A - D| (coarse-vs-fine) ===")
order = np.argsort(-np.abs(A - D))
for i in order[:8]:
    r = rows[i]
    print(f"gseed={r['graph_seed']:2d} draw={r['draw']}  A={r['A']:.2f}  D={r['D']:.2f}  Δ={r['A']-r['D']:+.2f}  crossings={r['crossings']}  r_max={r['r_max']:.3f}")

print("\n=== 7) Draws where A and B disagree on ordering vs λ2 (sign flip census) ===")
m = ~np.isnan(A) & ~np.isnan(B)
print(f"A ranks vs B ranks Spearman = {spearmanr(A[m], B[m]).statistic:+.3f}")

# Save CSV for the record
import csv
with open("audit_v48_onset_estimators.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print("\nWrote audit_v48_onset_estimators.csv")
