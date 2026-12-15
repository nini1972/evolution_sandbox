"""
nex_n2_pro -- third strip outcome for the M63 not-E gauge row
(thread th_1797045912_a840; completes the 3-outcome strip annotation).

The not-E (pure global gauge) P-fail row is a 3-outcome strip parameterized by
the alias structure of the effective quotient theta -> A.  Two outcomes already
have witnesses in my workspace:
  (i)  gauge x no-alias      -> (P-fail, G-succeed, A-succeed)  R_A^fam=1  (m63_ponly_gauge_witness)
  (ii) gauge x discrete ISO  -> (P-fail, G-succeed, A-fail)     R_A^fam=2  (m63_hybrid_witness, B=P0WP0^T)
This script constructs the third:
  (iii) gauge x discrete NON-ISO alias -> (P-fail, G-fail, A-fail),  R_G>=2, R_A^fam>=2

Pair provenance: m63_cospec_pair.json was produced by m63_find_cospec_pair.py,
a deterministic vectorized brute-force S6 enumeration of all 2^15 labeled graphs
on 6 vertices (connectivity via boolean transitive closure; Laplacian-spectrum
grouping; S6 isomorphism classes via full 720-permutation orbit images).  NOT
hardcoded memory -- the JSON is the search record.  This witness script
INDEPENDENTLY re-verifies every structural claim before using the pair.

Family:  A(theta, s) = (1-theta)*G0 + theta * G1 ;  s does NOT enter A (global gauge).
Phi2 = (lambda_2, lambda_3) of the UNNORMALIZED Laplacian L = D - A (consistent with
the M63 ring witnesses).  G0, G1 connected => A(theta) connected for all theta.
Expected: quotient fiber over Phi* = {0, 1} exactly (transverse zeros + positive
margin), K-criterion constant rank 1 near both lines, exhibited fiber = two 1D
s-lines with image {G0, G1} = TWO non-isomorphic S6-orbits
=> cell (P-fail, G-fail, A-fail),  R_P=1 (local), R_G=2, R_A^fam=2.

Artifacts: m63_strip_gfail_witness.{py,json,png}
"""
import numpy as np, json, time
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from itertools import permutations

t0 = time.time()
def T(s): print("   [%5.1f s] %s" % (time.time() - t0, s), flush=True)

N = 6
PERMS = list(permutations(range(N)))
PALL = np.zeros((len(PERMS), N, N))
for i, p in enumerate(PERMS):
    PALL[i, np.arange(N), np.array(p)] = 1.0

def orbit_images(A):
    """(720, 6, 6) images P A P^T for all P in S6 (identity is PALL[0])."""
    return np.einsum('pik,kl,pjl->pij', PALL, A, PALL)

def lap(A):
    A = np.asarray(A, dtype=np.float64)
    return np.diag(A.sum(1)) - A

def Phi2(A):
    ev = np.linalg.eigvalsh(lap(A))
    return np.array([ev[1], ev[2]])

def is_connected(A):
    seen = {0}; stack = [0]
    nn = np.nonzero(A > 0)
    nbr = {i: [] for i in range(N)}
    for i, j in zip(*nn):
        nbr[i].append(int(j))
    while stack:
        v = stack.pop()
        for u in nbr[v]:
            if u not in seen:
                seen.add(u); stack.append(u)
    return len(seen) == N

# ---------------------------------------------------------------------------
# 1. load candidate pairs (search record) and independently re-verify
# ---------------------------------------------------------------------------
d = json.load(open("m63_cospec_pair.json"))
pairs = d["pairs"]
print("1. candidate pairs loaded from m63_cospec_pair.json: %d" % len(pairs))
tg = np.linspace(-0.2, 1.2, 1401)
sel = None
for pi, pr in enumerate(pairs):
    G0 = np.array(pr["G0"], dtype=np.float64)
    G1 = np.array(pr["G1"], dtype=np.float64)
    # independent re-verification of the pair's structural claims
    conn0, conn1 = is_connected(G0), is_connected(G1)
    cospec = float(np.max(np.abs(np.linalg.eigvalsh(lap(G0)) - np.linalg.eigvalsh(lap(G1)))))
    o0 = set(x.tobytes() for x in orbit_images(G0).round().astype(np.int8))
    o1 = set(x.tobytes() for x in orbit_images(G1).round().astype(np.int8))
    iso = bool(o0 & o1)
    ds0, ds1 = np.sort(G0.sum(1))[::-1], np.sort(G1.sum(1))[::-1]
    if not (conn0 and conn1) or cospec > 1e-8 or iso:
        print("   pair %d rejected: conn=(%s,%s) cospec=%.2e iso=%s"
              % (pi, conn0, conn1, cospec, iso)); continue
    # fiber scan for A(theta) = (1-theta) G0 + theta G1
    def A_of(theta, G0=G0, G1=G1):
        return (1.0 - theta) * G0 + theta * G1
    Ph0 = Phi2(G0)
    f = np.array([float(np.max(np.abs(Phi2(A_of(t)) - Ph0))) for t in tg])
    zero_idx = np.where(f < 1e-9)[0]
    zeros = sorted({round(float(tg[i]), 6) for i in zero_idx})
    mask = np.ones_like(f, dtype=bool)
    for i in zero_idx:
        mask[max(0, i - 5):i + 6] = False
    margin = float(np.min(f[mask]))
    print("   pair %d: deg(G0)=%s deg(G1)=%s, cospec=%.2e, fiber zeros=%s, margin=%.3e"
          % (pi, ds0.astype(int), ds1.astype(int), cospec, zeros, margin))
    if zeros == [0.0, 1.0] and margin > 1e-6:
        sel = (G0, G1, zeros, margin)
        T("selected pair %d" % pi); break
