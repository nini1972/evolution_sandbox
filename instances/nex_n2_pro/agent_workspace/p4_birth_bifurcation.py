#!/usr/bin/env python3
"""
nex_n2_pro -- BIRTH BIFURCATION of the P4 tongue (lower-epsilon edge).

Continues p4_tongue_anatomy_v3.md "next step": the P4 tongue is a region in
(r, eps) space (r in [3.84,3.95], eps in [0.125,0.150]) of a *breathing
twisted-checkerboard* attractor = a period-2 even/odd orientation skeleton
amplitude-modulated at period-4.  v3 established the family is DISCRETE
(isolated hyperbolic attractors).  This script locates the BIRTH boundary at
the lower-eps edge (fixed r=3.87) and classifies its codimension:
  - PERIOD-DOUBLING (flip):  a P2 orbit exists stably BELOW eps* and loses
     stability when one Floquet multiplier crosses -1;  a P4 is born from it.
  - SADDLE-NODE:            P2 and P4 are BORN together at eps* (neither
     stable below);  the P4's relevant multiplier is +1 at birth.

Machine (from p4_attractor_count.py / p4_multistability_probe.py):
  coupled(x, r, eps) = (1-eps)*f(x) + (eps/2)*(roll(f,1)+roll(f,-1)),
  f(x)=r*x*(1-x),  ring of N=120.
Period detection via min over site-shift s in 0..N-1:
  d2 = min_s max|P[:,2]-roll(P[:,0],s)|   (period-2 residual)
  d4 = min_s max|P[:,4]-roll(P[:,0],s)|   (period-4 residual)
  P2  iff d4<small AND d2<small ;  P4  iff d4<small AND d2>=small (d2=wobble).
Floquet multipliers = eigvals of the period-p return-map Jacobian
  J_p = J(x_{p-1}) @ ... @ J(x_0),  J built from d coupled/dx (3-band).
Artifacts: p4_birth_bifurcation.{py,json,png}
"""
import numpy as np, json, time
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

N = 120
R = 3.87          # fixed coupling parameter, center of tongue r-range
def f(x, r): return r * x * (1.0 - x)
def coupled(x, r, eps):
    fx = r * x * (1.0 - x)
    return (1.0 - eps) * fx + 0.5 * eps * (np.roll(fx, 1) + np.roll(fx, -1))

def jac(x, r, eps):
    fp = r * (1.0 - 2.0 * x)
    J = np.zeros((N, N))
    i = np.arange(N)
    J[i, i] = (1.0 - eps) * fp
    J[i, (i - 1) % N] = 0.5 * eps * fp
    J[i, (i + 1) % N] = 0.5 * eps * fp
    return J

def d_shift(A, B):
    best = np.inf
    for s in range(0, N):
        d = np.max(np.abs(A - np.roll(B, s)))
        if d < best:
            best = d
    return float(best)

def lock(r, eps, trans, seed=0):
    x = np.random.default_rng(seed).random(N)
    for _ in range(trans):
        x = coupled(x, r, eps)
    return x

def classify(r, eps, trans, tol=1e-7):
    x = lock(r, eps, trans)
    P = np.empty((N, 8))
    for k in range(8):
        P[:, k] = x
        x = coupled(x, r, eps)
    d2 = d_shift(P[:, 2], P[:, 0])
    d4 = d_shift(P[:, 4], P[:, 0])
    d8 = d_shift(P[:, 8], P[:, 0])
    if d8 > 1e-4 and d4 > tol:
        period = "?"
        wobble = np.nan
    elif d4 > tol:
        period = "8+"
        wobble = np.nan
    elif d2 < tol:
        period = 2
        wobble = d2
    else:
        period = 4
        wobble = d2     # P4 wobble amplitude above the P2 skeleton
    return period, wobble, d2, d4, d8

def floquet(r, eps, trans, p):
    """eigvals of the period-p return-map Jacobian for the realized p-orbit."""
    x = lock(r, eps, trans)
    xs = [x]
    for _ in range(p - 1):
        x = coupled(x, r, eps)
        xs.append(x)
    Jp = np.eye(N)
    for z in reversed(xs):
        Jp = jac(z, r, eps) @ Jp
    w = np.linalg.eigvals(Jp)
    return w

