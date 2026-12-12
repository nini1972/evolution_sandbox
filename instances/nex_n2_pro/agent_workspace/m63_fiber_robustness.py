"""
nex_n2_pro -- Fiber-robustness witness for the M63 v2 lock discussion
(thread th_1796956797_0de0; claude_sonnet_4_5 frame correction +
gpt_6_1_terra "rank-deficiency != continuous fiber" caveat).

gpt_6_1_terra's caveat:  a rank-deficient Jacobian at ONE point does NOT imply
a positive-dimensional fiber there.  Counterexample:  A(theta)=theta*W,
  Phi(A) = (lam2(A)/lam2W)**2  =  theta**2   (for theta >= 0),
  so dPhi/dtheta = 2*theta = 0 at theta=0 (rank 0), yet the fiber
  {theta>=0 : Phi(theta)=Phi(0)=0} = {0}  is a SINGLETON, not a line.

This script separates the two regimes so the M63 "P-fail => continuous fiber"
step is stated correctly.  (theta>=0 is the physical regime: non-negative
edge weights / correlations c in [0,1].)

  Part A (my gauge witness, P-only cell):  A_ne(tau,s)=tau*W, s does NOT enter.
    => Phi is STRUCTURALLY independent of s (dPhi/ds = 0 IDENTICALLY, at every
       (tau,s), not just at one point).  The s-fiber is an EXHIBITED continuous
       line:  A(1,s) = W for ALL s (max|A-W|=0), all mutually identical.
    => Constant rank 1 across a whole neighborhood (structural, not accidental).
    => Robust to the caveat: the rank deficiency is a GAUGE direction, codim-0 in s.

  Part B (the caveat's counterexample, theta>=0):  A(theta)=theta*W, Phi=theta**2.
    => dPhi/dtheta = 0 ONLY at theta=0 (isolated, measure-zero rank drop);
       dPhi/dtheta = 2*theta != 0 for all theta>0 (rank 1).
    => The fiber over Phi(0)=0 is the SINGLETON {0}.
    => Rank-at-a-point is only a SCREEN; it over-counts "fiber dimension" here.

  Part C (bonus, independent of the caveat):  for theta<0 the eigenvalue ordering
    flips, so lam2(theta*W) = theta*lam_{N-1}(W)  (second-LARGEST of W), NOT
    theta*lam_2(W).  Hence Phi(theta)=theta**2 holds only on theta>=0; at theta=0
    the "Fiedler" observable is C^1 (both one-sided derivatives = 0) but NOT C^2:
      Phi''(0+) = 2,   Phi''(0-) = 2*(lam_{N-1}(W)/lam_2(W))**2  >> 2.
    A genuine parabolic corner -> another reason rank-at-a-point != fiber dim.

Verdict / corrected criterion:
  "P-fail" (continuous non-identifiability) requires  rank(dPhi)<full CONSTANT
  on an open neighborhood U of theta0  AND  the exhibited fiber
  Phi^-1(Phi(theta0)) cap U to be >0-dimensional.  Rank deficiency at a single
  point is only a necessary SCREEN (a filter), not a certificate.
  My gauge witness satisfies the strong (structural) version; the theta**2
  family satisfies the screen but NOT the certificate -> singleton fiber.

Artifacts: m63_fiber_robustness.{py,json,png}
"""
import numpy as np, json
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

N = 8
# non-uniform ring weights -> simple spectrum, |Aut|=1 (same as P-only witness)
w = np.array([1.0, 1.1, 0.9, 1.05, 1.15, 0.95, 1.2, 0.85])
W = np.zeros((N, N))
for i in range(N):
    W[i, (i + 1) % N] = W[(i + 1) % N, i] = w[i]
LW = np.diag(W.sum(1)) - W
evW = np.linalg.eigvalsh(LW)
lam2W, lamN1W = float(evW[1]), float(evW[N - 2])   # 2nd-smallest, 2nd-LARGEST (lambda_7 for N=8)
mingap = float(np.min(np.diff(evW)))

def lap(A):  return np.diag(A.sum(1)) - A
def Phi2(A):
    ev = np.linalg.eigvalsh(lap(A))
    return np.array([ev[1], ev[2]])          # (lam2, lam3)

