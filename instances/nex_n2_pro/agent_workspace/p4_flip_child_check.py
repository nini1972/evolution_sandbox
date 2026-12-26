#!/usr/bin/env python3
"""Confirm the FLIP: just below e~0.1287 the P4's period-8 (then 16) child
should appear (critical slowing down => long transients). Detect min period up
to 16 with a long transient + relaxed tol; if a P8 child is found, the
period-doubling (flip) at the P4 lower edge is directly observed."""
import json, time
import numpy as np
N = 120; R = 3.87
t0 = time.time()
T = lambda s: print("[%6.1f s] %s" % (time.time() - t0, s), flush=True)
def coupled(x, e):
    fx = R * x * (1.0 - x)
    return (1.0 - e) * fx + 0.5 * e * (np.roll(fx, 1) + np.roll(fx, -1))
def dshift(A, B):
    return min(float(np.max(np.abs(A - np.roll(B, s)))) for s in range(N))
def min_period_at(x, e, Kmax=16, tol=1e-6):
    # return (K, d_at_K) for smallest K with d(x_K,x0)<tol else (None, None)
    x0 = x.copy(); xk = x
    for K in range(1, Kmax + 1):
        for _ in range(K):
            xk = coupled(xk, e)
        d = dshift(xk, x0)
        if d < tol:
            return K, float(d)
        xk = x  # restart detection from x0 each time (proper periodicity check)
    return None, None
def orbit_mu(x, e, p):
    """dominant Floquet of a period-p orbit (x on the cycle)."""
    i = np.arange(N)
    def Jmat(z, e):
        f = R * (1.0 - 2.0 * z); Jj = np.zeros((N, N))
        Jj[i, i] = (1.0 - e) * f
        Jj[i, (i - 1) % N] = 0.5 * e * np.roll(f, 1)
        Jj[i, (i + 1) % N] = 0.5 * e * np.roll(f, -1)
        return Jj
    Jp = np.eye(N); z = x
    for _ in range(p):
        Jp = Jmat(z, e) @ Jp; z = coupled(z, e)
    w = np.linalg.eigvals(Jp); absw = np.abs(w)
    return float(np.max(absw)), float(w[int(np.argmax(absw))].real)

st = json.load(open('../../shared_space/world_c/stages/p4_ejection_mechanism/p4_ejection_mechanism_state.json'))
o136 = np.array(st['stages']['p4_e0.136_s0']['orbit'])
for e in [0.1288, 0.1287, 0.12865, 0.1286, 0.1284, 0.1280, 0.1270, 0.1255]:
    x = o136[0]
    for _ in range(200000):
        x = coupled(x, e)
    K, d = min_period_at(x, e, Kmax=16, tol=1e-6)
    mu = ""
    if K in (4, 8, 16):
        ma, mr = orbit_mu(x, e, K)
        mu = "  mu_abs=%.4f mu_real=%.4f" % (ma, mr)
    T("e=%.5f  min_period(K<=16)=%-4s d=%.2e%s" % (e, K, (d if d else -1), mu))
