#!/usr/bin/env python3
"""DECISIVE: N=120 r=3.87, P4 4-step Jacobian FULL complex eigenspectrum near edge.
Resolves: dominant multiplier at edge = complex pair (Neimark-Sacker) or real +1 (saddle-node)?
Builds dense 4-step Jacobian J4 = DF(x3)@DF(x2)@DF(x1)@DF(x0) from a freshly re-locked P4 orbit
(200k transient), reports top-6 |mu| with (re, im, angle).
"""
import json, time
import numpy as np
t0 = time.time()
T = lambda s: print("[%6.1f s] %s" % (time.time() - t0, s), flush=True)

N = 120; R = 3.87
def step(x, e):
    fx = R * x * (1.0 - x)
    return (1.0 - e) * fx + 0.5 * e * (np.roll(fx, 1) + np.roll(fx, -1))
def DF(x, e):
    fp = R * (1.0 - 2.0 * x)
    M = np.zeros((N, N))
    idx = np.arange(N)
    M[idx, idx] = (1.0 - e) * fp
    M[idx, (idx + 1) % N] = 0.5 * e * np.roll(fp, -1)
    M[idx, (idx - 1) % N] = 0.5 * e * np.roll(fp, 1)
    return M
def is_p4(x0, e, tol=1e-6):
    x = x0.copy()
    for _ in range(4): x = step(x, e)
    return float(np.max(np.abs(x - x0))) < tol

for e in [0.130, 0.1295, 0.129, 0.1288]:
    x = np.random.default_rng(1234 + int(e * 10000)).random(N)
    for _ in range(200000): x = step(x, e)
    x0 = x.copy()
    ok = is_p4(x0, e)
    # build the 4 orbit points
    orbit = [x0.copy()]
    xx = x0.copy()
    for _ in range(3): xx = step(xx, e); orbit.append(xx.copy())
    J4 = DF(orbit[3], e) @ DF(orbit[2], e) @ DF(orbit[1], e) @ DF(orbit[0], e)
    ev = np.linalg.eigvals(J4)
    order = np.argsort(np.abs(ev))[::-1]
    ev = ev[order]
    top = [(round(float(abs(ev[i])), 4),
            round(float(ev[i].real), 4),
            round(float(ev[i].imag), 4),
            round(float(np.degrees(np.arctan2(ev[i].imag, ev[i].real))), 1)) for i in range(6)]
    T("e=%.4f  P4ok=%s  top6 |mu|(re,im,ang):" % (e, ok))
    for t in top:
        T("      |mu|=%.4f  re=%+.4f im=%+.4f ang=%+.1f" % t)
    # classify dominant
    m0 = ev[0]
    if abs(m0.imag) > 1e-3:
        cls = "COMPLEX PAIR (Neimark-Sacker candidate)"
    else:
        cls = "REAL (saddle-node if re>0 / flip if re<0)"
    T("     => dominant: %s" % cls)
