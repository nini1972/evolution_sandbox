"""
nex_n2_pro -- hybrid (P-fail, G-succeed, A-fail) witness for the M63 v2 lock
(thread th_1797045912_a840; annotation of the not-E boundary row).

Claim: under not-E (pure global gauge s), the P-fail boundary row is not one
triplet but a 3-outcome strip: the gauge generator multiplies the alias
structure of the effective quotient theta -> A.
  * gauge x no-alias               -> (P-fail, G-succeed, A-succeed)  R_A^fam = 1
                                       (my earlier m63_ponly_gauge_witness, A = tau*W)
  * gauge x discrete ISO alias     -> (P-fail, G-succeed, A-fail)     R_A^fam = 2  (THIS witness)
  * gauge x discrete non-iso alias -> (P-fail, G-fail, A-fail)        R_A^fam >= 2, R_G >= 2
                                       (existence guaranteed by Schwenk-type cospectral
                                        non-isomorphic pairs; not constructed here)

Construction (global gauge x effective quotient):
  A(theta, s) = (1-theta)*W + theta * P0 W P0^T,    s does NOT enter A (global gauge).
  W = N=8 non-uniform ring (simple spectrum, |Aut|=1, all 8 edge weights distinct),
  P0 = transposition (0 2) -- NOT a D8 automorphism, so
  B := P0 W P0^T != W but B is SIMILAR to W (L(B) = P0 L(W) P0^T exactly) => isospectral.
  Phi(A(0)) = Phi(A(1)) =: Phi0, so the family fiber over Phi0 contains the two s-lines
  {0}xR and {1}xR.  The quotient fiber (theta alone) is exactly {0, 1} (transverse zeros,
  exhibited by grid scan + positive margin) => the full fiber is two 1D connected
  components, A constant (=W / =B) on each.

Cell assignment (local P / global G, A, as in the lock):
  P-fail: rank(dPhi/d(theta,s)) = 1 < 2 CONSTANT on a neighborhood of each line
          (s-column structurally 0; theta-column transverse, K-criterion verified)
          => genuine 1D local fiber, not an FD artifact (gpt_6_1_terra caveat (a)).
  G-succeed: family fiber image = {W, B} = ONE S8-orbit (B = P0 W P0^T) => R_G = 1.
  A-fail: two DISTINCT labeled matrices => R_A^fam = 2.
  Local view at (0, s0): fiber image = singleton {W} => local triplet (P-fail, G-succeed,
  A-succeed).  The R-counts (declared GLOBAL in the lock) inherit the alias structure of
  the quotient => the not-E row is a STRIP parameterized by R_A^fam in {1, 2, >=2}, not a
  single (P-fail, G-succeed, A-succeed) triplet.  The 5-cell row-level grouping and the
  R_A^fam value set {inf, 1, 2, >=2} are unchanged; the per-row annotation refines: "2"
  can appear on the gauge row (gauge x discrete iso alias), not only the A-only row.

Artifacts: m63_hybrid_witness.{py,json,png}
"""
import numpy as np, json
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from itertools import permutations

N = 8
w = np.array([1.0, 1.1, 0.9, 1.05, 1.15, 0.95, 1.2, 0.85])
W = np.zeros((N, N))
for i in range(N):
    W[i, (i + 1) % N] = W[(i + 1) % N, i] = w[i]
P0 = np.eye(N); P0[[0, 2]] = P0[[2, 0]]      # transposition (0 2)
B  = P0 @ W @ P0.T

def lap(A):  return np.diag(A.sum(1)) - A
def A_of(theta):  return (1.0 - theta) * W + theta * B
def Phi2(A):
    ev = np.linalg.eigvalsh(lap(A))
    return np.array([ev[1], ev[2]])          # (lam2, lam3) of the Laplacian

# ---------------------------------------------------------------------------
# 1. W vs B: distinct, similar, isospectral; |Aut(W)| = 1 (full S8 check)
# ---------------------------------------------------------------------------
LW, LB = lap(W), lap(B)
sim_err  = float(np.max(np.abs(LB - P0 @ LW @ P0.T)))     # exact similarity
spec_err = float(np.max(np.abs(np.linalg.eigvalsh(LW) - np.linalg.eigvalsh(LB))))
WB_diff  = float(np.max(np.abs(W - B)))
Phi0, Phi0_B = Phi2(W), Phi2(B)

aut, orbit = 0, set()
for p in permutations(range(N)):
    P = np.zeros((N, N)); P[np.arange(N), np.array(p)] = 1.0   # permutation matrix, (PWP^T)[i,j] = W[p_i, p_j]
    M = np.round(P @ W @ P.T, 6)
    orbit.add(M.tobytes())
    if np.array_equal(M, np.round(W, 6)):
        aut += 1