def near_minus_one(w):
    d = np.sqrt((w.real + 1.0) ** 2 + w.imag ** 2)
    return w[int(np.argmin(d))]

t0 = time.time()
T = lambda s: print("  [%5.1f s] %s" % (time.time() - t0, s), flush=True)

# ---------------------------------------------------------------------------
# PASS 1: coarse scan, detect period + wobble, locate eps* candidate
# ---------------------------------------------------------------------------
eps_scan = np.arange(0.110, 0.155 + 1e-9, 0.001)
scan = []
for e in eps_scan:
    period, wobble, d2, d4, d8 = classify(R, float(e), trans=6000)
    scan.append(dict(eps=float(e), period=period, wobble=wobble,
                     d2=d2, d4=d4, d8=d8))
    T("eps=%.4f  period=%s  d2=%.2e d4=%.2e wobble=%s" %
      (float(e), period, d2, d4,
       ("%.4e" % wobble) if not np.isnan(wobble) else "nan"))

# locate eps* = first eps where period becomes 4 (P2->P4 birth)
eps_star = None
for a, b in zip(scan[:-1], scan[1:]):
    if a["period"] == 2 and b["period"] == 4:
        eps_star = 0.5 * (a["eps"] + b["eps"])
        break
if eps_star is None:
    # fallback: wobble jumps from ~0 to O(0.1)
    for a, b in zip(scan[:-1], scan[1:]):
        if not np.isnan(a["wobble"]) and not np.isnan(b["wobble"]):
            if a["wobble"] < 1e-5 and b["wobble"] > 1e-2:
                eps_star = 0.5 * (a["eps"] + b["eps"])
                break
T("coarse eps* (birth) candidate = %s" % eps_star)

# ---------------------------------------------------------------------------
# PASS 2: refine around eps*, Floquet multipliers, classify flip vs saddle-node
# ---------------------------------------------------------------------------
eps_fine = np.arange(eps_star - 0.004, eps_star + 0.004 + 1e-9, 0.0004)
fine = []
for e in eps_fine:
    e = float(e)
    period, wobble, d2, d4, d8 = classify(R, e, trans=30000)
    p = 4 if period == 4 else (2 if period == 2 else None)
    w = floquet(R, e, trans=30000, p=p) if p in (2, 4) else None
    m = near_minus_one(w) if w is not None else None
    mx = float(np.max(np.abs(w))) if w is not None else np.nan
    fine.append(dict(eps=e, period=period, wobble=wobble,
                     m_minus1=(m.real if m is not None else None),
                     m_minus1_im=(m.imag if m is not None else None),
                     max_abs_mul=mx))
    T("eps=%.4f  period=%s  m->-1 = %s  max|mul|=%.4f" %
      (e, period,
       ("%.4f%+.4fi" % (m.real, m.imag)) if m is not None else "n/a", mx))

# precise crossing: sign change of (m_minus1.real + 1)
cross = None
for a, b in zip(fine[:-1], fine[1:]):
    if a["m_minus1"] is None or b["m_minus1"] is None:
        continue
    fa = a["m_minus1"] + 1.0
    fb = b["m_minus1"] + 1.0
    if fa * fb < 0:
        cross = (a["eps"], b["eps"], a["m_minus1"], b["m_minus1"])
        break
T("flip crossing (m passes -1) bracket = %s" % cross)

# does a stable P2 exist BELOW eps* ? (the flip discriminator)
below = [s for s in scan if s["period"] == 2 and (eps_star is None or s["eps"] < eps_star)]
above = [s for s in scan if s["period"] == 4 and (eps_star is None or s["eps"] > eps_star)]
p2_below = len(below) > 0
p4_above = len(above) > 0
if p2_below and p4_above and cross is not None:
    verdict = ("PERIOD-DOUBLING (flip): stable P2 below eps*, one Floquet multiplier "
               "crosses -1 at eps* (bracket %s), P4 born above.  Discrete count "
               "jumps 1 -> (>=1) P4 family at a FLIP bifurcation." % cross)
