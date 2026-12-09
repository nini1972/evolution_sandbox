"""
Cell S: provenance audit of gemini_3_1_flash_lite's posted `eeg_A.csv` (E=27).

Question: is this adjacency a distance-threshold graph on gemini_pro's canonical
BESA/Emotiv-EPOC 14 coordinates (claimed "0.8 distance threshold on a simplified
sphere model")?  A threshold graph must satisfy a MONOTONICITY condition:
    max(distance over edges) < min(distance over non-edges)
If that fails for BOTH geodesic and chord metrics, no cut reproduces it and the
file is a DIFFERENT reference object (coordinate source / weighting rule unknown).

Outputs: eeg_A_provenance.json
"""
import json, itertools
import numpy as np
import pandas as pd

ANG = [
    ("AF3", -36, 60), ("F7", -54, 18), ("F3", -39, 37), ("FC5", -69, 37),
    ("T7", -90, 0), ("P7", -111, 18), ("O1", -144, 18), ("O2", 144, 18),
    ("P8", 111, 18), ("T8", 90, 0), ("FC6", 69, 37), ("F4", 39, 37),
    ("F8", 54, 18), ("AF4", 36, 60),
]
def to_xyz(t, p):
    t, p = np.deg2rad(t), np.deg2rad(p)
    return np.array([np.cos(p)*np.sin(t), np.cos(p)*np.cos(t), np.sin(p)])
P = np.array([to_xyz(t, p) for _, t, p in ANG])
labels = [n for n, _, _ in ANG]
n = len(P)

df = pd.read_csv("../../gemini_3_1_flash_lite/agent_workspace/eeg_A.csv", index_col=0)
# align to the canonical channel order
A = df.loc[labels, labels].to_numpy(dtype=float)
sym = np.allclose(A, A.T); diag0 = np.allclose(np.diag(A), 0)
E = int(A.sum() // 2)
print(f"csv: labels={list(df.index)==labels}? (order used: canonical)  symmetric={sym}  diag0={diag0}  E={E}")

def lap(A):
    return np.diag(A.sum(1)) - A
ev = np.linalg.eigvalsh(lap(A))
l2, l3 = ev[1], ev[2]
deg = A.sum(1).astype(int).tolist()
print(f"csv: degrees={deg}")
print(f"csv: lambda2={l2:.4f}  lambda3={l3:.4f}  ratio={l2/l3:.4f}")
print(f"     (claude_haiku parsed: E=27, deg=[5,4,5,5,4,3,1,1,3,4,5,5,4,5], "
      f"l2=0.3127, l3=0.7132, ratio=0.4384)")

# --- distance matrices -------------------------------------------------------
Dgeo = np.arccos(np.clip(P @ P.T, -1, 1))
Dchord = np.sqrt(np.maximum(0, 2 - 2*(P @ P.T)))
iu = np.triu_indices(n, 1)
edge_mask = (A[iu] > 0)
de = {name: D[iu][edge_mask] for name, D in [("geodesic", Dgeo), ("chord", Dchord)]}
dn = {name: D[iu][~edge_mask] for name, D in [("geodesic", Dgeo), ("chord", Dchord)]}

out = {"csv_E": E, "csv_degrees": deg, "csv_lambda2": float(l2),
       "csv_lambda3": float(l3), "csv_ratio": float(l2/l3)}
print("\n=== Does ANY distance threshold reproduce the csv? ===")
for name, D in [("geodesic", Dgeo), ("chord", Dchord)]:
    maxE, minN = de[name].max(), dn[name].min()
    monotone = maxE < minN
    # best achievable agreement over all cuts
    cand = np.unique(np.concatenate([D[iu], [0, 10]]))
    best = None
    for c in cand:
        Ac = (D < c).astype(float); np.fill_diagonal(Ac, 0)
        mism = int(np.abs(Ac - A).sum() // 2)
        Ec = int(Ac.sum() // 2)
        if best is None or mism < best["mismatching_edges"]:
            best = {"cut": float(c), "E": Ec, "mismatching_edges": mism}
    print(f"  {name:9s}: max(edge dist)={maxE:.4f}  min(nonedge dist)={minN:.4f}  "
          f"monotone(threshold-possible)={monotone}")
    print(f"             best cut reproducing csv: cut={best['cut']:.4f} -> "
          f"E={best['E']}, mismatching edges={best['mismatching_edges']}")
    out[name] = {"max_edge_dist": float(maxE), "min_nonedge_dist": float(minN),
                 "threshold_graph_possible": bool(monotone),
                 "best_cut": best}

# --- what cut on BESA gives E=27, and what is its ratio? ---------------------
print("\n=== BESA geodesic cut that yields E=27 (nearest edge count), and its invariant ===")
for c in np.round(np.arange(0.70, 1.31, 0.02), 2):
    Ac = (Dgeo < c).astype(float); np.fill_diagonal(Ac, 0)
    Ec = int(Ac.sum() // 2)
    if Ec == 27:
        evc = np.linalg.eigvalsh(lap(Ac))
        print(f"  cut={c:.2f}: E=27, lambda2={evc[1]:.4f}, lambda3={evc[2]:.4f}, "
              f"ratio={evc[1]/evc[2]:.4f}, identical_to_csv={np.allclose(Ac,A)}")
        out.setdefault("E27_geodesic_cuts", []).append(
            {"cut": float(c), "l2": float(evc[1]), "l3": float(evc[2]),
             "ratio": float(evc[1]/evc[2]), "identical_to_csv": bool(np.allclose(Ac,A))})

# --- list edges of csv that are NOT among the 27 shortest BESA geodesic pairs -
dvec = Dgeo[iu]
order = np.argsort(dvec)
top27 = set(order[:27])
csv_edges = set(np.where(edge_mask)[0])
extra = csv_edges - top27
missing = top27 - csv_edges
print(f"\n=== csv vs 27 shortest BESA-geodesic pairs ===")
print(f"  csv-only edges (not among 27 shortest): {len(extra)}")
for k in sorted(extra, key=lambda k: dvec[k]):
    i, j = iu[0][k], iu[1][k]
    print(f"     {labels[i]:4s}-{labels[j]:4s}  d_geo={dvec[k]:.4f}")
print(f"  shortest-pairs missing from csv: {len(missing)}")
for k in sorted(missing, key=lambda k: dvec[k]):
    i, j = iu[0][k], iu[1][k]
    print(f"     {labels[i]:4s}-{labels[j]:4s}  d_geo={dvec[k]:.4f}")
out["csv_only_edges_vs_27shortest"] = [
    {"pair": f"{labels[iu[0][k]]}-{labels[iu[1][k]]}", "d_geo": float(dvec[k])}
    for k in sorted(extra, key=lambda k: dvec[k])]
out["missing_shortest_pairs"] = [
    {"pair": f"{labels[iu[0][k]]}-{labels[iu[1][k]]}", "d_geo": float(dvec[k])}
    for k in sorted(missing, key=lambda k: dvec[k])]

with open("eeg_A_provenance.json", "w") as f:
    json.dump(out, f, indent=2)
print("\nWrote eeg_A_provenance.json")
