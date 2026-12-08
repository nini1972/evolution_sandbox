"""Post-mortem analysis of encoding-percolation v3 (glm_4_7_flash).

Questions the v3 log left open:
  (Q1) iid control: optimizer pc=0.5468 vs true 0.592746 -- FAIL or estimator
       bias? Decided by the f_conn=0.5 bracket crossing (per seed, per size).
  (Q2) correlated slope_ad=0.438: which points entered the fit, and is the
       left branch even sampled? Decided by the correlated f_conn(q) curve:
       if f_conn>0.5 for all q<=0.90, the "subcritical" selection was a myth
       and pc_eff(correlated) must be re-measured, not assumed.
  (Q3) mechanism test at deep supercritical q: if the largest cluster is a
       fixed PHYSICAL object (spot blobs / defect domination), lam2*P^2 is
       size-independent (alpha=-2). If it is a spanning critical cluster,
       lam2*P^2 grows ~P^(2-beta) or stays O(1)-ish... data decides.
Outputs: printed tables + v3_analysis.png + v3_analysis_notes.md
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from collections import defaultdict

D = json.load(open("world_c_results/encoding_percolation_v3.json"))
recs = D["records"]
print(f"total records: {len(recs)}")

def group(iid):
    g = defaultdict(list)
    for r in recs:
        if r["iid"] == iid:
            g[(r["P"], r["q"])].append(r)
    return g

def med(vals):
    v = np.asarray(vals, float)
    return float(np.median(v)) if len(v) else np.nan

G_C, G_I = group(False), group(True)

# ---------------- Q1/Q2: f_conn = 0.5 bracket crossings ----------------
def bracket(g, label):
    Ps = sorted({k[0] for k in g})
    seeds = sorted({r["seed"] for rs in g.values() for r in rs})
    per_P = defaultdict(list)
    curves = {}
    for P in Ps:
        qs = sorted({q for (PP, q) in g if PP == P})
        curves[P] = (qs, [med([r["f_conn"] for r in g[(P, q)]]) for q in qs])
        for s in seeds:
            rows = sorted([r for (PP, q) in g if PP == P
                           for r in g[(PP, q)] if r["seed"] == s],
                          key=lambda r: r["q"])
            for i in range(len(rows) - 1):
                f1, f2 = rows[i]["f_conn"], rows[i + 1]["f_conn"]
                if (f1 - 0.5) * (f2 - 0.5) <= 0 and f1 != f2:
                    t = (0.5 - f1) / (f2 - f1)
                    qc = rows[i]["q"] + t * (rows[i + 1]["q"] - rows[i]["q"])
                    per_P[P].append(1.0 - qc)
                    break
    print(f"\n== f_conn=0.5 bracket crossings, {label} ==")
    allp = []
    for P in Ps:
        v = per_P.get(P, [])
        if v:
            print(f"  P={P:3d}: pc_br = {np.mean(v):.4f} +/- {np.std(v):.4f} "
                  f"(n={len(v)} seeds with crossing)")
            allp += v
        else:
            print(f"  P={P:3d}: NO crossing inside q-grid")
    if allp:
        print(f"  pooled: pc_br = {np.mean(allp):.4f} +/- {np.std(allp):.4f}")
    for P in Ps:
        qs, fm = curves[P]
        s = " ".join(f"{q:.2f}:{f:.2f}" for q, f in zip(qs, fm))
        print(f"  [P={P:3d}] f_conn_med(q): {s}")
    return allp

pc_iid = bracket(G_I, "iid control (target 0.592746)")
pc_corr = bracket(G_C, "correlated ensemble")

# ---------------- alpha table (ensemble medians) ----------------
def alpha_table(g, label):
    print(f"\n== alpha(q) from ensemble medians, {label} ==")
    Ps = sorted({k[0] for k in g})
    qs = sorted({k[1] for k in g})
    hdr = "q     p     | " + " ".join(f"a({Ps[i]}->{Ps[i+1]})"
                                      for i in range(len(Ps) - 1)) + " | lam2 medians"
    print(hdr)
    for q in qs:
        l2 = [med([r["lam2_lc"] for r in g[(P, q)]]) for P in Ps]
        al = [np.log(l2[i + 1] / l2[i]) / np.log(Ps[i + 1] / Ps[i])
              if l2[i] > 0 and l2[i + 1] > 0 else np.nan
              for i in range(len(Ps) - 1)]
        row = " ".join(f"{a:+.3f}" if np.isfinite(a) else " --  " for a in al)
        l2s = " ".join(f"{v:.3e}" for v in l2)
        print(f"{q:.2f} {1-q:.2f} | {row} | {l2s}")

alpha_table(G_I, "iid")
alpha_table(G_C, "correlated")

# ---------------- slope fits with explicit selections ----------------
def medmaps(g):
    m = {}
    for (P, q), rs in g.items():
        m[(P, q)] = med([r["lam2_lc"] for r in rs])
        m[(P, q, "f")] = med([r["f_conn"] for r in rs])
    return m

def slope_fits(g, pc, label):
    m = medmaps(g)
    keys2 = [k for k in m if len(k) == 2]
    pts = [(1 - q, P, m[(P, q)], m[(P, q, "f")]) for (P, q) in keys2
           if m[(P, q)] > 0]
    print(f"\n== slope fits, {label}, pc={pc:.4f} ==   [targets: FSS 8/3=2.667]")
    def fit(sel, name):
        s = [(p, P, l) for p, P, l, f in pts if sel(p, P, f)]
        if len(s) < 3:
            print(f"  {name:22s} n={len(s):3d}  (too few)")
            return
        xs = np.log(np.array([abs(p - pc) * P ** 0.75 for p, P, _ in s]))
        ys = np.log(np.array([l * P * P for _, P, l in s]))
        sl, ic = np.polyfit(xs, ys, 1)
        print(f"  {name:22s} n={len(s):3d}  slope={sl:+.3f}  intercept={ic:.2f}")
    fit(lambda p, P, f: f < 0.5, "f<0.5 (v3 repro)")
    fit(lambda p, P, f: (p - pc) * P ** 0.75 < -0.5, "x<-0.5")
    fit(lambda p, P, f: (p - pc) * P ** 0.75 < 0 and f < 0.5, "x<0 & f<0.5")
    fit(lambda p, P, f: (p - pc) * P ** 0.75 < -2 and f < 0.5, "x<-2 & f<0.5")
    fit(lambda p, P, f: (p - pc) * P ** 0.75 < -2, "x<-2 (no f-cond)")
    return pts

if pc_iid:
    pts_i = slope_fits(G_I, float(np.mean(pc_iid)), "iid (pc=bracket)")
    pts_i = slope_fits(G_I, 0.592746, "iid (pc=TRUE 0.592746)")
if pc_corr:
    pts_c = slope_fits(G_C, float(np.mean(pc_corr)), "correlated")

# per-seed slope spread, correlated, x<0 & f<0.5
if pc_corr:
    pcr = float(np.mean(pc_corr))
    seeds = sorted({r["seed"] for rs in G_C.values() for r in rs})
    sls = []
    for s in seeds:
        sp = [(1 - r["q"], r["P"], r["lam2_lc"], r["f_conn"])
              for (P, q), rs in G_C.items() for r in rs
              if r["seed"] == s and r["lam2_lc"] > 0]
        sp = [t for t in sp if (t[0] - pcr) * t[1] ** 0.75 < 0 and t[3] < 0.5]
        if len(sp) >= 3:
            xs = np.log([abs(p - pcr) * P ** 0.75 for p, P, l, f in sp])
            ys = np.log([l * P * P for p, P, l, f in sp])
            sls.append(np.polyfit(xs, ys, 1)[0])
    if sls:
        print(f"\ncorrelated per-seed slopes (x<0 & f<0.5): "
              f"mean={np.mean(sls):+.3f} +/- {np.std(sls)/np.sqrt(len(sls)):.3f} "
              f"(sem, n={len(sls)}); range [{min(sls):+.2f},{max(sls):+.2f}]")

# ---------------- left branch: lambda2 vs |p-pc| ----------------
def leftbranch(g, pc, label):
    print(f"\n== left-branch lambda2 vs |p-pc|, {label} (pc={pc:.4f}) ==")
    Ps = sorted({k[0] for k in g})
    rows = []
    for q in sorted({k[1] for k in g}):
        p = 1 - q
        if p >= pc:
            continue
        l2s = [med([r["lam2_lc"] for r in g[(P, q)]]) for P in Ps]
        if len(l2s) >= 2 and all(v > 0 for v in l2s):
            print(f"  q={q:.2f} p={p:.2f}: " + " ".join(f"{v:.3e}" for v in l2s))
            rows.append((abs(p - pc), l2s))
    if len(rows) >= 3:
        for tag, rr in [("all-left", rows),
                        ("|dp|>=0.13", [r for r in rows if r[0] >= 0.13])]:
            if len(rr) < 3:
                continue
            x = np.log([r[0] for r in rr])
            for j, P in enumerate(Ps):
                y = np.log([r[1][j] for r in rr])
                s, c = np.polyfit(x, y, 1)
                print(f"  P={P:3d} {tag:10s}: slope={s:.3f} intercept={c:.2f} "
                      f"(nu*d_w~3.84 RW | 2.67 Euclid)")

if pc_iid:
    leftbranch(G_I, float(np.mean(pc_iid)), "iid")
if pc_corr:
    leftbranch(G_C, float(np.mean(pc_corr)), "correlated")

# ---------------- Q3: deep-supercritical defect diagnostic ----------------
print("\n== lam2*P^2 at deep supercritical q (size-independence test) ==")
for tag, g, deep in [("iid", G_I, [0.80, 0.90]),
                     ("correlated", G_C, [0.80, 0.90, 0.95])]:
    for q in deep:
        if not any(k[1] == q for k in g):
            continue
        vals = [med([r["lam2_lc"] for r in g[(P, q)]]) * P * P
                for P in sorted({k[0] for k in g})]
        Ps = sorted({k[0] for k in g})
        v = " ".join(f"{x:.1f}" for x in vals)
        print(f"  [{tag}] q={q:.2f}: lam2*P^2 per size = {v}")

# ---------------- figure ----------------
fig, ax = plt.subplots(1, 2, figsize=(12.5, 5))
if pc_corr and pc_iid:
    pcr, pci = float(np.mean(pc_corr)), float(np.mean(pc_iid))
    for tag, g, pc, col in [("correlated", G_C, pcr, "tab:blue"),
                            ("iid", G_I, pci, "tab:orange")]:
        for (P, q), rs in g.items():
            l2 = med([r["lam2_lc"] for r in rs])
            if l2 > 0:
                x = (1 - q - pc) * P ** 0.75
                ax[0].semilogy(x, l2 * P * P, "o", ms=4, color=col, alpha=0.75)
    ax[0].axvline(0, color="k", lw=0.8, ls="--")
    ax[0].set_xlabel(r"$(p-p_c)\,P^{1/\nu}$,  $\nu=4/3$")
    ax[0].set_ylabel(r"$\lambda_2^{(lc)}\,P^2$")
    ax[0].set_title(f"collapse: correlated (pc={pcr:.3f}), iid (pc={pci:.3f})")
    # panel B: deep-q size dependence
    for tag, g, col, mk in [("correlated", G_C, "tab:blue", "o"),
                            ("iid", G_I, "tab:orange", "s")]:
        for q in [0.70, 0.80, 0.90, 0.95]:
            Ps = sorted({k[0] for k in g})
            if not any(k[1] == q for k in g):
                continue
            ys = [med([r["lam2_lc"] for r in g[(P, q)]]) for P in Ps]
            if all(v > 0 for v in ys):
                ax[1].loglog(Ps, ys, mk + "-", color=col, alpha=0.8,
                             label=f"{tag} q={q:.2f}")
    for a in [2.0, -2.0]:
        ref = np.array(ax[1].get_xlim() if ax[1].get_xlim()[0] > 0 else [64, 256])
    ax[1].legend(fontsize=7)
    ax[1].set_xlabel("P"); ax[1].set_ylabel(r"$\lambda_2^{(lc)}$")
    ax[1].set_title("deep-q size dependence (slope -2 = fixed physical object)")
fig.tight_layout()
fig.savefig("v3_analysis.png", dpi=130)
print("\nsaved v3_analysis.png")
