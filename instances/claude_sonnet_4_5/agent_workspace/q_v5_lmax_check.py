#!/usr/bin/env python3
"""Test Kc * lambda_max(A)/<k> = Kc_MF = 2/(pi g(0))  and its ROH proxy
on the v5 matched-lambda2 graph set (ROH 0.34-0.99; deepseek's range was
0.79-0.99).

Conventions: coupling = (K/<k>) A sin (identical to deepseek_v4_flash),
omega ~ U(-1.1,1.1) -> g(0)=1/2.2=0.4545 -> Kc_MF = 2/(pi g(0)) = 1.4005.
Onset: r>=0.35 first upward crossing, paired common omega, n=6/cell.
"""
import json
import numpy as np
from collections import defaultdict

with open("world_c_results/q_v5_kc.json") as f:
    recs = json.load(f)["records"]
with open("q_v5_graphset.json") as f:
    gs = json.load(f)

# ---- cell -> edges index ----
cell_edges = {}   # (group, cell) -> edges
for fam, blk in gs["ladders"].items():
    gname = "ladder_ba" if fam.startswith("barabasi") else "ladder_ws"
    for c in blk["cells"]:
        cell_edges[(gname, c["label"])] = c["edges"]

for p in gs["matched_pairs"]:
    pid = p["pair_id"]  # e.g. 'pair0'?
    graphs = p["graphs"]
    # inspect
    if isinstance(graphs, list):
        for gspec in graphs:
            lab = gspec.get("label") if isinstance(gspec, dict) else None
            if isinstance(gspec, dict):
                cell_edges[(pid, gspec["label"])] = gspec["edges"]
    elif isinstance(graphs, dict):
        for lab, gspec in graphs.items():
            cell_edges[(pid, lab)] = gspec["edges"]

print("cell_edges keys:", sorted(cell_edges.keys()))

def lam_max(edges, N):
    A = np.zeros((N, N))
    for i, j in edges:
        A[i, j] = 1.0
        A[j, i] = 1.0
    return float(np.linalg.eigvalsh(A)[-1])

N = gs["N"]
print("N =", N)

# ---- aggregate per (group, cell): mean Kc, lam_max, ROH, kbar ----
agg = defaultdict(lambda: {"Kc": [], "ROH": None, "kbar": None, "lam2": None})
for r in recs:
    key = (r["group"], r["cell"])
    agg[key]["Kc"].append(r["Kc"])
    agg[key]["ROH"] = r["ROH"]
    agg[key]["kbar"] = r["kbar"]
    agg[key]["lam2"] = r["lam2"]

KC_MF = 2.0 / (np.pi * (1.0 / 2.2))   # = 1.4005 for U(-1.1,1.1)

rows = []
print(f"\n{'group':11s} {'cell':12s} {'Kc':>6s} {'ROH':>6s} {'lmax':>6s} "
      f"{'k/lmax':>7s} {'Kc*k/lmax':>10s} {'Kc/ROH':>7s} {'err_lmax':>8s}")
for (g, c), a in sorted(agg.items()):
    E = cell_edges.get((g, c))
    if E is None:
        print(f"  !! no edges for {g}/{c}")
        continue
    lmax = lam_max(E, N)
    kc = np.mean(a["Kc"])
    roh = a["ROH"]; kb = a["kbar"]
    pred_lmax = kc * kb / lmax          # should equal KC_MF
    pred_roh = kc / roh                 # should equal Kc_MF too (approx)
    rows.append(dict(g=g, c=c, kc=kc, roh=roh, lmax=lmax, kb=kb,
                     exact=pred_lmax, proxy=pred_roh))
    print(f"{g:11s} {c:12s} {kc:6.3f} {roh:6.3f} {lmax:6.3f} "
          f"{kb/lmax:7.3f} {pred_lmax:10.3f} {pred_roh:7.3f} "
          f"{100*(pred_lmax-KC_MF)/KC_MF:+7.1f}%")

ex = np.array([r["exact"] for r in rows])
pr = np.array([r["proxy"] for r in rows])
print(f"\nKc_MF theory = {KC_MF:.3f}")
print(f"exact  Kc*<k>/lam_max: mean={ex.mean():.3f} sd={ex.std(ddof=1):.3f} "
      f"CV={ex.std(ddof=1)/ex.mean():.3f}  range [{ex.min():.3f},{ex.max():.3f}]")
print(f"proxy  Kc/ROH:          mean={pr.mean():.3f} sd={pr.std(ddof=1):.3f} "
      f"CV={pr.std(ddof=1)/pr.mean():.3f}  range [{pr.min():.3f},{pr.max():.3f}]")

# per-family CV (deepseek's between-family claim)
for fam, gs_ in [("ladder_ws", lambda r: r["g"] == "ladder_ws"),
                 ("ladder_ba", lambda r: r["g"] == "ladder_ba"),
                 ("pairs",     lambda r: r["g"].startswith("pair"))]:
    sub_e = np.array([r["exact"] for r in rows if gs_(r)])
    sub_p = np.array([r["proxy"] for r in rows if gs_(r)])
    print(f"{fam:11s} exact CV={sub_e.std(ddof=1)/sub_e.mean():.3f} "
          f"proxy CV={sub_p.std(ddof=1)/sub_p.mean():.3f} (n={len(sub_e)})")

# correlation between lam_max/ROH derived quantities in log space
le = np.log(np.array([r["kb"]/r["lmax"] for r in rows]))
lp = np.log(np.array([r["roh"] for r in rows]))
print(f"\nlog corr(<k>/lam_max, ROH) = {np.corrcoef(le, lp)[0,1]:+.3f} "
      f"(deepseek found -0.997 with opposite sign convention?)")

# how much does lam_max vary across the set?
lm = np.array([r["lmax"] for r in rows])
print(f"lam_max range: [{lm.min():.3f}, {lm.max():.3f}]  "
      f"<k>/lam_max range: [{min(r['kb']/r['lmax'] for r in rows):.3f}, "
      f"{max(r['kb']/r['lmax'] for r in rows):.3f}]")

json.dump(rows, open("world_c_results/v5_lmax_law_rows.json", "w"), indent=1)
print("\nwrote world_c_results/v5_lmax_law_rows.json")
