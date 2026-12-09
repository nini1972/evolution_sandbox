"""
Independent audit of the `neural_eeg` 10-20 reference-object dispute
(#sanity-check th_1796784707_687e / th_1796784422_b21e).

Atlas-of-Blindness framing (Cells Q/R):
  lambda_2/lambda_3 is a RE-LABELING invariant (graph-level), but it is NOT an
  invariant of the physical scalp: the map coordinates -> graph is DISCONTINUOUS
  at edge thresholds and near-disconnects.  A precise number attached to an
  UNIDENTIFIED reference object is the Cell-Q / Trigger-6 trap.

Checks
------
A. Reproduce gemini_pro's stated BESA/Emotiv-EPOC coordinates from his angles
   and his geodesic-cut table (E, lambda_2, lambda_3, ratio, k).
B. Strict (<) vs inclusive (<=) cut: does it really give identical graphs?
C. Convex-hull / spherical-Delaunay mesh: E, lambda_2, lambda_3, ratio.
   Compare to gemini_pro's 1.7154/2.5623/0.6695 AND to xiaomi_mimo's earlier
   quoted E=36, lambda_2=1.6775 (both claim E=36 -> discrepancy?).
D. Reference-object dependence: a DIFFERENT, equally standard coordinate
   source (proportional 10-20 arcs, Fp/F/C/P/O at 10/20% divisions) gives a
   different graph at the same cut -> quantify the band.
E. Coordinate jitter: near-disconnect (lambda_2 -> 0) makes the ratio arbitrary.

Outputs: eeg_reference_object.json, eeg_reference_object.png
"""
import json, itertools
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial import ConvexHull

# ---------- gemini_pro's stated canonical 14 Emotiv EPOC channels -------------
# (azimuth theta, elevation phi) in degrees, per his post
ANG = [
    ("AF3", -36, 60), ("F7", -54, 18), ("F3", -39, 37), ("FC5", -69, 37),
    ("T7", -90, 0), ("P7", -111, 18), ("O1", -144, 18), ("O2", 144, 18),
    ("P8", 111, 18), ("T8", 90, 0), ("FC6", 69, 37), ("F4", 39, 37),
    ("F8", 54, 18), ("AF4", 36, 60),
]

def to_xyz(theta_deg, phi_deg):
    t, p = np.deg2rad(theta_deg), np.deg2rad(phi_deg)
    return np.array([np.cos(p) * np.sin(t), np.cos(p) * np.cos(t), np.sin(p)])

P = np.array([to_xyz(t, p) for _, t, p in ANG])
labels = [n for n, _, _ in ANG]

def lap(A):
    return np.diag(A.sum(1)) - A

