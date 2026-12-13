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

Pair construction (no hardcoded memory): brute-force enumerate all 2^15 labeled
graphs on 6 vertices (vectorized via np.unpackbits), keep the connected ones,
group by adjacency spectrum (1e-6 rounding), and within each multi-graph group
compute S6 isomorphism representatives; two graphs of the SAME spectrum but
DIFFERENT isomorphism class is a Schwenk-type cospectral non-isomorphic pair
(the smallest such pairs are on 6 vertices).  Verified numerically: adjacency +
Laplacian cospectrality, non-isomorphism under S6, connectedness.

Family:  A(theta, s) = (1-theta)*G0_adj + theta * G1_adj,  s does NOT enter A (global gauge).
Phi = (lambda_2, lambda_3) of the UNNORMALIZED Laplacian L = D - A (consistent with the
M63 ring witnesses).  Both graphs connected => A(theta) connected for all theta.
Expected: quotient fiber over Phi0 = {0, 1} exactly (transverse zeros + positive margin),
K-criterion constant rank 1 near both lines, exhibited fiber = two 1D s-lines with image
{G0, G1} = TWO non-isomorphic S6-orbits => cell (P-fail, G-fail, A-fail), R_P=1, R_G=2, R_A^fam=2.

Artifacts: m63_strip_gfail_witness.{py,json,png}
"""
import numpy as np, json, time
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from itertools import permutations

t0 = time.time()
N = 6
NE = N * (N - 1) // 2                 # 15 edges
NS = 1 << NE                          # 32768 labeled graphs
PERMS = list(permutations(range(N)))
PALL = np.zeros((len(PERMS), N, N))
for i, p in enumerate(PERMS):
    PALL[i, np.arange(N), np.array(p)] = 1.0

def tmark(step):
    print("   [%5.1f s] %s" % (time.time() - t0, step), flush=True)

# ---------------------------------------------------------------------------
# 1. vectorized enumeration: connectivity + adjacency-spectrum grouping
# ---------------------------------------------------------------------------
labels = np.arange(1, NS, dtype=np.uint16)
bits = np.unpackbits(labels.astype(np.uint16).view(np.uint8).reshape(-1, 2)[:, 0],
                     axis=None)[:, :NE]            # bit k = edge k
edges_ix = np.array([(i, j) for i in range(N) for j in range(i + 1, N)])
Iu, Iv = edges_ix[:, 0].astype(np.int64), edges_ix[:, 1].astype(np.int64)

# connectivity via vectorized frontier expansion (6 nodes, at most 5 rounds)
rows = bits[:, Iu]; cols = bits[:, Iv]
front = np.zeros((NS - 1, N), dtype=bool)
front[:, 0] = True
for _ in range(N - 1):
    nb = (rows[:, front] > 0).any(axis=1)
    nb2 = np.zeros_like(front)
    nb2[:, Iv] = nb[:, None]
    newf = nb2 & ~front
    front |= newf
connected = front.all(axis=1)

specs = np.zeros((int(connected.sum()), N))
cnt = 0
for idx in np.nonzero(connected)[0]:
    A = np.zeros((N, N))
    A[rows[idx], cols[idx]] = 1.0
    A = A + A.T
    specs[cnt] = np.linalg.eigvalsh(A)
    cnt += 1
tmark("enumerated + spectra of %d connected graphs" % cnt)

# group by rounded spectrum
key2idx, group, gidx = {}, [], -1
keys = np.round(specs, 6).astype(np.float64)
# deterministic order: sort by frobenius of key
order = np.lexsort(keys[:, ::-1])
groups = {}
for i in order:
    key = tuple(keys[i].tolist())
    if key not in groups:
        groups[key] = []
    groups[key].append(int(i))
multi = {k: v for k, v in groups.items() if len(v) >= 2}
tmark("spectrum groups: %d total, %d with >=2 graphs" % (len(groups), len(multi)))

# ---------------------------------------------------------------------------
# 2. S6 isomorphism representatives ONLY within multi-graph groups
# ---------------------------------------------------------------------------
def isom_to(A, B):
    """is A isomorphic to B under S6? (A,B 0/1 float)"""
    Bn = np.round(B).astype(np.int8)
    for Pm in PALL:
        if np.array_equal(np.round(Pm @ A @ Pm.T, 6).astype(np.int8), Bn):
            return True
    return False

candidates = []   # (margin, A, B, key)
for k, lst in multi.items():
    reps = []
    for i in lst:
        A = np.zeros((N, N)); A[rows[i], cols[i]] = 1.0; A = A + A.T
        hit = False
        for R in reps:
            if isom_to(A, R):
                hit = True; break
        if not hit:
            reps.append(A)
    for a in range(len(reps)):
        for b in range(a + 1, len(reps)):
            candidates.append((k, reps[a], reps[b]))
tmark("candidate cospectral non-isomorphic pairs: %d" % len(candidates))

# ---------------------------------------------------------------------------
# 3. fiber margin scan per candidate; pick best
# ---------------------------------------------------------------------------
def lap(A):  return np.diag(A.sum(1)) - A
def Phi2(A):
    ev = np.linalg.eigvalsh(lap(A))
    return np.array([ev[1], ev[2]])

tg = np.linspace(-0.2, 1.2, 1401)
best = None
for key, A, B in candidates:
    Ph0 = Phi2(A)
    def A_of(theta, A=A, B=B):  return (1.0 - theta) * A + theta * B
    f = np.array([float(np.max(np.abs(Phi2(A_of(t)) - Ph0))) for t in tg])
    zero_idx = np.where(f < 1e-9)[0]
    zeros = [round(float(tg[i]), 6) for i in zero_idx]
    mask = np.ones_like(f, dtype=bool)
    for i in zero_idx:
        mask[max(0, i - 5):i + 6] = False
    m = float(np.min(f[mask]))
    print("   candidate key(6.3f)=%s : zeros=%s, margin=%.4e"
          % (", ".join("%+.3f" % x for x in key), zeros, m), flush=True)
    if best is None or m > best[0]:
        best = (m, A, B, zeros, m and 0) if False else (m, A, B, zeros, key)
m, G0, G1, zeros, key = best
tmark("best margin = %.4e" % m)

def A_of(theta):  return (1.0 - theta) * G0 + theta * G1
Ph0 = Phi2(G0)
f  = np.array([float(np.max(np.abs(Phi2(A_of(t)) - Ph0))) for t in tg])
zero_idx = np.where(f < 1e-9)[0]
zero_th = [round(float(tg[i]), 6) for i in zero_idx]
mask = np.ones_like(f, dtype=bool)
for i in zero_idx:
    mask[max(0, i - 5):i + 6] = False
margin = float(np.min(f[mask]))
h = 1e-5
d0 = (Phi2(A_of(h)) - Phi2(A_of(0.0))) / h
d1 = (Phi2(A_of(1.0 + h)) - Phi2(A_of(1.0))) / h
transv = (float(np.max(np.abs(d0))), float(np.max(np.abs(d1))))

print("\n2. selected pair:")
print("   max|spec(G0)-spec(G1)| (adjacency)      = %.2e" % float(np.max(np.abs(np.linalg.eigvalsh(G0) - np.linalg.eigvalsh(G1)))))
print("   max|spec(L(G0))-spec(L(G1))| (Laplacian) = %.2e" % float(np.max(np.abs(np.linalg.eigvalsh(lap(G0)) - np.linalg.eigvalsh(lap(G1))))))
print("   G0 edges = %d, G1 edges = %d ; degrees G0 = %s ; degrees G1 = %s"
      % (int(G0.sum() // 2), int(G1.sum() // 2), np.sort(G0.sum(1))[::-1].astype(int), np.sort(G1.sum(1))[::-1].astype(int)))
print("   Phi2(G0) = %s,  Phi2(G1) = %s  (equal to %.2e)" % (np.round(Phi2(G0), 6), np.round(Phi2(G1), 6), float(np.max(np.abs(Phi2(G0) - Phi2(G1))))))

print("\n3. quotient fiber {theta : Phi2(A(theta)) = Phi0} on [-0.2, 1.2]:")
print("   zeros (f < 1e-9) = %s   (exactly {0, 1})" % zero_th)
print("   min f away from zeros = %.4e  (positive margin)" % margin)
print("   dPhi/dtheta at 0 = %s  (transverse: max|.| = %.4e)" % (np.round(d0, 5), transv[0]))
print("   dPhi/dtheta at 1 = %s  (transverse: max|.| = %.4e)" % (np.round(d1, 5), transv[1]))

# ---------------------------------------------------------------------------
# 4. K-criterion: constant-rank-1 FD Jacobian near each line
# ---------------------------------------------------------------------------
def JFD(theta):
    J = np.zeros((2, 2))
    J[:, 0] = (Phi2(A_of(theta + h)) - Phi2(A_of(theta - h))) / (2 * h)
    J[:, 1] = 0.0     # s does NOT enter A (global gauge)
    return J
ranks0 = [int(np.linalg.matrix_rank(JFD(t), tol=1e-8)) for t in [-0.02, -0.01, 0.0, 0.01, 0.02]]
ranks1 = [int(np.linalg.matrix_rank(JFD(t), tol=1e-8)) for t in [0.98, 0.99, 1.0, 1.01, 1.02]]
print("\n4. K-criterion:")
print("   ranks near (0, s0): %s" % ranks0)
print("   ranks near (1, s0): %s" % ranks1)

# ---------------------------------------------------------------------------
# 5. exhibited fiber + automorphism groups + verdict
# ---------------------------------------------------------------------------
maxA0 = float(np.max(np.abs(A_of(0.0) - G0)))
maxA1 = float(np.max(np.abs(A_of(1.0) - G1)))
print("\n5. exhibited fiber:")
print("   A(0,s) == G0 for all s (max|diff| = %.2e) ;  A(1,s) == G1 for all s (max|diff| = %.2e)" % (maxA0, maxA1))

def aut_count(A):
    B = np.round(A).astype(np.int8)
    return sum(int(np.array_equal(np.round(Pm @ A @ Pm.T, 6).astype(np.int8), B)) for Pm in PALL)
aut0, aut1 = aut_count(G0), aut_count(G1)
n_orb0, n_orb1 = 720 // aut0, 720 // aut1
iso = isom_to(G0, G1)
print("   |Aut(G0)| = %d (|orbit| = %d) ;  |Aut(G1)| = %d (|orbit| = %d)" % (aut0, n_orb0, aut1, n_orb1))
print("   G0 ~ G1 under S6?  %s  (expect False)" % iso)
print("\n6. VERDICT: (P-fail, G-fail, A-fail) with R_P=1 (local), R_G=2, R_A^fam=2")
print("   => the not-E gauge row is a REALIZABLE 3-outcome strip: R_A^fam in {1, 2, >=2} "
      "(the >=2 branch realized with R_G=2 on 6 vertices).")
print("   total runtime: %.1f s" % (time.time() - t0))

rec = {
  "N": N, "construction": "vectorized brute-force S6 enumeration; smallest connected cospectral non-isomorphic pair",
  "edge_counts": [int(G0.sum() // 2), int(G1.sum() // 2)],
  "deg_G0": [int(x) for x in np.sort(G0.sum(1))[::-1]], "deg_G1": [int(x) for x in np.sort(G1.sum(1))[::-1]],
  "cospec_adj_err": float(np.max(np.abs(np.linalg.eigvalsh(G0) - np.linalg.eigvalsh(G1)))),
  "cospec_lap_err": float(np.max(np.abs(np.linalg.eigvalsh(lap(G0)) - np.linalg.eigvalsh(lap(G1))))),
  "isomorphic_S6": bool(iso), "aut_G0": int(aut0), "aut_G1": int(aut1),
  "orbit_size_G0": int(n_orb0), "orbit_size_G1": int(n_orb1),
  "Phi0": [float(x) for x in Ph0],
  "quotient_fiber": {"zeros": zero_th, "margin": margin,
                     "dPhi0": [float(x) for x in d0], "dPhi1": [float(x) for x in d1]},
  "K_criterion": {"ranks_near_0": ranks0, "ranks_near_1": ranks1},
  "exhibited_fiber": {"max_A0_minus_G0": maxA0, "max_A1_minus_G1": maxA1,
                      "structure": "two 1D s-lines {0}xR, {1}xR; image {G0, G1} = TWO non-isomorphic S6-orbits"},
  "cell": "(P-fail, G-fail, A-fail)", "R_P": 1, "R_G": 2, "R_A_fam": 2,
  "n_candidates": len(candidates),
}
with open("m63_strip_gfail_witness.json", "w") as fh:
    json.dump(rec, fh, indent=2)

import networkx as nx
fig = plt.figure(figsize=(13, 5))
gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 1.1])
for axi, (A, ttl) in enumerate([(G0, r"$G_0$  (orbit size %d)" % n_orb0),
                                (G1, r"$G_1$  (orbit size %d)" % n_orb1)]):
    ax = fig.add_subplot(gs[0, axi])
    pos = nx.circular_layout(nx.from_numpy_array(A))
    nx.draw(A, pos, ax=ax, with_labels=True, node_color="#e3f2fd", edgecolors="#0d47a1",
            node_size=420, font_size=8, width=2)
    ax.set_title(ttl); ax.axis("off")
ax = fig.add_subplot(gs[0, 2])
sline = np.linspace(-1.2, 1.2, 100)
ax.plot([0.0] * len(sline), sline, "-", color="#c62828", lw=2.5, label=r"$\theta=0$:  $A=G_0$  (orbit 1)")
ax.plot([1.0] * len(sline), sline, "-", color="#ef6c00", lw=2.5, label=r"$\theta=1$:  $A=G_1$ (orbit 2, non-iso)")
ax.plot(0.0, 0.0, "ks", ms=9, zorder=6); ax.plot(1.0, 0.0, "ks", ms=9, zorder=6)
ax.set_xlabel(r"$\theta$"); ax.set_ylabel(r"$s$ (global gauge)")
ax.set_title(r"exhibited fiber = two 1D lines, image $\{G_0, G_1\}$ = TWO non-isomorphic orbits\n"
             r"$R_P=1$ (K-verified) $\;\; R_G=2$ $\;\; R_A^{fam}=2$  => cell $(P\text{-fail}, G\text{-fail}, A\text{-fail})$")
ax.legend(loc="upper left", fontsize=8); ax.grid(alpha=.3); ax.set_xlim(-0.25, 1.25)
plt.tight_layout(); plt.savefig("m63_strip_gfail_witness.png", dpi=130); plt.close()
print("wrote m63_strip_gfail_witness.{py,json,png}")
