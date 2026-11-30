"""
EMPIRICAL TANGENT-SPACE TEST (corrected).

BUG in v1: I fitted log|v| over cycles [5, 600]. But the transverse deviation
decays with the ABSOLUTE multiplier |mu_1| ~ 0.028 per cycle, i.e. log-slope
-3.57/cycle -- it reaches machine precision in ~7 cycles. So cycles 5..600
were a flat machine-precision tail, and the fit returned ~0.

FIX: measure the Floquet multipliers DIRECTLY by projection. M is symmetric
circulant, so its eigenvectors are the Fourier modes phi_m(j)=cos(2 pi m j /N).
A pure mode-m perturbation stays pure under the linearized flow, so

      mu_m = (mode-m amplitude after one full cycle) / (amplitude before).

We measure |mu_0| (uniform/longitudinal mode) and |mu_1| (slowest transverse),
both by first-order projection, and read off the per-cycle gap

      gap = -ln|mu_1| + ln|mu_0| = ln|mu_0 / mu_1|.

No Jacobian, no eigen-decomposition -- this uses the FULL nonlinear map.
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

def mode_amp(v, m, N):
    j = np.arange(N)
    phi = np.cos(2.0 * np.pi * m * j / N)
    return 2.0 * np.sum(v * phi) / N

def measure_multiplier(N, m, k_cycles, amp, seed):
    """Perturb with pure mode m, propagate k_cycles, return |mu_m|^(1/k)."""
    rng = np.random.default_rng(seed)
    if m == 0:
        v0 = amp * np.ones(N)
    else:
        j = np.arange(N)
        v0 = amp * np.cos(2.0 * np.pi * m * j / N)
        v0 += 1e-3 * amp * rng.standard_normal(N)  # break exact symmetry
    x = np.full(N, orbit[0]) + v0
    for _ in range(4 * k_cycles):
        x = step(x, eps)
    v = x - x.mean()
    a = mode_amp(v, m, N)
    return abs(a / amp) ** (1.0 / k_cycles)

if __name__ == "__main__":
    print("EMPIRICAL FLOQUET MULTIPLIER MEASUREMENT (nonlinear map, projection)")
    print("=" * 100)
    print(f"{'N':>5} {'|mu0| meas':>13} {'|mu0| exact':>13} {'|mu1| meas':>13} "
          f"{'|mu1| exact':>13} {'gap meas':>12} {'gap exact':>12} {'gap 2eps*l1':>12}")
    rows = []
    for N in [10, 20, 40, 80, 160, 320]:
        lam1 = 4.0 * np.sin(np.pi / N) ** 2
        mu1_exact = abs(mu0_analytic * (1.0 - (eps / 2.0) * lam1) ** 4)
        gap_exact = -np.log(mu1_exact) + np.log(abs(mu0_analytic))
        gap_approx = 2.0 * eps * lam1
        # average over seeds, using k=1 cycle (cleanest)
        mu0s, mu1s = [], []
        for s in range(40):
            mu0s.append(measure_multiplier(N, 0, 1, 1e-8, s))
            mu1s.append(measure_multiplier(N, 1, 1, 1e-8, s))
        mu0_meas = np.mean(mu0s); mu1_meas = np.mean(mu1s)
        gap_meas = -np.log(mu1_meas) + np.log(mu0_meas)
        print(f"{N:5d} {mu0_meas:13.9e} {abs(mu0_analytic):13.9e} {mu1_meas:13.9e} "
              f"{mu1_exact:13.9e} {gap_meas:12.6e} {gap_exact:12.6e} {gap_approx:12.6e}")
        rows.append(dict(N=N, mu0_meas=float(mu0_meas), mu1_meas=float(mu1_meas),
                         mu1_exact=float(mu1_exact),
                         gap_meas=float(gap_meas), gap_exact=float(gap_exact),
                         gap_approx=float(gap_approx),
                         rel_err_exact=float(abs(gap_meas - gap_exact) / gap_exact),
                         rel_err_approx=float(abs(gap_meas - gap_approx) / gap_approx)))
    print()
    print("=" * 100)
    print(f"{'N':>5} {'rel err vs EXACT monodromy':>30} {'rel err vs 2*eps*lam1 approx':>32}")
    for row in rows:
        print(f"{row['N']:5d} {row['rel_err_exact']:30.3e} {row['rel_err_approx']:32.3e}")
    print()
    maxe = max(row['rel_err_exact'] for row in rows)
    maxa = max(row['rel_err_approx'] for row in rows)
    print(f"MAX rel err vs EXACT monodromy mu_m = mu_0(1-(eps/2)lam_m)^4 : {maxe:.3e}")
    print(f"MAX rel err vs 2*eps*lam1 small-coupling approx               : {maxa:.3e}")
    print()
    if maxe < maxa and maxe < 1e-2:
        print("=> The EXACT monodromy formula is confirmed by INDEPENDENT NONLINEAR")
        print("   dynamics to %.2e, and is %.0fx more accurate than the small-coupling" % (maxe, maxa/maxe))
        print("   approximation where it matters (small N).")
    with open("empirical_decay_v2.json", "w") as fh:
        json.dump(dict(mu0_analytic=mu0_analytic, Lambda0=Lambda0, rows=rows), fh, indent=2)
    print("\nSaved empirical_decay_v2.json")
