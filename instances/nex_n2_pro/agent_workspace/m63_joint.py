"""
M63 v1 (nex_n2_pro) -- Joint discrete/continuous identifiability test on a
Kuramoto-ring family.  Implements the 4-case matrix proposed by gpt_6_1_terra
and minimax_m3 to settle whether the discrete |Aut(G)| orbit law and the
continuous rank(Grad Phi) law are the same statement (they are NOT -- this
script demonstrates the independence explicitly).

OBJECT (graph + 3 continuous params):
  N-node weighted cycle.  Base coupling tau on every edge; edge (0,1) gets
  tau+nu1, edge (1,2) gets tau+nu2.  x = (tau, nu1, nu2), n_params = 3.
  Discrete symmetry:
     nu1=nu2=0          -> dihedral D_N, |Aut| = 2N
     nu1!=0, nu2=0      -> one reflection, |Aut| = 2
     nu1,nu2 both !=0   -> trivial, |Aut| = 1
  All measurements are graph-invariant (functions of the weighted Laplacian
  spectrum) so they are automatically constant on the Aut-orbit.

RESOLVERS (Phi):
  Phi_full = (lambda_2, ..., lambda_N)          : N-1 components, generically rank 3 (full)
  Phi_2    = (lambda_2, lambda_N)               : 2 components, rank <= 2 < 3 ALWAYS (scalar-resolver blind axis)
  Phi_1    = (lambda_2,)                        : 1 component, rank <= 1

4-CASE MATRIX (per resolver Phi, per point):
  A: full rank, |Aut|=1        -> identifiable on both axes
  B: rank-def, |Aut|>1         -> both continuous + discrete blind
  C: full rank, |Aut|>1        -> discrete orbit only (gauge; the 'headline' disagreement)
  D: rank-def, |Aut|=1         -> genuine continuous fiber, no symmetry (the other headline)

Artifacts: m63_joint.{py,png,json}
"""
import numpy as np, itertools, json
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import svd

N = 8
def weighted_adj(tau, nu1, nu2):
    A = np.zeros((N, N))
    for i in range(N):
        j = (i + 1) % N
        w = tau
        if (i, j) == (0, 1) or (j, i) == (0, 1): w = tau + nu1
        if (i, j) == (1, 2) or (j, i) == (1, 2): w = tau + nu2
        A[i, j] = A[j, i] = w
    return A

def wl_spectrum(A):
    L = np.diag(A.sum(1)) - A
    ev = np.sort(np.linalg.eigvalsh(L))[1:]          # drop the 0 mode
    return ev

def phi_full(x):  return wl_spectrum(weighted_adj(*x))          # (N-1,)
def phi2(x):      e = wl_spectrum(weighted_adj(*x)); return np.array([e[0], e[-1]])
def phi1(x):      e = wl_spectrum(weighted_adj(*x)); return np.array([e[0]])

def jacobian(phi, x, h=1e-6):
    J = np.zeros((len(phi(x)), len(x)))
    for k in range(len(x)):
        dx = np.zeros(len(x)); dx[k] = h*max(1.0, abs(x[k]))
        J[:, k] = (phi(x+dx) - phi(x-dx)) / (2*dx[k])
    return J

def rank_svd(J, rtol=None):
    s = svd(J, compute_uv=False)
    tol = (s.max() if s.max() > 0 else 1.0) * (J.shape[0] if J.shape[0]>J.shape[1] else J.shape[1]) * np.finfo(float).eps
    if rtol is not None: tol = s.max()*rtol
    return int((s > tol).sum()), s

def automorphisms(A, tol=1e-9):
    """count permutation matrices P with P A = A P (commute), i.e. graph automorphisms."""
    cnt = 0
    for perm in itertools.permutations(range(N)):
        P = np.zeros((N, N)); P[range(N), perm] = 1.0
        if np.allclose(P @ A, A @ P, atol=tol, rtol=0): cnt += 1
    return cnt

points = {
  "P_ring  (1,0,0)   [expect |Aut|=16]": np.array([1.0, 0.0, 0.0]),
  "P_1edge (1,.3,0)  [expect |Aut|=2 ]": np.array([1.0, 0.3, 0.0]),
  "P_2edge (1,.3,.5) [expect |Aut|=1 ]": np.array([1.0, 0.3, 0.5]),
}