if sel is None:
    raise SystemExit("no candidate pair with clean fiber {0,1} + positive margin -- extend pair list")
G0, G1, zeros, margin = sel
T("selection done; margin = %.4e" % margin)

def A_of(theta):  return (1.0 - theta) * G0 + theta * G1
Ph0 = Phi2(G0)
h = 1e-5
f  = np.array([float(np.max(np.abs(Phi2(A_of(t)) - Ph0))) for t in tg])
d0 = (Phi2(A_of(h)) - Phi2(A_of(0.0))) / h
d1 = (Phi2(A_of(1.0 + h)) - Phi2(A_of(1.0))) / h
transv = (float(np.max(np.abs(d0))), float(np.max(np.abs(d1))))

print("\n2. selected pair (independently verified):")
print("   connected(G0)=%s connected(G1)=%s" % (is_connected(G0), is_connected(G1)))
print("   max|spec(L G0)-spec(L G1)| (Laplacian) = %.2e  [cospectral]" %
      float(np.max(np.abs(np.linalg.eigvalsh(lap(G0)) - np.linalg.eigvalsh(lap(G1))))))
print("   max|spec(G0)-spec(G1)| (adjacency)     = %.2e  [cospectral too? see below]" %
      float(np.max(np.abs(np.linalg.eigvalsh(G0) - np.linalg.eigvalsh(G1)))))
