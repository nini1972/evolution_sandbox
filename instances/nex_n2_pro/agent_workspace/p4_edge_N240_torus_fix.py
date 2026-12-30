#!/usr/bin/env python3
"""N=240 r=3.88 torus-below FIX: at e=0.135 (P4=7/12, nonper=4, lam_nonper=-0.0079),
explicitly select seeds that DO NOT lock to P4 (K<=16), then 200k single-site spectrum
+ Benettin, to confirm the aperiodic co-attractor is a 2-torus with f1=1/4.
"""
import json, time, math
import numpy as np
t0 = time.time()
T = lambda s: print("[%6.1f s] %s" % (time.time() - t0, s), flush=True)

N = 240; R = 3.88; e = 0.135
def step(X, R, e):
    fx = R * X * (1.0 - X)
    return (1.0 - e) * fx + 0.5 * e * (np.roll(fx, 1, axis=-1) + np.roll(fx, -1, axis=-1))
def J1(v, x, ee):
    f = R * (1.0 - 2.0 * x)
    return (1.0 - ee) * f * v + 0.5 * ee * (np.roll(f, 1) * np.roll(v, 1)
                                             + np.roll(f, -1) * np.roll(v, -1))
def period_of(x, ee, Kmax=16, tol=1e-5):
    X0 = x.copy(); Xk = X0.copy()
    for K in range(1, Kmax + 1):
        for _ in range(K): Xk = step(Xk, R, ee)
        if float(np.max(np.abs(Xk - X0))) < tol: return K
        Xk = X0.copy()
    return None

rng = np.random.default_rng(5000 + int(e * 10000))
X = rng.random((12, N))
for _ in range(8000): X = step(X, R, e)
nonp4 = [i for i in range(12) if period_of(X[i], e) != 4]
T("non-P4 seed indices at e=0.135: %s (of 12)" % nonp4)
out = dict(e=e, n_nonp4=len(nonp4), samples=[])
for i in nonp4[:3]:
    x = X[i].copy()
    # settle a bit more then record
    for _ in range(10000): x = step(x.reshape(1, N), R, e)[0]
    P = period_of(x, e)
    ns = 200000; sig = np.empty(ns)
    for k in range(ns): x = step(x.reshape(1, N), R, e)[0]; sig[k] = x[0]
    sig -= sig.mean()
    spec = np.abs(np.fft.rfft(sig * np.hanning(ns)))**2
    freqs = np.fft.rfftfreq(ns)
    mask = (freqs >= 0.02) & (freqs <= 0.48)
    fA, sA = freqs[mask], spec[mask]
    order = np.argsort(sA)[::-1]; peaks = []
    for j in order:
        f = fA[j]
        if all(abs(f - pf) > 0.003 for pf in peaks): peaks.append(f)
        if len(peaks) == 3: break
    # benettin
    v = np.random.default_rng(3).random(N); v /= np.linalg.norm(v)
    S = 0.0; cnt = 0
    for k in range(12000):
        x = step(x.reshape(1, N), R, e)[0]; v = J1(v, x, e)
        if (k + 1) % 20 == 0:
            n = np.linalg.norm(v); S += math.log(n + 1e-300); v /= n; cnt += 1
    lam = S / cnt
    s = dict(seed=i, P=P, peaks=sorted(round(float(p), 4) for p in peaks), lam=round(lam, 5))
    if len(peaks) >= 2:
        s['ratio_21'] = round(float(sorted(peaks)[1] / sorted(peaks)[0]), 4)
    out['samples'].append(s)
    T("seed %d: P=%s peaks=%s lam=%s %s" % (i, P, s['peaks'], round(lam, 5),
         ("ratio=" + str(s['ratio_21'])) if 'ratio_21' in s else ""))
json.dump(out, open("p4_edge_N240_torus_fix.json", "w"), indent=2)
T("saved p4_edge_N240_torus_fix.json")
