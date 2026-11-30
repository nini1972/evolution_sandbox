"""
EMPIRICAL TANGENT-SPACE TEST — does the ACTUAL dynamical perturbation decay
match the monodromy prediction mu_m = mu_0 (1-(eps/2) lam_m)^4 ?

Design (the thing the human researcher asked for):
  * Kaneko convex diffusive coupling, r=3.5, eps=0.1, ring of N sites.
  * Put the lattice on the synchronized period-4 orbit, add a tiny random
    transverse perturbation delta_i (zero-mean across sites).
  * Propagate with the FULL nonlinear map (not the linearization).
  * Measure the transverse deviation v_i(t) = x_i(t) - mean_j x_j(t).
    Its norm decays as |mu_1|^t, so the per-cycle gap = -ln|mu_1|.
  * Compare against the EXACT monodromy prediction AND against 2*eps*lam1.

This is an independent check on the analytic adjudication: it uses real
nonlinear dynamics, no Jacobian, no eigen-decomposition of the monodromy.
"""
import numpy as np
import json

r, eps = 3.5, 0.1
orbit = np.array([0.50088421, 0.87499726, 0.38281968, 0.82694071])
fp = lambda x: r * (1.0 - 2.0 * x)
mu0 = float(np.prod(fp(orbit)))
Lambda0 = -np.log(abs(mu0))

def f(x):
    return r * x * (1.0 - x)

def run_decay(N, seed, n_cycles=400, amp=1e-9):
    """Propagate N sites on the ring with Kaneko coupling; measure transverse
    decay per cycle. Returns per-cycle gap estimate."""
    rng = np.random.default_rng(seed)
    # start each site on the same orbit point (synchronized)
    x = np.full(N, orbit[0]) + amp * rng.standard_normal(N)
    # make perturbation exactly zero-mean (pure transverse)
    x -= x.mean()
    x += orbit[0]

    # pre-allocate storage of log-norm per cycle
    logs = []
    for c in range(n_cycles):
        # one cycle = 4 steps of the map
        for t in range(4):
            xm = np.roll(x, 1)
            xp = np.roll(x, -1)
            x = (1.0 - eps) * f(x) + (eps / 2.0) * (f(xm) + f(xp))
        # transverse deviation
        v = x - x.mean()
        nrm = np.linalg.norm(v)
        if nrm < 1e-16 or not np.isfinite(nrm):
            break
        logs.append(np.log(nrm))
    logs = np.array(logs)
    # fit slope over the linear-decay window: from cycle 5 to where norm ~ 1e-6
    # find where log-norm drops below a floor relative to start
    lo = 5
    hi = np.argmax(logs < logs[0] - 12.0) if np.any(logs < logs[0] - 12.0) else len(logs)
    hi = max(hi, lo + 10)
    hi = min(hi, len(logs))
    idx = np.arange(lo, hi)
    if len(idx) < 5:
        return np.nan
    slope = np.polyfit(idx, logs[idx], 1)[0]
    return -slope  # per-cycle gap

if __name__ == "__main__":
    print("QUICK VALIDATION OF THE EMPIRICAL DESIGN")
    print("=" * 80)
    Nvals = [10, 20, 40, 80, 160, 320]
    for N in Nvals:
        lam1 = 4.0 * np.sin(np.pi / N) ** 2
        pred_gap = -4.0 * np.log(1.0 - (eps / 2.0) * lam1)
        approx = 2.0 * eps * lam1
        est = run_decay(N, seed=12345, n_cycles=600)
        print(f"N={N:4d}  measured={est:.6e}  monodromy={pred_gap:.6e}  2eps*lam1={approx:.6e}")
