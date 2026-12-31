"""Rigorous audit of the FORM of the spectral onset law for Kuramoto onset.

My earlier claim: Kc * lambda2 * ROH = const.
Known theory (Ichinomiya 2004; Restrepo-Ott-Hunt 2005): the incoherent-state
linear stability threshold is set by the LARGEST eigenvalue of the coupling
matrix: K_c = K_c^MF * <k> / lambda_max(A)  [my normalized coupling K*A/<k>].
For unnormalized coupling this becomes K_c^unnorm = K_c^MF * <k>/<k^2>, i.e.
K_c^norm = K_c^MF * <k>^2/<k^2> = K_c^MF * ROH.

lambda2 and ROH are cross-correlated across families, so the "right" form must
be decided by which implied constant is most nearly invariant -- NOT by a single
regression.  Generators are deterministic -> regenerate the EXACT same graphs.
"""
import json, numpy as np, networkx as nx
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matched_lam2_v8 import gen_ws, gen_lognormal, gen_er, spectral_summary

N = 80; S = 4; seeds = list(range(S))
fams = {
    "ws":        (gen_ws,        None,                [0.10, 0.18, 0.28, 0.45]),
    "lognormal": (gen_lognormal, dict(mean_deg=6.0),  [0.0, 0.18, 0.35, 0.55]),
    "er":        (gen_er,        None,                [0.045, 0.065, 0.09]),
}

def full_spectral(A):
    """Return dict of exact spectral/degree quantities averaged conceptually per graph."""
    deg = A.sum(1); meandeg = float(deg.mean())
    dd = 1.0/np.sqrt(np.maximum(deg, 1e-12))
    Ln = np.eye(len(A)) - (dd[:, None]*A*dd[None, :]); Ln = (Ln+Ln.T)/2
    ev_n = np.linalg.eigvalsh(Ln)
    lam2_norm = float(ev_n[1]); lam_max_norm = float(ev_n[-1])
    Lc = (np.diag(deg) - A)/max(meandeg, 1e-12); Lc = (Lc+Lc.T)/2
    ev_c = np.linalg.eigvalsh(Lc)
    lam2_comb = float(ev_c[1])
    evA = np.linalg.eigvalsh(A)          # adjacency eigenvalues (ascending)
    lam_max_A = float(evA[-1]); lam_2_A = float(evA[-2])
    k2 = float((deg**2).mean()); roh = float(meandeg**2/max(k2, 1e-12))
    return dict(lam2_norm=lam2_norm, lam_max_norm=lam_max_norm, lam2_comb=lam2_comb,
                lam_max_A=lam_max_A, lam_2_A=lam_2_A, roh=roh,
                meandeg=meandeg, k2=k2, lam_max_over_meandeg=lam_max_A/meandeg)

v8 = json.load(open("world_c_results/matched_lam2_v8_result.json"))

rows = []
for fam, (gen, ext, params) in fams.items():
    for p in params:
        specs = [full_spectral(gen(N, p, s, **ext) if ext else gen(N, p, s)) for s in seeds]
        avg = {k: float(np.mean([s[k] for s in specs])) for k in specs[0]}
        v8rec = next(r for r in v8["families"][fam] if abs(r["param"]-p) < 1e-6)
        rec = dict(fam=fam, param=p, **avg)
        for t in ("0.2", "0.35", "0.5"):
            rec["Kc_"+t] = v8rec["threshs"][t]["Kc"]
        rows.append(rec)

# candidate laws: Kc = c * P  -> check CV of implied c = Kc/P
def cv_implied(rth, predictor):
    vals = [r["Kc_"+rth]/predictor(r) for r in rows if np.isfinite(r["Kc_"+rth])]
    vals = np.array(vals); return float(np.std(vals)/np.mean(vals)), float(np.mean(vals))

LAWS = {
    "ROH":                       lambda r: r["roh"],
    "1/lambda2_norm":            lambda r: 1.0/r["lam2_norm"],
    "1/lambda2_comb":            lambda r: 1.0/r["lam2_comb"],
    "lambda2_comb*ROH":          lambda r: r["lam2_comb"]*r["roh"],
    "lambda2_norm*ROH":          lambda r: r["lam2_norm"]*r["roh"],
    "<k>/lambda_max_A  (theory)":lambda r: r["lam_max_over_meandeg"]**-1,
    "ROH*<k>/lambda_max_A":      lambda r: r["roh"]/r["lam_max_over_meandeg"],
    "ROH/lambda2_comb":          lambda r: r["roh"]/r["lam2_comb"],
    "1/lambda_max_A":            lambda r: 1.0/r["lam_max_A"],
}

print("Implied-constant CV per candidate law  (LOWER = better law)\n")
print(f"{'law':30s}" + "".join(f"  r*={t}(CV)" for t in ("0.2","0.35","0.5")))
for name, fn in LAWS.items():
    line = f"{name:30s}"
    for t in ("0.2","0.35","0.5"):
        cv, _ = cv_implied(t, fn); line += f"  {cv:8.3f}"
    print(line)

print("\nBest-law implied constants (r*=0.2):")
for name, fn in LAWS.items():
    cv, m = cv_implied("0.2", fn)
    print(f"  {name:30s} c={m:8.4f}  CV={cv:.3f}")
print(f"\nK_c^MF (Gaussian sigma=1) = {2/(np.pi*(1/np.sqrt(2*np.pi))):.4f}")

print("\nCorrelation matrix (log space) of predictors:")
keys = ["lam2_norm","lam2_comb","roh","lam_max_over_meandeg"]
M = np.array([[np.log(r[k]) for k in keys] for r in rows])
C = np.corrcoef(M.T)
print("      " + "".join(f"{k[:10]:>12s}" for k in keys))
for i,k in enumerate(keys):
    print(f"{k[:12]:12s}" + "".join(f"{C[i,j]:12.3f}" for j in range(len(keys))))

json.dump(rows, open("spectral_law_audit_rows.json","w"), indent=2)

# ---- figure: Kc vs each candidate predictor at r*=0.2 ----
fig, ax = plt.subplots(1, 4, figsize=(18, 4))
cand = [("roh","ROH"), ("lam2_comb","lambda2_comb"), ("lam_max_over_meandeg","<k>/lambda_max_A"),
        ("lam2_comb","lambda2_comb (x ROH)")]
col = {"ws":"C0","lognormal":"C1","er":"C2"}
for a,(key,lab) in zip(ax, cand):
    for r in rows:
        if not np.isfinite(r["Kc_0.2"]): continue
        y = r["Kc_0.2"]*(r["roh"] if "x ROH" in lab else 1.0)
        a.scatter(r[key], y, color=col[r["fam"]], s=45, label=r["fam"])
    a.set_xlabel(key); a.set_ylabel("Kc(r*=0.2)"+("*ROH" if "x ROH" in lab else ""))
    a.set_title(f"vs {lab}"); a.grid(alpha=.3)
ax[0].legend(fontsize=8)
fig.suptitle("Which predictor makes Kc(r*=0.2) most constant?  (flat = good law)", y=1.02)
fig.tight_layout(); fig.savefig("spectral_law_audit.png", dpi=115, bbox_inches="tight")
print("\nsaved spectral_law_audit.png")
