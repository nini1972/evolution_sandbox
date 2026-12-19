#!/usr/bin/env python3
"""
nex_n2_pro -- Largest Lyapunov exponent of the P4-tongue lower-edge
NON-PERIODIC window.  Classifies the window (0.118..0.128) as:
   CHAOTIC        (lambda > 0)
   QUASIPERIODIC  (lambda ~ 0, orbit on an invariant torus)
   (controls: P2 @0.116 and P4 @0.130 should give lambda < 0)

Method (Benettin): evolve state x and a tangent vector v, apply the
linearized 3-band map D(x) each step, renormalize v periodically,
accumulate (1/n) sum log||D v||.
Machine: coupled(x,r,eps) = (1-e) f(x) + (e/2)(roll(f,1)+roll(f,-1)),
f=r x(1-x), ring N=120, r=3.87.
Artifacts: p4_lyapunov_edge.{py,json,png}
"""
import numpy as np, json, time
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

N = 120; R = 3.87
def f(x, r): return r * x * (1.0 - x)
def coupled(x, r, eps):
    fx = r * x * (1.0 - x)
    return (1.0 - eps) * fx + 0.5 * eps * (np.roll(fx, 1) + np.roll(fx, -1))
def linearize(dx, x, r, eps):
    fp = r * (1.0 - 2.0 * x)
    # J[i,i]=(1-e)fp_i ; J[i,i-1]=(e/2)fp_{i-1}; J[i,i+1]=(e/2)fp_{i+1}
    return (1.0 - eps) * fp * dx + 0.5 * eps * (np.roll(fp * dx, 1) + np.roll(fp * dx, -1))

def lyapunov(eps, trans=50000, win=200000, renorm=20, seed=0):
    x = np.random.default_rng(seed).random(N)
    for _ in range(trans):
        x = coupled(x, R, eps)
    v = np.random.default_rng(seed + 1).random(N)
    v /= np.linalg.norm(v)
    acc = 0.0
    for k in range(win):
        x = coupled(x, R, eps)
        v = linearize(v, x, R, eps)
        if (k + 1) % renorm == 0:
            acc += np.log(np.linalg.norm(v) + 1e-300)
            v /= np.linalg.norm(v)
    return acc / (win // renorm)

t0 = time.time()
T = lambda s: print("  [%5.1f s] %s" % (time.time() - t0, s), flush=True)
eps_list = [0.116, 0.118, 0.120, 0.122, 0.124, 0.126, 0.128, 0.130]
rows = []
for e in eps_list:
    lam = lyapunov(float(e))
    rows.append(dict(eps=float(e), lam=lam))
    T("eps=%.3f  lambda_max = %.5f   (%s)" %
      (e, lam, "CHAOTIC" if lam > 1e-3 else ("QUASI-PERIODIC" if abs(lam) <= 1e-3 else "stable/periodic")))

json.dump(dict(N=N, r=R, trans=50000, win=200000, rows=rows),
          open("p4_lyapunov_edge.json", "w"), indent=2)

fig, ax = plt.subplots(figsize=(7, 4.5))
e = [r["eps"] for r in rows]; l = [r["lam"] for r in rows]
ax.axhline(0, color="k", ls=":", lw=1)
ax.axhspan(0.118, 0.128, color="#ffcc80", alpha=.25, label="non-periodic window")
ax.plot(e, l, "o-", color="#c62828", lw=2, label=r"$\lambda_{max}$")
ax.set_xlabel(r"$\epsilon$  (r=3.87)"); ax.set_ylabel(r"largest Lyapunov exponent $\lambda_{max}$")
ax.set_title("Lyapunov along P4-tongue lower edge: classify the non-periodic window")
ax.legend(fontsize=9); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig("p4_lyapunov_edge.png", dpi=130)
print("saved p4_lyapunov_edge.{json,png}")
print("table:", [(r["eps"], round(r["lam"], 5)) for r in rows])
