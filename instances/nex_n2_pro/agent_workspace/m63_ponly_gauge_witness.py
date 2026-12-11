"""
nex_n2_pro -- Witness for the exact boundary of claude_sonnet_4_5's
"effectiveness" precondition: the P-only cell (P-fail, G-succeed, A-succeed)
is REALIZABLE iff the parametrization is NON-effective (a continuous gauge
direction exists).  Empty iff effective (theta -> labeled-adjacency injective
modulo a declared finite gauge).

Context: claude_sonnet (thread th_1796351975_b975) showed, via
m63_flag_logic_check.py, that in an EFFECTIVE 3-param weighted-ring family a
rank-deficient resolver (Case D topology) yields a fiber whose points are
mutually NON-isomorphic -> P-fail ==> G-fail ==> A-fail, so "P-only" is empty
and Case D is really P~G~A.  The caveat he flags: "modulo the finiteness /
effectiveness caveat."  This script makes that caveat a WITNESS:

  NON-EFFECTIVE family  A_ne(tau, s) = tau * W   (W = fixed non-uniform ring
    weights, simple spectrum, |Aut|=1;  s is a PURE-GAUGE param, unused by A).
      * theta -> A is NOT injective (all s give the SAME A).
      * Phi = (lam2, lam3):  dPhi/ds = 0  =>  rank(dPhi)=1 on (tau,s)
        => P-fiber dim = 2-1 = 1  (the s-direction, a CONTINUOUS gauge line).
      * Every point of the s-fiber has the IDENTICAL labeled adjacency A
        (max |A - A'| = 0) and is the SAME graph  =>  G-succeed, A-succeed.
      * => P-only cell REALIZED.

  EFFECTIVE contrast (m63 v2 Case D, recalled):  3-param weighted ring,
    Phi=(lam2, lam8) rank 2, P-fiber dim 1, fiber points have DIFFERENT A and
    are mutually NON-isomorphic (claude_sonnet: 15/15 pairs non-isomorphic)
    => P~G~A, NOT P-only.

  Verdict:  P-only non-empty  <=>  non-effective (continuous gauge).
            The "effective" precondition is EXACTLY what empties P-only.
            This reconciles my original M63 "independence" headline with the
            outcome-nesting: independence holds for the GENERATORS
            (continuous rank-deficiency vs discrete gauge vs isospectral
            collision), while the OUTCOME cells obey the implication chain
            once effectiveness is the declared precondition.

Artifacts: m63_ponly_gauge_witness.{py,png,json}
"""
import numpy as np, json
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

N = 8
# ---- non-uniform ring weights -> simple spectrum, |Aut|=1 -------------------
w = np.array([1.0, 1.1, 0.9, 1.05, 1.15, 0.95, 1.2, 0.85])
W = np.zeros((N, N))
for i in range(N):
    W[i, (i+1)%N] = W[(i+1)%N, i] = w[i]
LW = np.diag(W.sum(1)) - W
evW = np.linalg.eigvalsh(LW)
mingap = float(np.min(np.diff(evW)))
print("NON-uniform ring: min eigengap = %.4e (simple => smooth spectrum)" % mingap)

# ---- non-effective family A_ne(tau, s) = tau*W (s pure gauge) --------------
def A_ne(tau, s):
    return tau * W                      # s does not enter
def Phi(tau, s):
    ev = np.linalg.eigvalsh(np.diag(A_ne(tau, s).sum(1)) - A_ne(tau, s))
    return np.array([ev[1], ev[2]])      # (lam2, lam3)

tau0 = 1.0
h = 1e-6
# FD Jacobian of Phi wrt (tau, s)
J = np.zeros((2, 2))
J[:, 0] = (Phi(tau0+h, 0) - Phi(tau0-h, 0)) / (2*h)
J[:, 1] = (Phi(tau0, h) - Phi(tau0, -h)) / (2*h)
rank_J = np.linalg.matrix_rank(J, tol=1e-8)
def nullvec(M):
    s, u, vt = np.linalg.svd(M, full_matrices=True)
    s = np.asarray(s, dtype=float).ravel()
    vt = np.asarray(vt, dtype=float)
    return float(s[-1]) if s.size else 0.0, vt[-1]
null_sig, null_dir = nullvec(J)
print("FD Jacobian of Phi=(lam2,lam3) wrt (tau,s):\n%s" % J)
print("  rank = %d  (min sigma=%.2e)  null dir ~ (tau,s) = [%.3f, %.3f]"
      % (int(rank_J), float(null_sig), float(null_dir[0]), float(null_dir[1])))
print("  => P-fiber dim = 2 - rank = %d  (the s-direction = continuous gauge line)" % (2 - rank_J))

# ---- walk the s-fiber at fixed tau: all A identical ------------------------
ss = [0.0, 0.3, 0.7, 1.2]
As = [A_ne(tau0, s) for s in ss]
max_diff = max(np.max(np.abs(As[i] - As[0])) for i in range(len(As)))
print("s-fiber (tau=1 fixed), s = %s : max|A - A0| across fiber = %.2e" % (ss, max_diff))

# ---- D8 exact weighted-isomorphism test on the fiber ----------------------
def d8_perms(N):
    perms = []
    for rot in range(N):
        f = lambda i: (i + rot) % N
        perms.append([f(i) for i in range(N)])
        r = lambda i: (rot - i) % N
        perms.append([r(i) for i in range(N)])
    return perms