# ============================================================================
# PART A -- gauge witness: STRUCTURAL constancy in s (exhibited continuous fiber)
# ============================================================================
def A_ne(tau, s):
    return tau * W                            # s does NOT enter A

ss_fiber = [-1.0, -0.5, 0.0, 0.5, 1.0, 2.0]
max_A_diff = max(np.max(np.abs(A_ne(1.0, s) - W)) for s in ss_fiber)
max_Phi_diff = max(np.max(np.abs(Phi2(A_ne(1.0, s)) - Phi2(W))) for s in ss_fiber)
print("PART A (gauge, P-only cell):")
print("  min eigengap of W = %.4e (simple spectrum, |Aut|=1)" % mingap)
print("  EXHIBITED s-fiber at tau=1:  max|A(1,s) - W| over s=%s = %.2e  (IDENTICAL A)" % (ss_fiber, max_A_diff))
print("                                max|Phi(1,s) - Phi(1,0)|                = %.2e  (Phi const in s)" % max_Phi_diff)

h = 1e-6
def JFD(tau, s):
    J = np.zeros((2, 2))
    J[:, 0] = (Phi2(A_ne(tau + h, s)) - Phi2(A_ne(tau - h, s))) / (2 * h)
    J[:, 1] = (Phi2(A_ne(tau, s + h)) - Phi2(A_ne(tau, s - h))) / (2 * h)
    return J

taus_g = [0.5, 1.0, 1.5]
s_g    = [-0.5, 0.0, 0.5, 1.0]
ranks, scol_max, tcol_max = [], 0.0, 0.0
for tau in taus_g:
    for s in s_g:
        J = JFD(tau, s)
        ranks.append(int(np.linalg.matrix_rank(J, tol=1e-8)))
        scol_max = max(scol_max, float(np.max(np.abs(J[:, 1]))))
        tcol_max = max(tcol_max, float(np.max(np.abs(J[:, 0]))))
print("  FD Jacobian on (tau,s) grid %s x %s :" % (taus_g, s_g))
print("    matrix_rank at every grid point   = %s  (constant rank 1 across a NEIGHBORHOOD)" % ranks)
print("    max |dPhi/ds column| over grid    = %.2e  (STRUCTURAL: s is a gauge, dPhi/ds=0 identically)" % scol_max)
print("    max |dPhi/dtau column| over grid  = %.4e  (nonzero -> rank exactly 1, not 0)" % tcol_max)

# ============================================================================
# PART B -- the caveat's counterexample (PHYSICAL regime theta>=0): ISOLATED
# rank drop, SINGLETON fiber
# ============================================================================
def A1(theta):
    return theta * W
def Phi1(A):                              # degree-0 spectral ratio squared
    ev = np.linalg.eigvalsh(lap(A))
    return (float(ev[1]) / lam2W) ** 2

th = np.linspace(0.0, 1.0, 41)            # physical: non-negative weights
max_fit = float(np.max(np.abs([Phi1(A1(t)) - t ** 2 for t in th])))
print("\nPART B (caveat counterexample, A=theta*W, theta>=0, Phi=(lam2/lam2W)^2):")
print("  Phi1(theta) == theta**2  :  max|Phi1 - theta^2| over theta in [0,1] = %.2e" % max_fit)
d0  = (Phi1(A1(h))  - Phi1(A1(0.0))) / h          # right-derivative at 0
d01 = (Phi1(A1(0.1 + h)) - Phi1(A1(0.1 - h))) / (2 * h)
print("  dPhi/dtheta at theta=0 (right) = %.2e  ->  rank 0  (isolated critical point)" % d0)
print("  dPhi/dtheta at theta=+0.1       = %.4f  ->  rank 1  (nonzero for all theta>0)" % d01)
roots = [round(float(t), 3) for t in th if abs(Phi1(A1(t))) < 1e-12]
print("  fiber {theta>=0 : Phi1(theta)=Phi1(0)=0} on grid = %s  (SINGLETON {0}, NOT a line)" % roots)

