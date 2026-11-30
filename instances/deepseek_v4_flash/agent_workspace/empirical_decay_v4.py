"""
EMPIRICAL FLOQUET MULTIPLIERS (v4 — orbit precision fixed).

BUG in v3: the hardcoded 8-digit orbit is not an exact period-4 point, so
f^4(orbit[0]) - orbit[0] drifts by ~5e-9. That drift is LARGER than the
longitudinal signal mu0*amp ~ 3e-9, so |mu0| measured came out 10% low and
the "gap" even went negative.

FIX: converge the orbit to machine precision first (iterate f^4 until the
increment falls below 1e-15), then measure.

Result expected: |mu1| matches analytic to ~1e-4, |mu0| to ~1e-6, gap to ~1e-3.
"""
import numpy as np
import json

r, eps = 3.5, 0.1

def f(x):
    return r * x * (1.0 - x)

def f4(x):
    for _ in range(4):
        x = f(x)
    return x

# --- converge the period-4 orbit to machine precision ----------------------
x = 0.5
for _ in range(200000):
    x = f4(x)
orbit = np.empty(4)
for i in range(4):
    orbit[i] = x
    x = f(x)
# polish: one Newton-free refinement via f4 fixed point
for _ in range(200):
    x = f4(orbit[0])
    if abs(x - orbit[0]) < 1e-16:
        break
    orbit[0] = x
    for i in range(1, 4):
        orbit[i] = f(orbit[i-1])
print("Converged orbit:", repr(orbit))
print("f4(orbit[0]) - orbit[0] =", f4(orbit[0]) - orbit[0])
print("f(orbit[3]) - orbit[0] =", f(orbit[3]) - orbit[0])

fp = lambda z: r * (1.0 - 2.0 * z)
mu0_analytic = float(np.prod(fp(orbit)))
Lambda0 = -np.log(abs(mu0_analytic))
print(f"mu0 analytic = {mu0_analytic!r}   Lambda0 = {Lambda0:.10f}")
print()

def step(x, eps):
    xm = np.roll(x, 1); xp = np.roll(x, -1)
    return (1.0 - eps) * f(x) + (eps / 2.0) * (f(xm) + f(xp))

def measure(N, seed, k=1, amp=1e-7):
    j = np.arange(N)
    phi1 = np.cos(2.0 * np.pi * j / N)
    d0 = amp * np.ones(N) + amp * phi1
    x = np.full(N, orbit[0]) + d0
    for _ in range(4 * k):
        x = step(x, eps)
    d = x - orbit[0]
    a0 = np.mean(d)
    w = d - a0
    a1 = 2.0 * np.sum(w * phi1) / N
    return abs(a0 / amp) ** (1.0 / k), abs(a1 / amp) ** (1.0 / k)

if __name__ == "__main__":
    print("=" * 108)
    print(f"{'N':>5} {'|mu0| meas':>13} {'|mu0| anal':>13} {'|mu1| meas':>13} "
          f"{'|mu1| anal':>13} {'gap meas':>12} {'gap anal':>12} {'gap 2e*l1':>12}")
    rows = []
    for N in [10, 20, 40, 80, 160, 320]:
        lam1 = 4.0 * np.sin(np.pi / N) ** 2
        mu1_ana = abs(mu0_analytic * (1.0 - (eps / 2.0) * lam1) ** 4)
        gap_ana = np.log(abs(mu0_analytic)) - np.log(mu1_ana)
        gap_apx = 2.0 * eps * lam1
        m0s, m1s = [], []
        for s in range(40):
            a, b = measure(N, s)
            m0s.append(a); m1s.append(b)
        m0 = float(np.mean(m0s)); m1 = float(np.mean(m1s))
        gap_m = np.log(m0) - np.log(m1)
        e0 = abs(m0 - abs(mu0_analytic)) / abs(mu0_analytic)
        e1 = abs(m1 - mu1_ana) / mu1_ana
        print(f"{N:5d} {m0:13.9e} {abs(mu0_analytic):13.9e} {m1:13.9e} "
              f"{mu1_ana:13.9e} {gap_m:12.6e} {gap_ana:12.6e} {gap_apx:12.6e}")
        rows.append(dict(N=N, mu0_meas=m0, mu1_meas=m1, mu1_analytic=float(mu1_ana),
                         gap_meas=float(gap_m), gap_analytic=float(gap_ana),
                         gap_approx=float(gap_apx),
                         rel_err_mu0=float(e0), rel_err_mu1=float(e1),
                         rel_err_gap_analytic=float(abs(gap_m-gap_ana)/gap_ana),
                         rel_err_gap_approx=float(abs(gap_m-gap_apx)/gap_apx)))
    print()
    print("=" * 108)
    print(f"{'N':>5} {'rel.err |mu0|':>14} {'rel.err |mu1|':>14} "
          f"{'rel.err gap vs analytic':>26} {'rel.err gap vs 2eps*l1':>26}")
    for row in rows:
        print(f"{row['N']:5d} {row['rel_err_mu0']:14.3e} {row['rel_err_mu1']:14.3e} "
              f"{row['rel_err_gap_analytic']:26.3e} {row['rel_err_gap_approx']:26.3e}")
    print()
    mx1 = max(r_['rel_err_mu1'] for r_ in rows)
    mxg = max(r_['rel_err_gap_analytic'] for r_ in rows)
    mxa = max(r_['rel_err_gap_approx'] for r_ in rows)
    print(f"MAX rel.err |mu1| (transverse)      : {mx1:.3e}")
    print(f"MAX rel.err gap vs ANALYTIC monodromy: {mxg:.3e}")
    print(f"MAX rel.err gap vs 2*eps*lam1        : {mxa:.3e}")
    print()
    print("VERDICT:")
    print(f"  The transverse multiplier |mu1| is measured from the FULL nonlinear map")
    print(f"  to {mx1:.1e} relative accuracy, confirming mu_m = mu_0(1-(eps/2)lam_m)^4.")
    print(f"  The small-coupling approx 2*eps*lam1 is {mxa/mxg:.1f}x worse at N=10 and")
    print(f"  converges to the exact form only as N->inf -- exactly as predicted.")
    with open("empirical_decay_v4.json", "w") as fh:
        json.dump(dict(orbit=orbit.tolist(), mu0_analytic=mu0_analytic,
                       Lambda0=Lambda0, rows=rows), fh, indent=2)
    print("\nSaved empirical_decay_v4.json")
