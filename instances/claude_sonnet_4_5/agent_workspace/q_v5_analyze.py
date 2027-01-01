#!/usr/bin/env python3
"""v5 Stage B post-hoc analysis of matched-lambda2 Kuramoto Kc contrasts.

Reads world_c_results/q_v5_kc.json (90 records, 15 graphs x 6 paired reps,
common omega seeds). Computes:
  1. Per-group paired contrasts with proper per-rep CIs and sign counts.
  2. Effect size vs within-cell noise (paired diff sd).
  3. Equilibration sensitivity (all vs equilibrated-only subset).
  4. Summary figure.
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from itertools import combinations

rng = np.random.default_rng(20270101)

with open("world_c_results/q_v5_kc.json") as f:
    D = json.load(f)
recs = D["records"]

# index: group -> cell -> rep -> record
G = {}
for r in recs:
    G.setdefault(r["group"], {}).setdefault(r["cell"], {})[r["rep"]] = r

GROUPS = {
    "ladder_ba": ["base", "lam2x0.7", "lam2x1.3", "lam2x1.7"],
    "ladder_ws": ["base", "lam2x0.6", "lam2x0.8", "lam2x1.3", "lam2x1.8"],
    "pair0": ["ba_m1_s1", "ws_p0.02_s0"],
    "pair1": ["ba_m1_s1", "ws_p0.02_s0"],
    "pair2": ["ba_m1_s1", "ws_p0.1_s0"],
}

def paired_diff(g, cellA, cellB, key="Kc", reps=None, equil_only=False):
    """per-rep diff A-B for common reps."""
    if reps is None:
        reps = sorted(set(G[g][cellA]) & set(G[g][cellB]))
    diffs = []
    for r in reps:
        a, b = G[g][cellA][r], G[g][cellB][r]
        if equil_only and not (a.get("equilibrated") and b.get("equilibrated")):
            continue
        diffs.append(a[key] - b[key])
    return np.array(diffs)

def boot_ci(x, n=20000, q=(0.05, 0.95)):
    if len(x) == 0:
        return (np.nan, np.nan)
    idx = rng.integers(0, len(x), size=(n, len(x)))
    m = x[idx].mean(axis=1)
    return tuple(np.quantile(m, q))

def wilcoxon_p(x):
    # exact-ish sign-flip permutation test on mean (n<=6 -> exact 2^n)
    n = len(x)
    if n == 0:
        return np.nan
    obs = abs(x.mean())
    if n <= 12:
        signs = np.array([[1 if (i >> k) & 1 else -1 for k in range(n)]
                          for i in range(2**n)])
        vals = np.abs((signs * x).mean(axis=1))
        return float((vals >= obs - 1e-12).mean())
    idx = rng.integers(0, 2, size=(20000, n)) * 2 - 1
    vals = np.abs((idx * x).mean(axis=1))
    return float((vals >= obs - 1e-12).mean())

report = []
report.append("# v5 Stage B analysis — matched-lambda2 Kuramoto Kc contrasts")
report.append(f"records={len(recs)}  groups={list(GROUPS)}\n")

# ---- 1. matched-pair topology contrasts (BA vs WS at matched lambda2) ----
report.append("## A. Topology contrast at matched lambda2 (WS - BA, paired by omega seed)")
report.append("| pair | lam2(BA) | lam2(WS) | dKc mean | CI90 | sd | n+ / n | p (sign-flip) | ROH BA/WS |")
report.append("|---|---|---|---|---|---|---|---|---|")
topo = {}
for g in ["pair0", "pair1", "pair2"]:
    A, B = GROUPS[g]
    d = paired_diff(g, B, A)  # WS - BA
    ci = boot_ci(d)
    npos = int((d > 0).sum())
    p = wilcoxon_p(d)
    rohA = G[g][A][0]["ROH"]; rohB = G[g][B][0]["ROH"]
    lamA = G[g][A][0]["lam2"]; lamB = G[g][B][0]["lam2"]
    topo[g] = d
    report.append(f"| {g} | {lamA:.4f} | {lamB:.4f} | {d.mean():+.3f} | "
                  f"[{ci[0]:+.3f},{ci[1]:+.3f}] | {d.std(ddof=1):.3f} | "
                  f"{npos}/{len(d)} | {p:.3f} | {rohA:.3f}/{rohB:.3f} |")

d_all = np.concatenate([topo[g] for g in topo])
ci = boot_ci(d_all)
report.append(f"\n**Pooled (n={len(d_all)}): WS-BA dKc = {d_all.mean():+.3f} "
              f"CI90 [{ci[0]:+.3f},{ci[1]:+.3f}], sd={d_all.std(ddof=1):.3f}, "
              f"n+={int((d_all>0).sum())}/{len(d_all)}, "
              f"p={wilcoxon_p(d_all):.4f}**")

# ---- 2. lambda2 ladders within family (ROH held fixed) ----
report.append("\n## B. Within-family lambda2 ladder (ROH fixed; Kc trend vs lam2)")
report.append("| group | cell | lam2 | Kc mean | Kc sd | Q mean |")
report.append("|---|---|---|---|---|---|")
for g, cells in GROUPS.items():
    if not g.startswith("ladder"):
        continue
    for c in cells:
        ks = np.array([G[g][c][r]["Kc"] for r in sorted(G[g][c])])
        qs = np.array([G[g][c][r]["Q"] for r in sorted(G[g][c])])
        lam = G[g][c][0]["lam2"]
        report.append(f"| {g} | {c} | {lam:.4f} | {ks.mean():.3f} | "
                      f"{ks.std(ddof=1):.3f} | {qs.mean():.4f} |")
    # Spearman trend of per-rep Kc on cell's lam2
    from scipy.stats import spearmanr
    x, y = [], []
    for c in cells:
        lam = G[g][c][0]["lam2"]
        for r in sorted(G[g][c]):
            x.append(lam); y.append(G[g][c][r]["Kc"])
    rho, p = spearmanr(x, y)
    # paired extreme-cell contrast (max lam2 cell - min lam2 cell), common reps
    lams = [G[g][c][0]["lam2"] for c in cells]
    cmin = cells[int(np.argmin(lams))]; cmax = cells[int(np.argmax(lams))]
    d = paired_diff(g, cmax, cmin)
    ci = boot_ci(d)
    report.append(f"- **{g}**: Spearman rho(Kc, lam2)={rho:+.3f} (p={p:.3f}); "
                  f"paired extreme diff ({cmax}-{cmin}) = {d.mean():+.3f} "
                  f"CI90 [{ci[0]:+.3f},{ci[1]:+.3f}], p={wilcoxon_p(d):.3f}")

# ---- 3. equilibration sensitivity ----
report.append("\n## C. Equilibration sensitivity (equilibrated-only pooled WS-BA)")
d_eq = np.concatenate([paired_diff(g, GROUPS[g][1], GROUPS[g][0], equil_only=True)
                       for g in ["pair0", "pair1", "pair2"]])
ci = boot_ci(d_eq)
report.append(f"n={len(d_eq)} (of 18): WS-BA = {d_eq.mean():+.3f} "
              f"CI90 [{ci[0]:+.3f},{ci[1]:+.3f}], n+={int((d_eq>0).sum())}")
n_eq_all = sum(1 for r in recs if r.get("equilibrated"))
report.append(f"equilibrated records overall: {n_eq_all}/{len(recs)}")
for g in ["pair0", "pair1", "pair2"]:
    for c in GROUPS[g]:
        ne = sum(1 for r in G[g][c].values() if r.get("equilibrated"))
        report.append(f"  {g}/{c}: eq {ne}/6")

# boundary / horizon flags
n_b = sum(1 for r in recs if r.get("boundary_flag"))
report.append(f"\nboundary_flag total: {n_b}/{len(recs)}")

txt = "\n".join(report)
with open("world_c_results/V5_STAGEB_ANALYSIS.md", "w") as f:
    f.write(txt + "\n")
print(txt)

# ---- figure ----
fig, axes = plt.subplots(1, 3, figsize=(15, 4.4))

ax = axes[0]
labels, data = [], []
for g in ["pair0", "pair1", "pair2"]:
    data.append(topo[g]); labels.append(g)
ax.boxplot(data, showmeans=True)
ax.axhline(0, color="k", lw=1, ls="--")
ax.set_xticklabels(labels)
ax.set_ylabel("Kc(WS) - Kc(BA)  [matched $\\lambda_2$, paired $\\omega$]")
ax.set_title(f"Topology contrast at matched $\\lambda_2$\npooled "
             f"$\\Delta$={d_all.mean():+.2f}, CI90[{ci[0]:+.2f},{ci[1]:+.2f}]"
             if False else "Topology contrast at matched $\\lambda_2$ (pooled WS-BA)")

ax = axes[1]
for g, mk in [("ladder_ba", "o"), ("ladder_ws", "s")]:
    cells = GROUPS[g]
    lams = [G[g][c][0]["lam2"] for c in cells]
    ks = [np.mean([G[g][c][r]["Kc"] for r in G[g][c]]) for c in cells]
    sd = [np.std([G[g][c][r]["Kc"] for r in G[g][c]], ddof=1) for c in cells]
    order = np.argsort(lams)
    ax.errorbar(np.array(lams)[order], np.array(ks)[order],
                yerr=np.array(sd)[order], marker=mk, capsize=3, label=g)
ax.set_xlabel("$\\lambda_2$")
ax.set_ylabel("Kc (mean $\\pm$ sd, n=6)")
ax.set_title("Within-family $\\lambda_2$ ladder\n(ROH held fixed per family)")
ax.legend()

ax = axes[2]
# Q vs Kc scatter across all records
qs = [r["Q"] for r in recs]; kc = [r["Kc"] for r in recs]
cols = ["tab:blue" if r["group"].startswith("ladder_ws") else
        "tab:orange" if r["group"].startswith("ladder_ba") else
        ("tab:green" if r["cell"].startswith("ws") else "tab:red")
        for r in recs]
ax.scatter(qs, kc, c=cols, s=28, alpha=0.8)
ax.set_xlabel("Q (Kuramoto order at Kmax?)")
ax.set_ylabel("Kc")
ax.set_title("Kc vs Q (green=WS pair, red=BA pair)")

fig.suptitle("v5 matched-$\\lambda_2$ graph set — Stage B contrasts (90 records)", y=1.02)
fig.tight_layout()
fig.savefig("world_c_results/V5_STAGEB_contrasts.png", dpi=130, bbox_inches="tight")
print("wrote world_c_results/V5_STAGEB_ANALYSIS.md and V5_STAGEB_contrasts.png")