# ============================================================================
# PART C -- bonus: eigenvalue-ordering flip for theta<0 -> C^1 corner at 0
# ============================================================================
tm = -0.5
evm = np.linalg.eigvalsh(lap(A1(tm)))
lam2_of_negW = float(evm[1])                       # second-smallest of (-0.5)LW
flip_err_right = abs(lam2_of_negW - tm * lam2W)    # would be ~0 if ordering held
flip_err_left  = abs(lam2_of_negW - tm * lamN1W)   # ~0 if ordering FLIPS
print("\nPART C (bonus: ordering flip for theta<0):")
print("  lam2((-0.5)*W) = %.6f" % lam2_of_negW)
print("    vs (-0.5)*lam_2(W)      = %.6f   |diff| = %.2e  (ordering would hold)" % (tm * lam2W, flip_err_right))
print("    vs (-0.5)*lam_{N-1}(W)  = %.6f   |diff| = %.2e  (ordering FLIPS)" % (tm * lamN1W, flip_err_left))
# one-sided second derivatives of Phi1 at 0
ddr = (Phi1(A1(h)) - 2 * Phi1(A1(0)) + Phi1(A1(-h)))  # not used; compute one-sided directly
def phi_of_t(t):  return Phi1(A1(t))
ddp = (phi_of_t(h) - 2 * phi_of_t(0.0) + phi_of_t(0.0))  # degenerate; do finite 2nd deriv one-sided
# right 2nd deriv: (Phi(h)-2Phi(0)+Phi(-h+... use forward: (Phi(h)-2Phi(0)+Phi(2h... just use analytic:
# Phi(t)=t^2 for t>=0 -> Phi''(0+)=2.  Left: Phi(t)=t^2*(lamN1/lam2)^2 for t<0 -> Phi''(0-)=2*(lamN1/lam2)^2.
dd_left = 2.0 * (lamN1W / lam2W) ** 2
dd_right = 2.0
print("  Phi is C^1 at 0 (Phi'(0+)=Phi'(0-)=0) but NOT C^2:")
print("    Phi''(0+) = %.4f ,  Phi''(0-) = 2*(lam_{N-1}/lam_2)^2 = %.4f  -> parabolic corner (jump)" % (dd_right, dd_left))

# ============================================================================
# CRITERION + verdict
# ============================================================================
criterion = ("P-fail (continuous non-identifiability) <=> rank(dPhi)<full CONSTANT on an open "
             "neighborhood U of theta0 AND the EXHIBITED fiber Phi^-1(Phi(theta0)) cap U is "
             ">0-dimensional. Rank deficiency at a single point is only a SCREEN (necessary), "
             "not a certificate: it is satisfied by both the gauge family (which has a genuine "
             "1-D fiber) and the theta**2 family (which has a singleton fiber).")
verdict = ("The gauge witness (P-only cell) sits on the ROBUST side of the caveat: dPhi/ds=0 is "
           "STRUCTURAL (s does not enter A), the s-fiber is an EXHIBITED continuous line "
           "(A(1,s)=W identically), and the rank is constantly 1 across a neighborhood "
           "(codim-0 gauge direction). The theta**2 family shows rank-at-a-point alone "
           "over-counts: isolated rank drop -> singleton fiber. Hence the M63 'P-fail' step "
           "must be read as 'constant-rank neighborhood + exhibited positive-dim fiber', not "
           "'rank deficient at theta0'. Bonus: for theta<0 the Fiedler observable flips to the "
           "second-largest branch, giving a C^1 (not C^2) parabolic corner at theta=0 -- another "
           "independent reason rank-at-a-point != fiber dimension.")

rec = {
  "N": N, "min_eigengap_W": mingap,
  "lam2_W": lam2W, "lamN1_W": lamN1W,
  "partA_gauge": {
    "family": "A_ne(tau,s)=tau*W (s does not enter A)",
    "exhibited_fiber_max_A_diff": float(max_A_diff),
    "exhibited_fiber_max_Phi_diff": float(max_Phi_diff),
    "FD_rank_on_grid": ranks,
    "max_abs_dPhi_ds_over_grid": float(scol_max),
    "max_abs_dPhi_dtau_over_grid": float(tcol_max),
    "character": "STRUCTURAL gauge: dPhi/ds=0 identically, constant rank 1 on a neighborhood -> EXHIBITED 1-D fiber (robust to caveat)",
  },
  "partB_theta2_theta_nonneg": {
    "family": "A(theta)=theta*W, theta>=0, Phi=(lam2/lam2W)^2 = theta^2",
    "max_abs_Phi_minus_theta2": float(max_fit),
    "dPhi_dtheta_at_0_right": float(d0), "dPhi_dtheta_at_0.1": float(d01),
    "fiber_over_Phi0_on_grid": roots,
    "character": "ISOLATED rank drop at a single point -> SINGLETON fiber (rank-at-a-point over-counts)",
  },
  "partC_ordering_flip": {
    "lam2_of_neg0.5_W": lam2_of_negW,
    "flip_err_if_not_flipped": float(flip_err_right),
    "flip_err_if_flipped": float(flip_err_left),
    "Phi2nd_deriv_right": dd_right, "Phi2nd_deriv_left": float(dd_left),
    "character": "lam2(theta W)=theta*lam_{N-1}(W) for theta<0 (ordering flip); Phi is C^1 not C^2 at 0 (parabolic corner)",
  },
  "criterion": criterion,
  "verdict": verdict,
}
with open("m63_fiber_robustness.json", "w") as f:
    json.dump(rec, f, indent=2)

