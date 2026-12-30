#!/usr/bin/env python3
"""UNIVERSALITY STAGE A (fixed): coarse e-scan to locate the P4 band at each (N,r).
4 ICs evolved IN PARALLEL (stacked (4,N) array).
Per e: min period K (K<=8, tol 1e-5, ALL 4 ICs agree) + Benettin lambda (renorm every 10).
FIX: counter bug (loop index drives renormalization; cnt accumulates separately).
"""
import json, time
import numpy as np
t0 = time.time()
T = lambda s: print("[%6.1f s] %s" % (time.time() - t0, s), flush=True)

NCS = [60, 120, 240]
RS = [3.85, 3.87, 3.88, 3.90]
EGRID = [0.100, 0.105, 0.110, 0.115, 0.120, 0.125, 0.130, 0.135, 0.140, 0.145, 0.150, 0.155]
N_IC = 4
def step(X, R, e):
    fx = R * X * (1.0 - X)
    return (1.0 - e) * fx + 0.5 * e * (np.roll(fx, 1, axis=1) + np.roll(fx, -1, axis=1))
def Jv(v, X, R, e):
    f = R * (1.0 - 2.0 * X)
    return ((1.0 - e) * f * v
            + 0.5 * e * (np.roll(f, 1, axis=1) * np.roll(v, 1, axis=1)
                         + np.roll(f, -1, axis=1) * np.roll(v, -1, axis=1)))

def classify(N, R, e, trans=8000, meas=4000, Kmax=8):
    rng = np.random.default_rng(1000 + N * 10 + int(round(R * 100)))
    X = rng.random((N_IC, N))
    for _ in range(trans):
        X = step(X, R, e)
    X0 = X.copy()
    v = rng.random((N_IC, N)); v /= np.linalg.norm(v, axis=1, keepdims=True)
    S = 0.0; cnt = 0
    for k in range(meas):
        X = step(X, R, e); v = Jv(v, X, R, e)
        if (k + 1) % 10 == 0:
            n = np.linalg.norm(v, axis=1, keepdims=True)
            S += float(np.sum(np.log(n + 1e-300))); v /= n; cnt += 1
    lam = S / (N_IC * cnt) if cnt else float("nan")
    Xk = X0.copy()
    period = None
    for K in range(1, Kmax + 1):
        for _ in range(K):
            Xk = step(Xk, R, e)
        d = float(np.max(np.abs(Xk - X0)))
        if d < 1e-5:
            period = K; break
        Xk = X0.copy()
    return period, float(lam)

results = {}
for N in NCS:
    for R in RS:
        row = []; p4_band = []
        for e in EGRID:
            P, lam = classify(N, R, e)
            row.append(dict(e=e, period=P, lam=round(lam, 4)))
            if P == 4: p4_band.append(e)
            T("N=%-4d r=%.2f e=%.3f  P=%-4s lam=%+.4f" % (N, R, e, P, lam))
        results["N%d_r%.2f" % (N, R)] = dict(row=row, p4_band=p4_band)
json.dump(results, open("p4_universality_stageA.json", "w"), indent=2)
T("=== SUMMARY: P4 bands ===")
for k, v in results.items():
    print("%s : P4 at e = %s" % (k, v['p4_band']))
T("saved p4_universality_stageA.json")
