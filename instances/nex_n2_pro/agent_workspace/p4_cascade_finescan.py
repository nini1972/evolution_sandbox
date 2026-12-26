#!/usr/bin/env python3
"""Cascade confirmation: fine e-scan just below the P4 flip (e~0.1286) with a
LONG transient (critical slowing down near the flip). Search min period K<=32.
If a stable P8 (then P16) window appears just below the flip and then dies into
weak chaos, the P4 is the last stable orbit in a period-doubling cascade.
If it goes straight P4->chaos (no stable P8), the flip is cramped/subcritical."""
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
def min_period_at(x, e, Kmax=32, tol=1e-5):
    x0 = x.copy(); xk = x
    for K in range(1, Kmax + 1):
        for _ in range(K):
            xk = coupled(xk, e)
        d = dshift(xk, x0)
        if d < tol:
            return K, float(d)
        xk = x
    return None, None
def orbit_mu(x, e, p):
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
# fine grid across the flip, long transient (critical slowing down)
e_list = [0.12872, 0.12868, 0.12864, 0.12860, 0.12855, 0.12850,
          0.12840, 0.12820, 0.12780, 0.12700, 0.12550]
rows = []
for e in e_list:
    x = o136[0]
    for _ in range(300000):
        x = coupled(x, e)
    K, d = min_period_at(x, e, Kmax=32, tol=1e-5)
    mu = ""
    if K is not None:
        ma, mr = orbit_mu(x, e, K)
        mu = "  mu_abs=%.4f mu_real=%.4f" % (ma, mr)
    rows.append(dict(e=e, min_period=K, d=(d if d else None), )
    T("e=%.5f  min_period(K<=32)=%-4s d=%.1e%s" % (e, K, (d if d else -1), mu))
json.dump(dict(N=N, R=R, rows=rows), open("p4_cascade_finescan.json", "w"), indent=2, default=float)
print("saved p4_cascade_finescan.json")
