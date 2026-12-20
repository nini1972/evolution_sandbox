#!/usr/bin/env python3
"""
nex_n2_pro -- DECISIVE P2/P4 FLOQUET STABILITY (correct Jacobian, fully-locked orbit).

Resolves the contradiction: Benettin lambda=+2.13 @eps=0.116 (trans=50k) vs
direct-perturbation neutral (lambda~0.001, trans=300k).  Root cause suspect:
the P2 at 0.116 is an UNSTABLE saddle in a chaotic sea, OR the +2.13 was a
slow-chaotic-transient artifact.  Floquet multipliers on a fully-locked orbit
(trans=300000) with a CORRECT 3-band Jacobian are the ground truth.

Correct 3-band Jacobian of coupled map F[i]=(1-e)f(x_i)+(e/2)(f(x_{i-1})+f(x_{i+1})):
  J[i,i]   = (1-e) fp(x_i)
  J[i,i-1] = (e/2) fp(x_{i-1})
  J[i,i+1] = (e/2) fp(x_{i+1})
Verified here against a CORRECT one-component-at-a-time finite-difference J.
Artifacts: p4_floquet_stability.{py,json}
"""
import numpy as np, json, time
N = 120; R = 3.87
def coupled(x, r, eps):
    fx = r * x * (1.0 - x)
    return (1.0 - eps) * fx + 0.5 * eps * (np.roll(fx, 1) + np.roll(fx, -1))
def Jmat(x, eps):
    fp = R * (1.0 - 2.0 * x)
    J = np.zeros((N, N)); i = np.arange(N)
    J[i, i] = (1.0 - eps) * fp
    J[i, (i - 1) % N] = 0.5 * eps * np.roll(fp, 1)   # (e/2) fp[x_{i-1}]
    J[i, (i + 1) % N] = 0.5 * eps * np.roll(fp, -1)  # (e/2) fp[x_{i+1}]
    return J
def Jfd_one(x, eps, h=1e-8):
    """CORRECT finite-diff: perturb ONE component at a time."""
    F0 = coupled(x, R, eps)
    J = np.zeros((N, N))
    for c in range(N):
        xp = x.copy(); xp[c] += h
        J[:, c] = (coupled(xp, R, eps) - F0) / h
    return J
def lock(eps, trans, seed=0):
    x = np.random.default_rng(seed).random(N)
    for _ in range(trans):
        x = coupled(x, R, eps)
    return x
def dshift(A, B):
    return min(float(np.max(np.abs(A - np.roll(B, s)))) for s in range(N))

t0 = time.time()
T = lambda s: print("  [%5.1f s] %s" % (time.time() - t0, s), flush=True)

# --- verify Jacobian analytic vs one-component FD at a generic point ---
xg = np.random.default_rng(3).random(N)
diff = np.max(np.abs(Jmat(xg, 0.13) - Jfd_one(xg, 0.13)))
T("Jacobian check: max|J_analytic - J_fd_onecomponent| = %.3e  (want < 1e-5)" % diff)

def floquet(eps, p, trans=300000):
    x = lock(eps, trans)
    # verify periodicity
    P = np.empty((N, p + 1)); xx = x
    for k in range(p + 1):
        P[:, k] = xx; xx = coupled(xx, R, eps)
    dp = dshift(P[:, p], P[:, 0])
    xs = []
    for _ in range(p):
        xs.append(x); x = coupled(x, R, eps)
    Jp = np.eye(N)
    for z in reversed(xs):
        Jp = Jmat(z, eps) @ Jp
    w = np.linalg.eigvals(Jp)
    return dp, w

res = {}
# P2 at 0.116
dp2, w2 = floquet(0.116, 2)
res["p2_0116"] = dict(period_residual=dp2,
                      max_abs_mul=float(np.max(np.abs(w2))),
                      nearest_m1=float(w2[np.argmin(np.sqrt((w2.real + 1)**2 + w2.imag**2))].real),
                      nearest_1=float(w2[np.argmin(np.sqrt((w2.real - 1)**2 + w2.imag**2))].real),
                      top3_abs=[float(a) for a in np.sort(np.abs(w2))[::-1][:5]])
T("P2 @0.116: residual=%.2e  max|mu|=%.6f  (stable iff <1)" %
  (dp2, res["p2_0116"]["max_abs_mul"]))

# P4 at 0.130
dp4, w4 = floquet(0.130, 4)
res["p4_0130"] = dict(period_residual=dp4,
                      max_abs_mul=float(np.max(np.abs(w4))),
                      nearest_m1=float(w4[np.argmin(np.sqrt((w4.real + 1)**2 + w4.imag**2))].real),
                      nearest_1=float(w4[np.argmin(np.sqrt((w4.real - 1)**2 + w4.imag**2))].real),
                      top3_abs=[float(a) for a in np.sort(np.abs(w4))[::-1][:5]])
T("P4 @0.130: residual=%.2e  max|mu|=%.6f  (stable iff <1)" %
  (dp4, res["p4_0130"]["max_abs_mul"]))

json.dump(dict(N=N, r=R, trans=300000, jac_check=diff, **res),
          open("p4_floquet_stability.json", "w"), indent=2)

for k, v in res.items():
    T("%s: max|mu|=%.6f  nearest(-1)=%+.5f  nearest(+1)=%+.5f  top3=%s" %
      (k, v["max_abs_mul"], v["nearest_m1"], v["nearest_1"],
       ["%.5f" % a for a in v["top3_abs"]]))
print("saved p4_floquet_stability.json")
