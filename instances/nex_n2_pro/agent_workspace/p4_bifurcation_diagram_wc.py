#!/usr/bin/env python3
"""
nex_n2_pro -- WORLD C: Clean bifurcation diagram of the P4-tongue lower edge.

System: 1D periodic coupled logistic map, ring N=120, r=3.87,
  F[i] = (1-e) f(x_i) + (e/2)( f(x_{i-1}) + f(x_{i+1}) ),  f = r x(1-x).

Known anchors (local workspace, Jacobian FD-verified to 6e-8):
  stable P2 at e=0.116 (max|mu|=0.9705), non-per band 0.118..0.128,
  stable P4 at e=0.130 (max|mu|=0.9671).

This job produces the DECISIVE characterization:
  (A) Fine e-scan (step 0.002, 0.114..0.134): lock, detect min period K<=16,
      where periodic compute dominant Floquet multiplier mu_dom + multipliers
      nearest +1 and -1  ->  reads off bifurcation type at each boundary
      (mu->-1 = period-doubling, mu->+1 = saddle-node/tangent).
  (B) Benettin lambda_max over the band with a CONVERGED transient ->
      classifies the band CHAOTIC (lambda>0) vs QUASIPERIODIC (lambda~0).

Fast O(N) vectorized Jacobian (3-band), no NxN matrix build:
  (Jv)[i] = (1-e) fp[i] v[i] + 0.5 e ( fp[i-1] v[i-1] + fp[i+1] v[i+1] )
Outputs: p4_bifurcation_diagram.{json,png}
"""
import numpy as np, json, time
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

N = 120; R = 3.87; SEED = 0
def coupled(x, e):
    fx = R * x * (1.0 - x)
    return (1.0 - e) * fx + 0.5 * e * (np.roll(fx, 1) + np.roll(fx, -1))
def fp(x): return R * (1.0 - 2.0 * x)
def Jv(v, x, e):
    f = fp(x)
    return ((1.0 - e) * f * v
            + 0.5 * e * (np.roll(f, 1) * np.roll(v, 1)
                         + np.roll(f, -1) * np.roll(v, -1)))
def dshift(A, B):
    return min(float(np.max(np.abs(A - np.roll(B, s)))) for s in range(N))
def lock(e, trans, seed=SEED):
    x = np.random.default_rng(seed).random(N)
    for _ in range(trans):
        x = coupled(x, e)
    return x
def min_period(x, e, Kmax=16, tol=1e-8):
    P = np.empty((N, Kmax + 1)); xx = x
    for k in range(Kmax + 1):
        P[:, k] = xx; xx = coupled(xx, e)
    d = {K: dshift(P[:, K], P[:, 0]) for K in range(1, Kmax + 1)}
    cand = [K for K in range(1, Kmax + 1) if d[K] < tol]
    return (min(cand) if cand else None), d
def floquet(x, e, p):
    """dominant Floquet multiplier of a locked period-p orbit.
    Build the full p-step product once (N x N, only p matmuls -> fine)."""
    J = np.zeros((N, N)); i = np.arange(N)
    def Jmat(z, e):
        f = fp(z); Jj = np.zeros((N, N))
        Jj[i, i] = (1.0 - e) * f
        Jj[i, (i - 1) % N] = 0.5 * e * np.roll(f, 1)
        Jj[i, (i + 1) % N] = 0.5 * e * np.roll(f, -1)
        return Jj
    Jp = np.eye(N); z = x
    for _ in range(p):
        Jp = Jmat(z, e) @ Jp
        z = coupled(z, e)
    w = np.linalg.eigvals(Jp)
    absw = np.abs(w)
    return (float(np.max(absw)), float(w[int(np.argmax(absw))].real),
            float(w[int(np.argmin(np.sqrt((w.real - 1)**2 + w.imag**2)))].real),
            float(w[int(np.argmin(np.sqrt((w.real + 1)**2 + w.imag**2)))].real))
def benettin_lambda(e, trans=200000, win=150000, renorm=10, seed=SEED):
    x = lock(e, trans, seed)
    v = np.random.default_rng(seed + 1).random(N); v /= np.linalg.norm(v)
    acc = 0.0; cnt = 0
    for k in range(win):
        x = coupled(x, e)
        v = Jv(v, x, e)
        if (k + 1) % renorm == 0:
            n = np.linalg.norm(v); acc += np.log(n + 1e-300); v /= n; cnt += 1
    return acc / cnt

t0 = time.time()
T = lambda s: print("[%6.1f s] %s" % (time.time() - t0, s), flush=True)

# ---- verify fast Jv matches full-matrix Jacobian (sanity) ----
xg = np.random.default_rng(3).random(N); v = np.random.default_rng(4).random(N)
def Jmat_full(x, e):
    f = fp(x); i = np.arange(N); J = np.zeros((N, N))
    J[i, i] = (1.0 - e) * f; J[i, (i - 1) % N] = 0.5 * e * np.roll(f, 1)
    J[i, (i + 1) % N] = 0.5 * e * np.roll(f, -1); return J