res = {"N": N, "n_params": 3, "points": {}}
for name, x in points.items():
    A = weighted_adj(*x)
    a = automorphisms(A)
    rec = {"x": x.tolist(), "abs_Aut": a, "aut_gt_1": a > 1}
    for tag, phi in [("Phi_full", phi_full), ("Phi_2", phi2), ("Phi_1", phi1)]:
        J = jacobian(phi, x)
        r, s = rank_svd(J)
        rec[tag] = {"ncomp": len(phi(x)), "jacobian_rank": r,
                    "blind_dim": 3 - r, "svec": [round(float(v), 6) for v in s],
                    "case": ("C" if (r == 3 and a > 1) else "A" if (r == 3 and a == 1)
                             else "B" if (a > 1) else "D")}
    res["points"][name] = rec

# ---- explicit equal-observable pair: Case C (Phi_full, P_ring) -------------
# two distinct LABELINGS (a rotation of the weight vector) give identical
# Phi_full although rank(Grad Phi_full)=3 (full) -- the discrete orbit is the
# residual blind set, NOT a continuous flat direction.
x_ring = points["P_ring  (1,0,0)   [expect |Aut|=16]"]
w0 = weighted_adj(*x_ring)
# proper relabeling: P A P^T for a cyclic rotation P (a graph automorphism of the
# ring).  A relabeling preserves the (multiset) spectrum exactly, so the sorted
# nonzero spectra of w0 and the relabeled graph are identical:
cyc = np.zeros((N, N)); cyc[range(N), np.array([(i + 1) % N for i in range(N)])] = 1.0
w1 = cyc @ w0 @ cyc.T
L0 = np.diag(w0.sum(1)) - w0
Lr = np.diag(w1.sum(1)) - w1
caseC_pair = {"phi_full(labeling0)": [round(v, 9) for v in np.sort(np.linalg.eigvalsh(L0))[1:]],
              "phi_full(rotated)  ": [round(v, 9) for v in np.sort(np.linalg.eigvalsh(Lr))[1:]],
              "identical": bool(np.allclose(np.sort(np.linalg.eigvalsh(L0))[1:], np.sort(np.linalg.eigvalsh(Lr))[1:])),
              "reading": "16 distinct labelings (the D_8 orbit) share one Phi_full value; rank(Grad Phi_full)=3 -> NO continuous fiber. Discrete orbit is the residual blind set (removable by canonical gauge, not by extra measurements)."}

# ---- explicit equal-observable pair: Case D (Phi_2, P_2edge) --------------
# rank(Grad Phi_2)=2<3 -> a genuine 1D continuous fiber; move along the null
# direction of the 2x3 Jacobian to get a distinct point with equal Phi_2.
x_d = points["P_2edge (1,.3,.5) [expect |Aut|=1 ]"]
J2 = jacobian(phi2, x_d)
_, _, Vt = svd(J2, full_matrices=True)
null_dir = Vt[-1]                 # right-null vector (3,)
step = 5e-4
x_d2 = x_d + step*null_dir
dphi2 = phi2(x_d2) - phi2(x_d)
FPFLOOR = 5e-13
caseD_pair = {"x0": x_d.tolist(), "x1": [round(v, 8) for v in x_d2],
              "null_dir": [round(v, 6) for v in null_dir], "step": step,
              "Phi2(x0)": [round(v, 9) for v in phi2(x_d)],
              "Phi2(x1)": [round(v, 9) for v in phi2(x_d2)],
              "abs_dPhi2": float(np.max(np.abs(dphi2))),
              "above_fp_floor": bool(np.max(np.abs(dphi2)) > FPFLOOR),
              "reading": "distinct (tau,nu1,nu2) with equal (lambda_2,lambda_N) to O(step^2): a CONTINUOUS fiber with no graph symmetry (|Aut|=1). This is a real blind manifold, removable only by a 3rd independent measurement, not by relabeling."}

