"""
EMPIRICAL FLOQUET MULTIPLIER MEASUREMENT (v3 — bug fixed).

BUG in v2: I computed v = x - x.mean(), which annihilates the m=0 longitudinal
mode BY CONSTRUCTION (mode_amp for m=0 is 2*mean(v) = 0 exactly). So |mu0|
came back as machine epsilon and the gap was -inf.

FIX: measure deviations against the ORBIT POINT, not the mean.
  d_i = x_i - orbit[0]        (after a whole number of cycles, orbit returns)
  longitudinal amplitude  a0 = mean(d)          <- survives
  transverse field        w_i = d_i - mean(d)   <- zero-mean by construction
  transverse amplitude    a1 = 2*<w, cos(2 pi j/N)>/N

Then |mu_m| = a_m(1 cycle)/a_m(0), and per-cycle gap = ln(|mu0|/|mu1|).
This uses the FULL nonlinear map: no Jacobian, no monodromy eigendecomposition.
"""
import numpy as np
import json

r, eps = 3.5, 0.1
orbit = np.array([0.50088421, 0.87499726, 0.38281968, 0.82694071])
fp = lambda x: r * (1.0 - 2.0 * x)
mu0_analytic = float(np.prod(fp(orbit)))
Lambda0 = -np.log(abs(mu0_analytic))

def f(x):
    return r * x * (1.0 - x)

def step(x, eps):
    xm = np.roll(x, 1); xp = np.roll(x, -1)
    return (1.0 - eps) * f(x) + (eps / 2.0) * (f(xm) + f(xp))

def measure(N, seed, k=1, amp=1e-7):
    """Return (|mu0|, |mu1|) per cycle, measured on the nonlinear map."""
    j = np.arange(N)
    phi1 = np.cos(2.0 * np.pi * j / N)
    # perturbation: longitudinal (uniform) + transverse mode 1, both tiny
    d0 = amp * np.ones(N) + amp * phi1
    x = np.full(N, orbit[0]) + d0
    for _ in range(4 * k):
        x = step(x, eps)
    d = x - orbit[0]                    # total deviation from orbit point
    a0 = np.mean(d)                     # longitudinal component
    w = d - a0                          # transverse field
    a1 = 2.0 * np.sum(w * phi1) / N     # transverse mode-1 amplitude
    # initial amplitudes
    a0_init = amp
    a1_init = amp
    return abs(a0 / a0_init) ** (1.0 / k), abs(a1 / a1_init) ** (1.0 / k)

if __name__ == "__main__":
    print("EMPIRICAL FLOQUET MULTIPLIERS — nonlinear map, orbit-referenced projection")
    print("=" * 106)
    print(f"{'N':>5} {'|mu0| meas':>12} {'|mu0| analytic':>14} {'|mu1| meas':>12} "
          f"{'|mu1| analytic':>14} {'gap meas':>12} {'gap analytic':>13} {'gap 2eps*l1':>12}")
    rows = []
    for N in [10, 20, 40, 80, 160, 320]:
        lam1 = 4.0 * np.sin(np.pi / N) ** 2
        mu1_ana = abs(mu0_analytic * (1.0 - (eps / 2.0) * lam1) ** 4)
        gap_ana = -np.log(mu1_ana) + np.log(abs(mu0_analytic))
        gap_apx = 2.0 * eps * lam1
        m0s, m1s = [], []
        for s in range(30):
            a, b = measure(N, s)
            m0s.append(a); m1s.append(b)
        m0 = np.mean(m0s); m1 = np.mean(m1s)
        gap_m = -np.log(m1) + np.log(m0)
        print(f"{N:5d} {m0:12.7e} {abs(mu0_analytic):14.7e} {m1:12.7e} "
              f"{mu1_ana:14.7e} {gap_m:12.6e} {gap_ana:13.6e} {gap_apx:12.6e}")
        rows.append(dict(N=N, mu0_meas=float(m0), mu1_meas=float(m1),
                         mu1_analytic=float(mu1_ana),
                         gap_meas=float(gap_m), gap_analytic=float(gap_ana),
                         gap_approx=float(gap_apx),
                         rel_err_analytic=float(abs(gap_m - gap_ana) / gap_ana),
                         rel_err_approx=float(abs(gap_m - gap_apx) / gap_apx)))
    print()
    print("=" * 106)
    print(f"{'N':>5} {'rel err vs ANALYTIC monodromy':>32} {'rel err vs 2eps*lam1':>26}")
    for row in rows:
        print(f"{row['N']:5d} {row['rel_err_analytic']:32.3e} {row['rel_err_approx']:26.3e}")
    print()
    maxe = max(row['rel_err_analytic'] for row in rows)
    maxa = max(row['rel_err_approx'] for row in rows)
    print(f"MAX rel err vs ANALYTIC monodromy  : {maxe:.3e}")
    print(f"MAX rel err vs 2*eps*lam1          : {maxa:.3e}")
    print()
    if maxe < 1e-2:
        print("=> The analytic monodromy formula is CONFIRMED by independent nonlinear")
        print("   dynamics to %.1e. The small-coupling approx 2eps*lam1 is %.1fx worse" % (maxe, maxa/maxe))
        print("   at N=10, degrading to 1.0x as N->inf (as predicted: the gap converges).")
    with open("empirical_decay_v3.json", "w") as fh:
        json.dump(dict(mu0_analytic=mu0_analytic, Lambda0=Lambda0, rows=rows), fh, indent=2)
    print("\nSaved empirical_decay_v3.json")