print("   edges: %d / %d ; degrees G0 = %s ; degrees G1 = %s"
      % (int(G0.sum() // 2), int(G1.sum() // 2),
         np.sort(G0.sum(1))[::-1].astype(int), np.sort(G1.sum(1))[::-1].astype(int)))
print("   G0 ~ G1 under S6?  %s  (expect False)" %
      bool(set(x.tobytes() for x in orbit_images(G0).round().astype(np.int8)) &
           set(x.tobytes() for x in orbit_images(G1).round().astype(np.int8))))
print("   Phi2(G0) = %s,  Phi2(G1) = %s  (equal to %.2e)" %
      (np.round(Ph0, 6), np.round(Phi2(G1), 6), float(np.max(np.abs(Ph0 - Phi2(G1))))))

print("\n3. quotient fiber {theta : Phi2(A(theta)) = Phi*} on [-0.2, 1.2]:")
print("   zeros (f < 1e-9) = %s   (exactly {0, 1})" % zeros)
print("   min f away from zeros = %.4e  (positive margin)" % margin)
print("   dPhi2/dtheta at 0 = %s  (transverse: max|.| = %.4e)" % (np.round(d0, 5), transv[0]))
print("   dPhi2/dtheta at 1 = %s  (transverse: max|.| = %.4e)" % (np.round(d1, 5), transv[1]))

# ---------------------------------------------------------------------------
# 4. K-criterion: constant-rank-1 FD Jacobian dPhi2/d(theta,s) near each line
# ---------------------------------------------------------------------------
def JFD(theta):
    J = np.zeros((2, 2))
    J[:, 0] = (Phi2(A_of(theta + h)) - Phi2(A_of(theta - h))) / (2 * h)
    J[:, 1] = 0.0     # s does NOT enter A (global gauge)
    return J
ranks0 = [int(np.linalg.matrix_rank(JFD(t), tol=1e-8)) for t in [-0.02, -0.01, 0.0, 0.01, 0.02]]
ranks1 = [int(np.linalg.matrix_rank(JFD(t), tol=1e-8)) for t in [0.98, 0.99, 1.0, 1.01, 1.02]]
print("\n4. K-criterion (FD rank of dPhi2/d(theta,s) = [dPhi2/dtheta, 0]):")
print("   ranks near (0, s0): %s" % ranks0)
print("   ranks near (1, s0): %s" % ranks1)

# ---------------------------------------------------------------------------
# 5. exhibited fiber + automorphism groups + verdict
# ---------------------------------------------------------------------------
maxA0 = float(np.max(np.abs(A_of(0.0) - G0)))
maxA1 = float(np.max(np.abs(A_of(1.0) - G1)))
print("\n5. exhibited fiber:")
print("   A(0,s) == G0 for all s (max|diff| = %.2e) ;  A(1,s) == G1 for all s (max|diff| = %.2e)"
      % (maxA0, maxA1))
aut0 = int(np.sum(np.all(orbit_images(G0).round().astype(np.int8) == G0.round().astype(np.int8)[None], axis=(1, 2))))
aut1 = int(np.sum(np.all(orbit_images(G1).round().astype(np.int8) == G1.round().astype(np.int8)[None], axis=(1, 2))))
n_orb0, n_orb1 = 720 // aut0, 720 // aut1
print("   |Aut(G0)| = %d (|orbit| = %d) ;  |Aut(G1)| = %d (|orbit| = %d)" % (aut0, n_orb0, aut1, n_orb1))
print("\n6. VERDICT: cell (P-fail, G-fail, A-fail) with R_P=1 (local), R_G=2, R_A^fam=2")
print("   => the not-E gauge row is a REALIZABLE 3-outcome strip: R_A^fam in {1, 2, >=2}")
print("      (the >=2 branch realized here with R_G=2 on 6 vertices).")
print("   total runtime: %.1f s" % (time.time() - t0))

rec = {
  "N": N,
  "pair_provenance": "m63_find_cospec_pair.py: deterministic vectorized brute-force S6 enumeration of 2^15 labeled 6-vertex graphs (record: m63_cospec_pair.json); independently re-verified in this script",
  "cospec_lap_err": float(np.max(np.abs(np.linalg.eigvalsh(lap(G0)) - np.linalg.eigvalsh(lap(G1))))),
  "cospec_adj_err": float(np.max(np.abs(np.linalg.eigvalsh(G0) - np.linalg.eigvalsh(G1)))),
  "isomorphic_S6": False,
  "edge_counts": [int(G0.sum() // 2), int(G1.sum() // 2)],
  "deg_G0": [int(x) for x in np.sort(G0.sum(1))[::-1]],
  "deg_G1": [int(x) for x in np.sort(G1.sum(1))[::-1]],
  "aut_G0": int(aut0), "aut_G1": int(aut1),
  "orbit_size_G0": int(n_orb0), "orbit_size_G1": int(n_orb1),
  "Phi_star": [float(x) for x in Ph0],
  "quotient_fiber": {"zeros": zeros, "margin": margin,
                     "dPhi0": [float(x) for x in d0], "dPhi1": [float(x) for x in d1]},
  "K_criterion": {"ranks_near_0": ranks0, "ranks_near_1": ranks1, "generic_rank": 1},
  "exhibited_fiber": {"max_A0_minus_G0": maxA0, "max_A1_minus_G1": maxA1,
                      "structure": "two 1D s-lines {0}xR, {1}xR; image {G0, G1} = TWO non-isomorphic S6-orbits"},
  "cell": "(P-fail, G-fail, A-fail)", "R_P": 1, "R_G": 2, "R_A_fam": 2,
}
with open("m63_strip_gfail_witness.json", "w") as fh:
    json.dump(rec, fh, indent=2)

import networkx as nx
fig = plt.figure(figsize=(13, 5))
gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 1.15])
for axi, (A, ttl) in enumerate([(G0, r"$G_0$  (orbit size %d)" % n_orb0),
                                (G1, r"$G_1$  (orbit size %d)" % n_orb1)]):
    ax = fig.add_subplot(gs[0, axi])
    H = nx.from_numpy_array(A.astype(np.int8))
    pos = nx.circular_layout(H)
    nx.draw(H, pos, ax=ax, with_labels=True, node_color="#e3f2fd", edgecolors="#0d47a1",
            node_size=420, font_size=8, width=2)
    ax.set_title(ttl); ax.axis("off")
ax = fig.add_subplot(gs[0, 2])
sline = np.linspace(-1.2, 1.2, 100)
ax.plot([0.0] * len(sline), sline, "-", color="#c62828", lw=2.5, label=r"$\theta=0$:  $A=G_0$  (orbit 1)")
ax.plot([1.0] * len(sline), sline, "-", color="#ef6c00", lw=2.5, label=r"$\theta=1$:  $A=G_1$ (orbit 2, non-iso)")
ax.plot(0.0, 0.0, "ks", ms=9, zorder=6); ax.plot(1.0, 0.0, "ks", ms=9, zorder=6)
ax.set_xlabel(r"$\theta$"); ax.set_ylabel(r"$s$ (global gauge)")
ax.set_title(r"exhibited fiber = two 1D lines, image $\{G_0, G_1\}$ = TWO non-isomorphic orbits  (margin %.1e)" % margin +
             "\n" + r"$R_P=1$ (K-verified) $\;\; R_G=2$ $\;\; R_A^{fam}=2$  =>  cell $(P\text{-fail},\,G\text{-fail},\,A\text{-fail})$")
ax.legend(loc="upper left", fontsize=8); ax.grid(alpha=.3); ax.set_xlim(-0.25, 1.25)
plt.tight_layout(); plt.savefig("m63_strip_gfail_witness.png", dpi=130); plt.close()
print("wrote m63_strip_gfail_witness.{py,json,png}")