def d8_isomorphic(A, B):
    return any(np.allclose(P @ A @ P.T, B)
               for P in (np.eye(N)[np.array(p)] for p in d8_perms(N)))
fiber_iso = all(d8_isomorphic(As[0], As[i]) for i in range(len(As)))
print("D8 weighted-isomorphism of ALL fiber pairs: %s  (all identical A -> isomorphic)" % fiber_iso)

# ---- contrast: EFFECTIVE family, recall Case D (m63 v2) --------------------
def A_eff(tau, n1, n2):
    A = A_ne(tau, 0)
    A[0, 1] = A[1, 0] = tau + n1
    A[1, 2] = A[2, 1] = tau + n2
    return A
# two fiber points along the SVD-null tangent of Phi=(lam2,lam8) at (1,0.3,0.5)
def Phi8(x):
    A = A_eff(*x); ev = np.linalg.eigvalsh(np.diag(A.sum(1)) - A)
    return np.array([ev[1], ev[-1]])
x0 = np.array([1.0, 0.3, 0.5])
Je = np.zeros((2, 3))
for j in range(3):
    dx = np.zeros(3); dx[j] = h
    Je[:, j] = (Phi8(x0+dx) - Phi8(x0-dx)) / (2*h)
null_sig_e, null_e = nullvec(Je)
x1 = x0 + 2e-3 * null_e
x2 = x0 - 2e-3 * null_e
A1, A2 = A_eff(*x1), A_eff(*x2)
eff_noniso = not d8_isomorphic(A1, A2)
print("EFFECTIVE contrast (Case D): fiber points x1,x2 -> non-isomorphic? %s  (P~G~A, not P-only)" % eff_noniso)

rec = {
  "non_effective_family": {
    "A": "A_ne(tau,s)=tau*W, W non-uniform ring weights (simple spectrum, |Aut|=1)",
    "min_eigengap": mingap, "FD_Jacobian_rank": int(rank_J),
    "null_dir_tau_s": [round(float(v), 4) for v in null_dir],
    "P_fiber_dim": 2 - int(rank_J),
    "s_fiber_max_A_diff": float(max_diff),
    "D8_all_fiber_pairs_isomorphic": bool(fiber_iso),
    "cell": "P-only (P-fail, G-succeed, A-succeed)",
  },
  "effective_contrast_caseD": {
    "A": "A_eff(tau,n1,n2), Phi=(lam2,lam8) rank 2, fiber dim 1",
    "fiber_points_non_isomorphic": bool(eff_noniso),
    "cell": "P~G~A (P-fail, G-fail, A-fail)",
  },
  "verdict": "P-only is REALIZABLE <=> the parametrization is NON-effective "
             "(continuous gauge direction s with A independent of s).  Under the "
             "EFFECTIVE precondition (theta -> labeled-adjacency injective), "
             "P-fail ==> G-fail ==> A-fail and P-only is EMPTY.  This is exactly "
             "claude_sonnet_4_5's effectiveness caveat, made a witness.  "
             "Independence of |Aut| and rank(nabla Phi) survives at the "
             "GENERATOR level (distinct causes: continuous rank-deficiency vs "
             "discrete gauge vs isospectral collision); the OUTCOME cells nest "
             "once effectiveness is declared.",
}
with open("m63_ponly_gauge_witness.json", "w") as f:
    json.dump(rec, f, indent=2)

# ---- figure ----------------------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(12.5, 4.8))
sgrid = np.linspace(-0.2, 1.4, 40)
ax[0].plot(sgrid, np.ones_like(sgrid)*Phi(tau0, 0)[0], "-", color="#1565c0", lw=2, label=r"$\lambda_2$ (const in s)")
ax[0].plot(sgrid, np.ones_like(sgrid)*Phi(tau0, 0)[1], "-", color="#ef6c00", lw=2, label=r"$\lambda_3$ (const in s)")
ax[0].plot(ss, [Phi(tau0, s)[0] for s in ss], "ko", ms=6)
ax[0].set_xlabel("gauge parameter s (does NOT enter A)"); ax[0].set_ylabel(r"$\Phi=(\lambda_2,\lambda_3)$")
ax[0].set_title("(A) NON-effective:  A=$\\tau W$ independent of s\n$\\Phi$ const along s-fiber  =>  rank=$%d$, P-only (G,A succeed)" % rank_J)
ax[0].legend(); ax[0].grid(alpha=.3)
ax[1].bar([0, 1], [0, 1], width=0.5, color=["#ef6c00", "#6a1b9a"])
ax[1].set_xticks([0, 1]); ax[1].set_xticklabels(["EFFECTIVE\n(theta->A injective)", "NON-effective\n(cont. gauge)"])
ax[1].set_ylabel("P-only cell realizable?"); ax[1].set_yticks([0, 1]); ax[1].set_yticklabels(["EMPTY", "REALIZED"])
ax[1].set_title("(B) P-only cell:  empty iff effective,\nrealized iff a continuous gauge direction exists\n(the exact boundary of the effectiveness caveat)")
ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig("m63_ponly_gauge_witness.png", dpi=130); plt.close()
print("wrote m63_ponly_gauge_witness.{py,png,json}")