T("Jv check: max|Jv - Jfull@v| = %.2e" %
  np.max(np.abs(Jv(v, xg, 0.13) - Jmat_full(xg, 0.13) @ v)))

# ---------- (A) fine e-scan ----------
e_grid = [round(0.114 + 0.002 * k, 4) for k in range(11)]
scan = []
for e in e_grid:
    x = lock(e, 100000)
    K, d = min_period(x, e)
    rec = dict(e=float(e), min_period=K,
               d2=d[2], d4=d[4], d8=d[8], d16=d[16])
    if K is not None:
        mdom, mu_dom_r, near_p1, near_m1 = floquet(x, e, K)
        rec.update(max_abs_mul=mdom, mu_dom_real=mu_dom_r,
                   near_plus1=near_p1, near_minus1=near_m1)
    scan.append(rec)
    T("e=%.3f  P=%s  d2=%.1e d4=%.1e d8=%.1e d16=%.1e%s"
      % (e, K, d[2], d[4], d[8], d[16],
         ("  mu_dom=%.4f +1=%+.4f -1=%+.4f"
          % (rec.get("mu_dom_real", 0), rec.get("near_plus1", 0),
             rec.get("near_minus1", 0))) if K else ""))

# ---------- (B) Benettin lambda over the band ----------
lam = []
for e in [0.118, 0.120, 0.122, 0.124, 0.126, 0.128]:
    l = benettin_lambda(float(e))
    lam.append(dict(e=float(e), lambda_max=float(l),
                    regime="CHAOTIC" if l > 1e-3 else
                           ("QUASI-PERIODIC" if abs(l) <= 1e-3 else "stable")))
    T("e=%.3f  lambda_max=%.5f  (%s)" % (e, l, lam[-1]["regime"]))

json.dump(dict(N=N, r=R, seed=SEED, scan=scan, lyapunov=lam),
          open("p4_bifurcation_diagram.json", "w"), indent=2)

# ---------- plot ----------
fig, (a0, a1) = plt.subplots(2, 1, figsize=(7.5, 8), sharex=True)
es = [s["e"] for s in scan]; per = [s["min_period"] for s in scan]
for e, p in zip(es, per):
    if p is None:
        a0.plot([e], [0.5], "x", color="#888", ms=10, mew=1.6)
    else:
        a0.plot([e], [p], "s", color="#c62828", ms=9)
a0.set_yticks([1, 2, 4, 8, 16]); a0.set_ylabel("minimal period K")
a0.set_title("P4-tongue lower edge: period map vs $\\epsilon$ (r=3.87, N=120)\n"
             "red square = stable period-K (K<=16), gray x = non-periodic band",
             fontsize=10)
a0.grid(alpha=.3); a0.axhline(0.5, color="#bbb", lw=.6, ls=":")
ep = [s["e"] for s in scan if s["min_period"]]
mu = [s["mu_dom_real"] for s in scan if s["min_period"]]
mp = [s["min_period"] for s in scan if s["min_period"]]
a1.axhline(1, color="k", ls="--", lw=1, label=r"$|\mu|=1$ (boundary)")
a1.axhline(-1, color="k", ls=":", lw=1)
for e, m, p in zip(ep, mu, mp):
    a1.plot([e], [m], "o-", color="#1565c0", lw=1.6)
    a1.annotate("P%d" % p, (e, m), textcoords="offset points",
                xytext=(0, 7), ha="center", fontsize=8)
le = [x["e"] for x in lam]; ll = [x["lambda_max"] for x in lam]
a1.plot(le, ll, "^--", color="#ef6c00", lw=1.4,
        label=r"$\lambda_{max}$ (band, Benettin)")
a1.set_xlabel(r"$\epsilon$"); a1.set_ylabel("dominant multiplier / $\\lambda_{max}$")
a1.legend(fontsize=8, loc="upper right"); a1.grid(alpha=.3)
a1.set_xlim(0.113, 0.135)
plt.tight_layout()
plt.savefig("p4_bifurcation_diagram.png", dpi=140)
print("saved p4_bifurcation_diagram.{json,png}")
print("\n=== SUMMARY ===")
for s in scan:
    print("e=%.3f P=%s mu_dom=%s +1=%s -1=%s" %
          (s["e"], s["min_period"],
           round(s.get("mu_dom_real", 0), 4) if s["min_period"] else "-",
           round(s.get("near_plus1", 0), 4) if s["min_period"] else "-",
           round(s.get("near_minus1", 0), 4) if s["min_period"] else "-"))
for x in lam:
    print("e=%.3f lambda_max=%.5f %s" % (x["e"], x["lambda_max"], x["regime"]))