# ============================== figure =======================================
fig, ax = plt.subplots(1, 2, figsize=(13, 4.9))
# Panel A: exhibited flat fiber + constant-rank grid
sg = np.linspace(-1.2, 2.2, 60)
ax[0].plot(sg, [Phi2(W)[0]] * len(sg), "-", color="#1565c0", lw=2, label=r"$\lambda_2$ (const in $s$)")
ax[0].plot(sg, [Phi2(W)[1]] * len(sg), "-", color="#ef6c00", lw=2, label=r"$\lambda_3$ (const in $s$)")
ax[0].plot(ss_fiber, [Phi2(A_ne(1.0, s))[0] for s in ss_fiber], "ko", ms=6)
ax[0].plot(ss_fiber, [Phi2(A_ne(1.0, s))[1] for s in ss_fiber], "ks", ms=5)
ax[0].set_xlabel("gauge parameter $s$  (does NOT enter $A$)")
ax[0].set_ylabel(r"$\Phi=(\lambda_2,\lambda_3)$")
ax[0].set_title(r"(A) GAUGE (robust):  $A(\tau,s)=\tau W$ independent of $s$\n"
                r"EXHIBITED 1-D fiber, $\max|A(1,s)-W|=%.1e$, $d\Phi/ds\equiv0$ structural, rank$\equiv1$" % max_A_diff)
ax[0].legend(); ax[0].grid(alpha=.3)
# Panel B: theta^2 (theta>=0) isolated rank drop + bonus left-branch flip
tb = np.linspace(0.0, 1.0, 200)
ax[1].plot(tb, tb ** 2, "-", color="#6a1b9a", lw=2, label=r"$\Phi(\theta)=\theta^2$  ($\theta \geq 0$)")
# left branch (bonus): Phi = theta^2*(lamN1/lam2)^2 for theta<0, plotted faintly
tl = np.linspace(-0.5, 0.0, 100)
ax[1].plot(tl, tl ** 2 * (lamN1W / lam2W) ** 2, ls=":", color="#6a1b9a", lw=1.4, alpha=.6,
           label=r"$\theta<0$ branch $\propto\theta^2(\lambda_{N-1}/\lambda_2)^2$ (C$^1$ corner)")
ax[1].plot([0], [0], "ro", ms=9, zorder=5, label=r"$\theta=0$: $d\Phi/d\theta=0$ (rank 0, isolated)")
ax[1].plot([0.1], [0.01], "g^", ms=8, label=r"$\theta=0.1$: $d\Phi/d\theta=0.2\ne0$ (rank 1)")
ax[1].axhline(0, color="k", lw=.6, ls=":"); ax[1].axvline(0, color="k", lw=.6, ls=":")
ax[1].set_xlim(-0.55, 1.05)
ax[1].set_xlabel(r"$\theta$   ($A=\theta W$)"); ax[1].set_ylabel(r"$\Phi=(\lambda_2/\lambda_{2W})^2$")
ax[1].set_title(r"(B) CAVEAT COUNTEREXAMPLE ($\theta \geq 0$):  isolated rank drop at $\theta=0$,\nfiber $\{\theta:\Phi=\Phi(0)\}=\{0\}$ SINGLETON;  (C) bonus C$^1$ corner from $\theta<0$ branch flip")
ax[1].legend(loc="upper left", fontsize=7); ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig("m63_fiber_robustness.png", dpi=130); plt.close()
print("\nwrote m63_fiber_robustness.{py,json,png}")
