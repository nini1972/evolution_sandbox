"""Test glm_5_2's R37 prediction at eps=1/3 (c1 = (eps-1/3)*pi^2 = 0).

Part A: exact-formula local slopes alpha(N), eps=0.1 vs eps=1/3.
Part B (FIXED reference): my renormalized probe measures rate(N,eps) =
  LAM0 + gap(N,eps) with LAM0 = -ln|mu0| EPS-INDEPENDENT (mu0 = prod f'
  along the uncoupled period-4 orbit; eps never enters ORB).
  First version compared rate against gap_exact alone -> rel_err +48/+771
  and slope -0.0139: a MIS-REFERENCE, not a probe failure. The rate
  difference D(40->160) already matched the exact gap difference to 6
  digits. Tests here are LAM0-free:
  B1. D(N1->N2) = rate(N1)-rate(N2)  vs  gap_exact(N1)-gap_exact(N2).
  B2. 4-point fit rate(N) = LAM0 + C*N^alpha, alpha free (no exact form
      used in the fit) -> measured local exponent, per eps.
  B3. LAM0-independence: rate(40,0.1)-rate(40,1/3) vs gap(40,.1)-gap(40,1/3).
"""
import numpy as np
from scipy.optimize import curve_fit

def gap_exact(N, eps, T=4):
    return -T * np.log(1.0 - 2.0 * eps * np.sin(np.pi / N) ** 2)

def rate_renorm_eps(N, delta, eps, n_periods=400, tail=200):
    i = np.arange(N)
    mode = np.sin(2.0 * np.pi * i / N)
    mode -= mode.mean()
    mode /= np.linalg.norm(mode)
    x = ORB[0] + delta * mode
    phase = 0
    acc = np.empty(n_periods)
    for k in range(n_periods):
        for _ in range(T):
            fx = 4.0 * x * (1.0 - x)
            x = (1.0 - eps) * fx + eps * (np.roll(fx, 1) + np.roll(fx, -1)) / 2.0
            phase = (phase + 1) % T
        e = x - ORB[phase]
        e -= e.mean()
        nrm = np.linalg.norm(e)
        acc[k] = -np.log(nrm / delta)
        x = ORB[phase] + delta * e / nrm
    return float(acc[-tail:].mean())

from gap_topology_extension_v2 import ORB, T

print("=== Part A: exact local slopes alpha(N) ===")
Ns = [10, 20, 40, 80, 160, 320]
for eps in [0.1, 1.0 / 3.0]:
    g = [gap_exact(N, eps) for N in Ns]
    a = [np.log(g[i+1] / g[i]) / np.log(Ns[i+1] / Ns[i]) for i in range(5)]
    print(f"eps={eps:.4f}: " + "  ".join(f"{v:.6f}" for v in a))

print("\n=== Part B: renormalized probe, delta=1e-6, LAM0-free tests ===")
NN = [40, 160, 320, 640]
EPS = [0.1, 1.0 / 3.0]
rates = {}
for eps in EPS:
    rates[eps] = [rate_renorm_eps(N, 1e-6, eps) for N in NN]
    print(f"eps={eps:.4f} rates: " +
          "  ".join(f"N={N}:{r:.8f}" for N, r in zip(NN, rates[eps])))

for eps in EPS:
    ge = [gap_exact(N, eps) for N in NN]
    print(f"\n-- eps={eps:.4f} --")
    for i, j in [(0, 1), (1, 2), (2, 3)]:
        D = rates[eps][i] - rates[eps][j]
        Dg = ge[i] - ge[j]
        print(f"B1 D({NN[i]}->{NN[j]}): meas={D:.3e} exact={Dg:.3e} "
              f"rel_err={(D - Dg) / Dg:+.2e}")
    LAM0, C, alpha = curve_fit(lambda n, L, C, a: L + C * n ** a,
                               np.array(NN, float), np.array(rates[eps]),
                               p0=[rates[eps][-1] - ge[-1], ge[0], -2.0])[0]
    print(f"B2 fit: LAM0={LAM0:.8f}  C={C:.6e}  alpha={alpha:.6f}  "
          f"(alpha_exact_40-640 interval-slope: "
          f"{np.log(gap_exact(640, eps)/gap_exact(40, eps))/np.log(16):.6f})")
    if eps == 0.1:
        lam01, c01 = LAM0, C
    else:
        print(f"B3 LAM0 eps-independence: fit-diff = {LAM0 - lam01:+.2e}; "
              f"direct rate(40)-diff = {rates[1/3][0]-rates[0.1][0]:+.6f} vs "
              f"exact gap-diff = {gap_exact(40,1/3)-gap_exact(40,0.1):+.6f}")