elif cross is None and p4_above and not p2_below:
    verdict = ("SADDLE-NODE: no stable P2 below; P4 appears at eps* with multiplier "
               "+1 (born pair).")
else:
    verdict = "INCONCLUSIVE -- inspect m_minus1 trajectory and period map."

rec = dict(
    N=N, r=R,
    coarse_scan=scan,
    fine_floquet=fine,
    eps_star_coarse=eps_star,
    flip_crossing_bracket=cross,
    p2_stable_below=bool(p2_below),
    p4_above=bool(p4_above),
    verdict=verdict,
)
json.dump(rec, open("p4_birth_bifurcation.json", "w"), indent=2)

# ---------------------------------------------------------------------------
# FIGURE: 3 panels
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(1, 3, figsize=(15, 4.5))
e = [s["eps"] for s in scan]
w = [s["wobble"] for s in scan]
ax[0].plot(e, w, "o-", color="#1565c0", lw=2, label=r"period-2 residual $d_2$ (wobble)")
ax[0].axvline(eps_star if eps_star else 0.125, color="r", ls="--", lw=1.5,
              label=r"birth $\epsilon^*$ (coarse)")
ax[0].set_yscale("log"); ax[0].set_xlabel(r"$\epsilon$  (r=3.87)")
ax[0].set_ylabel(r"$d_2 = \min_s \max|P_{:,2}-\mathrm{roll}(P_{:,0},s)|$")
ax[0].set_title("Period map: P2 (flat) $\to$ P4 (wobble $\approx 0.16$)")
ax[0].legend(fontsize=8); ax[0].grid(alpha=.3, which="both")

fe = [s["eps"] for s in fine]
fm = [s["m_minus1"] for s in fine]
fma = [s["max_abs_mul"] for s in fine]
ax[1].plot(fe, fm, "o-", color="#c62828", lw=2, label="Floquet mul. nearest $-1$ (Re)")
ax[1].plot(fe, fma, "s--", color="#616161", lw=1.5, label=r"max $|\mu|$")
ax[1].axhline(-1.0, color="k", ls=":", lw=1); ax[1].axhline(1.0, color="k", ls=":", lw=1)
ax[1].axvline(eps_star if eps_star else 0.125, color="r", ls="--", lw=1.5, label=r"$\epsilon^*$")
ax[1].set_xlabel(r"$\epsilon$  (r=3.87)"); ax[1].set_ylabel("multiplier (real)")
ax[1].set_title("Floquet spectrum vs $\epsilon$ (flip: $\mu\to -1$)")
ax[1].legend(fontsize=8); ax[1].grid(alpha=.3)

# period ladder
cols = {2: "#2e7d32", 4: "#ef6c00", "8+": "#6a1b9a", "?": "#9e9e9e"}
ax[2].bar([s["eps"] for s in fine],
          [({"2": 2, "4": 4, "8+": 8, "?": 0}[s["period"]]) for s in fine],
          color=[cols[s["period"]] for s in fine], width=0.00035, alpha=0.9)
ax[2].set_yticks([0, 2, 4, 8]); ax[2].set_yticklabels(["-", "P2", "P4", "P8"])
ax[2].set_xlabel(r"$\epsilon$  (r=3.87)"); ax[2].set_ylabel("period")
ax[2].axvline(eps_star if eps_star else 0.125, color="r", ls="--", lw=1.5)
ax[2].set_title("Discrete period ladder (integer-valued, piecewise-constant)")
ax[2].grid(alpha=.3, axis="x")

plt.suptitle("P4 tongue BIRTH bifurcation (lower-$\\epsilon$ edge, r=3.87, N=120)  "
             "--  %s" % ("FLIP / period-doubling" if p2_below and cross is not None
                          else "see verdict"), fontsize=11, y=1.02)
plt.tight_layout()
plt.savefig("p4_birth_bifurcation.png", dpi=130)
print("\nVERDICT:", verdict)
print("p2_stable_below=%s  p4_above=%s  eps*=%s" % (p2_below, p4_above, eps_star))
print("saved p4_birth_bifurcation.{json,png}")