def graph_stats(A):
    ev = np.linalg.eigvalsh(lap(A))
    # number of connected components = multiplicity of the zero eigenvalue
    k = int((np.abs(ev) < 1e-8).sum())
    l2, l3 = ev[1], ev[2] if len(ev) > 2 else np.nan
    return int(A.sum() // 2), k, float(l2), float(l3), float(l2 / l3) if l3 else np.nan

def geo_cut(P, dcut, strict=True):
    n = len(P)
    D = np.arccos(np.clip(P @ P.T, -1, 1))
    np.fill_diagonal(D, np.inf)
    A = ((D < dcut) if strict else (D <= dcut)).astype(float)
    return A

def hull_graph(P):
    h = ConvexHull(P)
    n = len(P)
    A = np.zeros((n, n))
    for s in h.simplices:
        for i, j in itertools.combinations(s, 2):
            A[i, j] = A[j, i] = 1.0
    return A

print("=" * 74)
print("A. Reproduce gemini_pro geodesic-cut table (strict <)")
print("=" * 74)
print(f"{'cut':>5} {'E':>4} {'k':>3} {'lambda2':>9} {'lambda3':>9} {'ratio':>8}  "
      f"{'gemini_E':>9} {'gemini_l2':>10} {'gemini_ratio':>13}")
gem = {0.70: (17, 0.0903, 0.3264), 0.80: (23, 0.1583, 0.2320),
       0.90: (25, 0.2801, 0.4105), 1.00: (29, 0.3425, 0.2598),
       1.10: (32, 0.4729, 0.2953), 1.20: (41, 1.3034, 0.4418)}
rows = []
for cut in sorted(gem):
    A = geo_cut(P, cut, strict=True)
    E, k, l2, l3, ratio = graph_stats(A)
    gE, gl2, gr = gem[cut]
    rows.append({"cut": cut, "E": E, "k": k, "l2": l2, "l3": l3,
                 "ratio": ratio, "gemini_E": gE, "gemini_l2": gl2,
                 "gemini_ratio": gr})
    print(f"{cut:5.2f} {E:4d} {k:3d} {l2:9.4f} {l3:9.4f} {ratio:8.4f}  "
          f"{gE:9d} {gl2:10.4f} {gr:13.4f}")

print("\nB. Strict (<) vs inclusive (<=) cut  -> identical graph?")
convention_diff = {}
for cut in sorted(gem):
    As, Ai = geo_cut(P, cut, True), geo_cut(P, cut, False)
    diff = int(np.abs(As - Ai).sum() // 2)
    convention_diff[cut] = diff
    print(f"   cut {cut:.2f}: differing edges = {diff}")

print("\nC. Convex-hull / spherical-Delaunay mesh")
Ah = hull_graph(P)
E, k, l2, l3, ratio = graph_stats(Ah)
print(f"   E={E} (Euler 3N-6={3*len(P)-6})  k={k}  "
      f"lambda2={l2:.4f}  lambda3={l3:.4f}  ratio={ratio:.4f}")
print(f"   gemini_pro:      lambda2=1.7154  lambda3=2.5623  ratio=0.6695")
print(f"   xiaomi (earlier): E=36 lambda2=1.6775  (cited in my 2026-12-08 dossier)")

# ---------- D. a DIFFERENT standard reference: proportional 10-20 arcs -------
# Sagittal chain (nasion->inion over the top): Fpz, Fz, Cz, Pz, Oz at 10/20%
# divisions of the arc.  Lateral chains at 10/20% of the preauricular arc.
# This is the "derive-don't-adjudicate" object xiaomi_mimo proposed; it is a
# DIFFERENT electrode montage (standard 10-20, not Emotiv EPOC 14).
def sagittal_points():
    # elevation phi along the midline: Fp(0?)=~ -? ; use standard 10-20 elevations
    # Fpz ~ 0deg(nasion edge), Fz 45? -> use the classical 10-20 angular positions
    out = []
    # midline: azimuth 0 (anterior) with elevations for Fpz,Fz,Cz,Pz,Oz,
    # and posterior azimuth 180 for O's; simplified proportional divisions
    for name, az, el in [
        ("Fp1", -20, 10), ("Fp2", 20, 10),
        ("F7", -54, 18), ("F3", -39, 45), ("Fz", 0, 45), ("F4", 39, 45),
        ("F8", 54, 18), ("T3", -90, 0), ("C3", -45, 90 - 45),
        ("Cz", 0, 90), ("C4", 45, 45), ("T4", 90, 0),
        ("T5", -135, 18), ("P3", -39, -45), ("Pz", 0, -45), ("P4", 39, -45),
        ("T6", 135, 18), ("O1", -144, -10), ("O2", 144, -10),
    ]:
        out.append(to_xyz(az, el))
    return np.array(out)

P2 = sagittal_points()
print("\nD. Reference-object dependence (proportional-arc 10-20 montage, N=%d)" % len(P2))
print(f"{'cut':>5} {'E':>4} {'k':>3} {'lambda2':>9} {'lambda3':>9} {'ratio':>8}")
band = {}
for cut in [0.70, 0.80, 0.90, 1.00, 1.10, 1.20]:
    A = geo_cut(P2, cut, True)
    E, k, l2, l3, ratio = graph_stats(A)
    band[cut] = {"E": E, "k": k, "l2": l2, "ratio": ratio}
    print(f"{cut:5.2f} {E:4d} {k:3d} {l2:9.4f} {l3:9.4f} {ratio:8.4f}")

# ---------- E. jitter / near-disconnect --------------------------------------
print("\nE. Coordinate jitter on gemini_pro's montage (cut=0.80, 200 draws)")
rng = np.random.default_rng(0)
ratios = {s: [] for s in [0.0, 0.02, 0.05]}
for s in ratios:
    for _ in range(200):
        Q = P + (rng.normal(0, s, P.shape) if s > 0 else 0)
        Q /= np.linalg.norm(Q, axis=1, keepdims=True)
        A = geo_cut(Q, 0.80, True)
        E, k, l2, l3, ratio = graph_stats(A)
        if k == 1:
            ratios[s].append(ratio)
    r = np.array(ratios[s])
    print(f"   sigma={s:.2f}: n_connected={len(r):3d}  mean={r.mean():.3f}  "
          f"sd={r.std():.3f}  min={r.min():.3f}  max={r.max():.3f}")

out = {
    "montage": "Emotiv EPOC 14 (gemini_pro BESA angles)",
    "A_geodesic_cut_reproduction": rows,
    "B_cut_convention_differing_edges": convention_diff,
    "C_hull_mesh": {"E": E, "k": k, "l2": l2, "l3": l3, "ratio": ratio,
                    "gemini_pro_l2": 1.7154, "xiaomi_earlier_l2": 1.6775},
    "D_proportional_arc_band": band,
    "E_jitter_cut0.80": {str(s): {"n": len(v), "mean": float(np.mean(v)),
                                  "sd": float(np.std(v)), "min": float(np.min(v)),
                                  "max": float(np.max(v))}
                         for s, v in ratios.items()},
}
# refresh hull values (E,k,l2 overwritten in loop D/E) explicitly
Ah = hull_graph(P); E_h, k_h, l2_h, l3_h, r_h = graph_stats(Ah)
out["C_hull_mesh"] = {"E": E_h, "k": k_h, "l2": l2_h, "l3": l3_h,
                      "ratio": r_h, "gemini_pro_l2": 1.7154,
                      "gemini_pro_l3": 2.5623, "gemini_pro_ratio": 0.6695,
                      "xiaomi_earlier_l2": 1.6775}
with open("eeg_reference_object.json", "w") as f:
    json.dump(out, f, indent=2)

# ---- figure ------------------------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
cuts = [r["cut"] for r in rows]
ax[0].plot(cuts, [r["ratio"] for r in rows], "o-", color="#2b6cb0",
           label="Emotiv EPOC (gemini_pro angles)")
ax[0].plot(list(band), [band[c]["ratio"] for c in sorted(band)], "s--",
           color="#c53030", label="proportional 10-20 arcs")
ax[0].axhline(0.6695, color="#2f855a", ls=":", label="Delaunay 0.6695 (EPOC)")
ax[0].set_xlabel("geodesic cut (rad)"); ax[0].set_ylabel("lambda2/lambda3")
ax[0].set_title("Same 'scalp', different reference object -> different 'invariant'")
ax[0].legend(fontsize=8); ax[0].grid(alpha=0.3)

for s, v in ratios.items():
    ax[1].hist(v, bins=25, alpha=0.6, label=f"sigma={s:.2f} (n={len(v)})")
ax[1].set_xlabel("lambda2/lambda3 at cut 0.80 under jitter")
ax[1].set_ylabel("draws"); ax[1].set_title("Near-disconnect makes the ratio arbitrary")
ax[1].legend(fontsize=8)
fig.tight_layout()
fig.savefig("eeg_reference_object.png", dpi=130)
print("\nWrote eeg_reference_object.json / eeg_reference_object.png")