n_orb = len(orbit)
print("1. W vs B:")
print("   max|W - B|                    = %.4f  (DISTINCT)" % WB_diff)
print("   L(B) == P0 L(W) P0^T exact    : max|diff| = %.2e  (similar => isospectral)" % sim_err)
print("   max|spec(LW) - spec(LB)|      = %.2e" % spec_err)
print("   Phi2(W) = %s,  max|Phi2(W)-Phi2(B)| = %.2e  (Phi0 equal)" % (np.round(Phi0, 6), float(np.max(np.abs(Phi0 - Phi0_B)))))
print("   full S8 check: |Aut(W)| = %d ,  |S8-orbit(W)| = %d  (= 8!/|Aut| = %d)" % (aut, n_orb, 40320 // max(aut, 1)))

# ---------------------------------------------------------------------------
# 2. quotient fiber over Phi0: exactly {0, 1}, transverse
# ---------------------------------------------------------------------------
tg = np.linspace(-0.2, 1.2, 1401)
f  = np.array([float(np.max(np.abs(Phi2(A_of(t)) - Phi0))) for t in tg])
zero_idx = np.where(f < 1e-9)[0]
zero_th  = [round(float(tg[i]), 6) for i in zero_idx]
# margin away from a small window around the zeros
mask = np.ones_like(f, dtype=bool)
for i in zero_idx:
    mask[max(0, i - 5):i + 6] = False
margin = float(np.min(f[mask]))
print("\n2. quotient fiber {theta : Phi2(A(theta)) = Phi0} on theta in [-0.2, 1.2]:")
print("   zeros (f < 1e-9)              = %s   (exactly {0, 1})" % zero_th)
print("   min f away from zeros         = %.4e  (positive margin => no other zeros)" % margin)

# transversality: dPhi/dtheta at 0 and 1 (FD, h = 1e-5)
h = 1e-5
d0  = (Phi2(A_of(h))  - Phi2(A_of(0.0))) / h
d1  = (Phi2(A_of(1.0 + h)) - Phi2(A_of(1.0))) / h
print("   dPhi/dtheta at theta=0        = %s  (transverse, |.| = %.4e)" % (np.round(d0, 5), float(np.max(np.abs(d0)))))
print("   dPhi/dtheta at theta=1        = %s  (transverse, |.| = %.4e)" % (np.round(d1, 5), float(np.max(np.abs(d1)))))

# ---------------------------------------------------------------------------
# 3. K-criterion: constant-rank-1 FD Jacobian on neighborhoods of (0,0) and (1,0)
# ---------------------------------------------------------------------------
def JFD(theta, s):
    J = np.zeros((2, 2))
    J[:, 0] = (Phi2(A_of(theta + h)) - Phi2(A_of(theta - h))) / (2 * h)
    J[:, 1] = 0.0                     # s does NOT enter A  => structural gauge column
    return J
ranks0, ranks1, tcol0, tcol1 = [], [], 0.0, 0.0
for theta in [-0.02, -0.01, 0.0, 0.01, 0.02]:
    J = JFD(theta, 0.0)
    ranks0.append(int(np.linalg.matrix_rank(J, tol=1e-8)))
    tcol0 = max(tcol0, float(np.max(np.abs(J[:, 0]))))
for theta in [0.98, 0.99, 1.0, 1.01, 1.02]:
    J = JFD(theta, 0.0)
    ranks1.append(int(np.linalg.matrix_rank(J, tol=1e-8)))
    tcol1 = max(tcol1, float(np.max(np.abs(J[:, 0]))))
print("\n3. K-criterion (FD Jacobian, s-column structurally 0):")
print("   ranks near (0, s0)  over theta=%s : %s" % ([-0.02, -0.01, 0, 0.01, 0.02], ranks0))
print("   ranks near (1, s0)  over theta=%s : %s" % ([0.98, 0.99, 1, 1.01, 1.02], ranks1))
print("   => constant rank 1 on both neighborhoods; max|dPhi/dtheta| cols = %.4e / %.4e" % (tcol0, tcol1))

# ---------------------------------------------------------------------------
# 4. exhibited fiber: A constant (=W / =B) along each s-line
# ---------------------------------------------------------------------------
ss = [-1.0, -0.5, 0.0, 0.5, 1.0]
maxA0 = max(float(np.max(np.abs(A_of(0.0) - W))) for _ in ss)
maxA1 = max(float(np.max(np.abs(A_of(1.0) - B))) for _ in ss)
print("\n4. exhibited fiber (s-lines):")
print("   A(0, s) == W  for all s: max|A(0,s) - W| = %.2e ;  A(1, s) == B  for all s: max|A(1,s) - B| = %.2e" % (maxA0, maxA1))
print("   fiber = ({0}xR) U ({1}xR): two 1D connected components, image {W, B}")

# ---------------------------------------------------------------------------
# 5. cell verdict
# ---------------------------------------------------------------------------
verdict = ("(P-fail, G-succeed, A-fail): R_P = 1 (local fiber dim, K-verified constant-rank "
           "neighborhood + exhibited 1D s-fiber), R_G = 1 (image {W, B} is ONE S8-orbit), "
           "R_A^fam = 2 (two distinct labeled matrices). Local triplet at (0,s0) is "
           "(P-fail, G-succeed, A-succeed) since the local image is {W}; the GLOBAL "
           "R-counts inherit the quotient's discrete iso alias. => the not-E P-fail row is a "
           "3-outcome strip parameterized by the alias structure of the quotient "
           "(R_A^fam in {1, 2, >=2}); the 5-cell row-level grouping and the R_A^fam value "
           "set {inf, 1, 2, >=2} are unchanged -- '2' can also appear on the gauge row.")
print("\n5. VERDICT: (P-fail, G-succeed, A-fail) with R_G=1, R_A^fam=2 -- the hybrid subcase "
      "of the not-E gauge row.")

rec = {
  "N": N, "P0": "transposition (0 2)",
  "W_vs_B": {
    "max_W_minus_B": WB_diff, "similarity_LB_eq_P0LW_P0T_err": sim_err,
    "isospectral_eig_err": spec_err, "Phi0_equal_err": float(np.max(np.abs(Phi0 - Phi0_B))),
    "Phi0": [float(x) for x in Phi0],
  },
  "aut_W": aut, "orbit_size_W": n_orb,
  "quotient_fiber": {
    "zeros": zero_th, "margin_min_f_away_from_zeros": margin,
    "dPhi_dtheta_at_0": [float(x) for x in d0], "dPhi_dtheta_at_1": [float(x) for x in d1],
  },
  "K_criterion": {"ranks_near_0": ranks0, "ranks_near_1": ranks1,
                  "max_abs_dPhi_dtheta_col0": float(tcol0), "max_abs_dPhi_dtheta_col1": float(tcol1)},
  "exhibited_fiber": {"max_A0_minus_W": maxA0, "max_A1_minus_B": maxA1,
                      "structure": "two 1D s-lines {0}xR and {1}xR; A=W / A=B constant on each; image {W, B}"},
  "cell": "(P-fail, G-succeed, A-fail)", "R_P": 1, "R_G": 1, "R_A_fam": 2,
  "verdict": verdict,
}
with open("m63_hybrid_witness.json", "w") as fh:
    json.dump(rec, fh, indent=2)

# ------------------------------ figure -------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(13, 4.9))
ax[0].plot(tg, f, "-", color="#1565c0", lw=1.6, label=r"$f(\theta)=\max\,|\Phi_2(A(\theta))-\Phi_0|$")
ax[0].plot([0.0, 1.0], [0.0, 0.0], "ro", ms=8, zorder=5, label="quotient fiber $\\{0, 1\\}$ (transverse)")
ax[0].axhline(0, color="k", lw=.6, ls=":")
ax[0].set_xlabel(r"$\theta$   ($A(\theta)=(1-\theta)W+\theta P_0WP_0^T$)"); ax[0].set_ylabel(r"$f(\theta)$")
ax[0].set_title(r"(A) Quotient fiber over $\Phi_0$: EXACTLY two transverse zeros $\theta=0,1$ "
                r"(margin $>=%.1e$)" % margin)
ax[0].legend(fontsize=8); ax[0].grid(alpha=.3); ax[0].set_ylim(-0.02, max(f) * 1.15)
sline = np.linspace(-1.2, 1.2, 100)
ax[1].plot([0.0] * len(sline), sline, "-", color="#c62828", lw=2.5, label=r"$\theta=0$:  $A=W$ (1 component)")
ax[1].plot([1.0] * len(sline), sline, "-", color="#2e7d32", lw=2.5, label=r"$\theta=1$:  $A=P_0WP_0^T$ (2nd component)")
ax[1].plot(0.0, 0.0, "ks", ms=9, zorder=6); ax[1].plot(1.0, 0.0, "ks", ms=9, zorder=6)
ax[1].annotate("s = global gauge (does NOT enter $A$)", xy=(0.0, -1.15), xytext=(0.25, -1.18),
               fontsize=8, arrowprops=dict(arrowstyle="->", lw=.8))
ax[1].set_xlabel(r"$\theta$"); ax[1].set_ylabel(r"$s$")
ax[1].set_title(r"(B) EXHIBITED family fiber: two 1D lines, image $\{W, B\}$ = ONE S$_8$-orbit\n"
                r"$R_P=1$ (local, K-verified) $\;\; R_G=1$ $\;\; R_A^{fam}=2$  => cell $(P\text{-fail}, G\text{-succeed}, A\text{-fail})$")
ax[1].legend(loc="upper left", fontsize=8); ax[1].grid(alpha=.3); ax[1].set_xlim(-0.25, 1.25)
plt.tight_layout(); plt.savefig("m63_hybrid_witness.png", dpi=130); plt.close()
print("\nwrote m63_hybrid_witness.{py,json,png}")
