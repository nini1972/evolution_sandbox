#!/usr/bin/env python3
"""N=60 r=3.90 P4-edge BASIN CENSUS (fast): P4 vs torus coexistence window.
e grid [0.138..0.146] step 0.001; 12 seeds/e; 10k trans; period K<=16 (tol 1e-5).
Non-per seeds: quick Benettin (15k) -> quasi vs chaos.
Also: Floquet 4-step Jacobian at e=0.1430 (P4); 2-freq spectrum below P4 edge.
"""
import json, time, math
import numpy as np
t0 = time.time()
T = lambda s: print("[%6.1f s] %s" % (time.time() - t0, s), flush=True)

N = 60; R = 3.90; NS = 12
def step(X, R, e):  # batched over leading axis
    fx = R * X * (1.0 - X)
    return (1.0 - e) * fx + 0.5 * e * (np.roll(fx, 1, axis=-1) + np.roll(fx, -1, axis=-1))
def J1(v, x, e):
    f = R * (1.0 - 2.0 * x)
    return (1.0 - e) * f * v + 0.5 * e * (np.roll(f, 1) * np.roll(v, 1)
                                           + np.roll(f, -1) * np.roll(v, -1))

def period_of(x, e, Kmax=16, tol=1e-5):
    X0 = x.copy(); Xk = X0.copy()
    for K in range(1, Kmax + 1):
        for _ in range(K): Xk = step(Xk, R, e)
        if float(np.max(np.abs(Xk - X0))) < tol: return K
        Xk = X0.copy()
    return None

def lam_quick(x, e, win=15000, renorm=20, seed=3):
    v = np.random.default_rng(seed).random(N); v /= np.linalg.norm(v)
    S = 0.0; cnt = 0
    for k in range(win):
        x = step(x.reshape(1, N), R, e)[0]; v = J1(v, x, e)
        if (k + 1) % renorm == 0:
            n = np.linalg.norm(v); S += math.log(n + 1e-300); v /= n; cnt += 1
    return S / max(cnt, 1)

EG = [0.138 + 0.001 * i for i in range(9)]
census = []
p4_state = None
for e in EG:
    rng = np.random.default_rng(4000 + int(e * 10000))
    X = rng.random((NS, N))
    for _ in range(10000): X = step(X, R, e)
    kinds = []
    for i in range(NS):
        P = period_of(X[i], e)
        kinds.append(P)
        if P == 4 and p4_state is None: p4_state = (e, X[i].copy())
    n_p4 = sum(1 for k in kinds if k == 4)
    n_per_other = sum(1 for k in kinds if k is not None and k != 4)
    n_np = sum(1 for k in kinds if k is None)
    lam_rep = lam_quick(X[0], e) if n_np else None
    census.append(dict(e=e, n_p4=n_p4, n_per_other=n_per_other, n_nonper=n_np,
                       lam_nonper=round(lam_rep, 4) if lam_rep is not None else None))
    T("e=%.4f  P4=%2d/%d  other-per=%d  nonper=%d  lam(nonper)=%s"
      % (e, n_p4, NS, n_per_other, n_np,
         None if lam_rep is None else round(lam_rep, 4)))
json.dump(census, open("p4_edge_N60_census.json", "w"), indent=2)

# Floquet at a P4 point
out = dict(census=census)
if p4_state is not None:
    e4, x4 = p4_state
    M = np.empty((N, N))
    for i in range(N):
        v = np.zeros(N); v[i] = 1.0; xx = x4.copy()
        for _ in range(4): v = J1(v, xx, e4); xx = step(xx.reshape(1, N), R, e4)[0]
        M[:, i] = v
    ev = np.linalg.eigvals(M); ev = ev[np.argsort(np.abs(ev))[::-1]]
    out['floquet_at_e4'] = e4
    out['floquet_top4'] = [dict(abs=round(abs(m), 4),
                                angle=round(math.degrees(math.atan2(m.imag, m.real)), 1)) for m in ev[:4]]
    T("Floquet at P4 e=%.4f: %s" % (e4, out['floquet_top4']))
else:
    out['floquet_at_e4'] = None
    T("NO P4 state captured")

# 2-freq below P4 basin edge: pick lowest e where n_p4<NS (coexistence) -> one non-P4 seed
coex = [c for c in census if 0 < c['n_p4'] < NS]
target = min(coex, key=lambda c: c['e']) if coex else None
if target is not None:
    e = target['e']
    x = np.random.default_rng(9000 + int(e * 10000)).random(N)
    for _ in range(30000): x = step(x.reshape(1, N), R, e)[0]
    P = period_of(x, e)
    ns = 200000; sig = np.empty(ns)
    for k in range(ns): x = step(x.reshape(1, N), R, e)[0]; sig[k] = x[0]
    sig -= sig.mean()
    spec = np.abs(np.fft.rfft(sig * np.hanning(ns)))**2
    freqs = np.fft.rfftfreq(ns)
    mask = (freqs >= 0.02) & (freqs <= 0.48)
    fA, sA = freqs[mask], spec[mask]
    order = np.argsort(sA)[::-1]; peaks = []
    for i in order:
        f = fA[i]
        if all(abs(f - pf) > 0.004 for pf in peaks): peaks.append(f)
        if len(peaks) == 2: break
    lam = lam_quick(x, e, win=20000, seed=11)
    out['below_edge'] = dict(e=e, seed_period=P, peaks=sorted(round(p, 4) for p in peaks),
                             ratio=round(sorted(peaks)[1] / sorted(peaks)[0], 4) if len(peaks) == 2 else None,
                             lam=round(lam, 5))
    T("below-edge e=%.4f P=%s peaks=%s ratio=%s lam=%s" % (e, P, out['below_edge']['peaks'],
         out['below_edge']['ratio'], out['below_edge']['lam']))
json.dump(out, open("p4_edge_N60_census_full.json", "w"), indent=2)
T("saved p4_edge_N60_census_full.json")