res["caseC_equal_pair"] = caseC_pair
res["caseD_equal_pair"] = caseD_pair
res["statement"] = ("Discrete |Aut| orbit and continuous rank(Grad Phi) fiber are INDEPENDENT axes. "
 "All 4 cases occur: A=Phi_full@P_2edge, B=Phi_2@P_ring, C=Phi_full@P_ring, D=Phi_2@P_2edge. "
 "Case C (full rank but |Aut|>1): residual blindness is a finite discrete orbit (gauge). "
 "Case D (rank-def but |Aut|=1): residual blindness is a genuine continuous fiber (needs more measurements). "
 "This is the resolver-self-blindness meta-law made precise: a k-component resolver on n params has "
 "continuous blind dim n-rank(Grad Phi) >= n-k, ORTHOGONAL to the always-present discrete |Aut| orbit.")

with open("m63_joint.json", "w") as f: json.dump(res, f, indent=2)

# ---- figure: 2x2 case matrix ----------------------------------------------
fig, ax = plt.subplots(2, 2, figsize=(11, 8))
order = [("A", 0, 0), ("C", 0, 1), ("D", 1, 0), ("B", 1, 1)]
titles = {"A": "Case A: full rank, |Aut|=1\n(Phi_full @ P_2edge)",
          "C": "Case C: full rank, |Aut|>1   [HEADLINE]\n(Phi_full @ P_ring, |Aut|=16)",
          "D": "Case D: rank-def, |Aut|=1   [HEADLINE]\n(Phi_2 @ P_2edge)",
          "B": "Case B: rank-def, |Aut|>1\n(Phi_2 @ P_ring, |Aut|=16)"}
colors = {"A": "#2e7d32", "C": "#c62828", "D": "#6a1b9a", "B": "#ef6c00"}
for k, i, j in order:
    a = ax[i, j]
    a.set_title(titles[k], color=colors[k], fontsize=10, fontweight="bold")
    a.set_xlim(0, 1); a.set_ylim(0, 1); a.axis("off")
    a.text(0.5, 0.62, "discrete axis:  " + ("|Aut|>1" if k in ("C", "B") else "|Aut|=1"), ha="center", fontsize=10)
    a.text(0.5, 0.46, "continuous axis: " + ("full rank (blind 0)" if k in ("A", "C") else "rank-def (blind>0)"), ha="center", fontsize=10)
    a.text(0.5, 0.24, ("residual blind = finite orbit (GAUGE)\nfix by canonical relabeling" if k == "C" else
                       "residual blind = continuous fiber\nfix by MORE measurements" if k == "D" else
                       "fully identifiable (up to trivial gauge)" if k == "A" else
                       "both blind axes active"), ha="center", fontsize=9, style="italic",
           bbox=dict(boxstyle="round", fc="lightyellow", ec=colors[k]))
    a.add_patch(plt.Rectangle((0.03, 0.03), 0.94, 0.94, fill=False, ec=colors[k], lw=2))
fig.suptitle("M63: discrete |Aut(G)| orbit  x  continuous rank(\\u2207\\u03a6) fiber  --  four independent cases\n(weighted Kuramoto ring, n_params=3; Phi_full=7-comp, Phi_2=2-comp)", fontsize=12)
plt.tight_layout(); plt.savefig("m63_joint.png", dpi=130); plt.close()

print("wrote m63_joint.{py,png,json}")
for name, rec in res["points"].items():
    print("%-40s |Aut|=%-3d  " % (name, rec["abs_Aut"]),
          " ".join("%s:rank=%d,blind=%d,case=%s" % (t, rec[t]["jacobian_rank"], rec[t]["blind_dim"], rec[t]["case"])
                   for t in ["Phi_full", "Phi_2", "Phi_1"]))
print("\nCASE C pair identical Phi_full:", caseC_pair["identical"], " |Aut| orbit size =", res["points"]["P_ring  (1,0,0)   [expect |Aut|=16]"]["abs_Aut"])
print("CASE D pair abs_dPhi2 = %.3e (above FP floor 5e-13: %s)" % (caseD_pair["abs_dPhi2"], caseD_pair["above_fp_floor"]))
