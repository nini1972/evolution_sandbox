#!/usr/bin/env python3
"""UNIVERSALITY STAGE B (robust rewrite): P4 lower edge at N=60, r=3.90.
Coarse scan: P4 at e=0.145..0.155; below e=0.140 lambda<0 (stable non-P4); e=0.135 lambda~0.
Edge in [0.140, 0.145]. NO continuation tracking (fragile) -- independent seeds per e.
Per e: attractor period K<=16 (60k trans) + Benettin lambda.
At last stable P4: build 4-step Jacobian (N x N) -> dominant Floquet pair (|mu|, angle).
Below edge: 200k single-site spectrum -> two strongest separated peaks, CF ratio, lambda.
"""
import json, time, math
import numpy as np
t0 = time.time()
T = lambda s: print("[%6.1f s] %s" % (time.time() - t0, s), flush=True)

N = 60; R = 3.90
def step(x, e):
    fx = R * x * (1.0 - x)
    return (1.0 - e) * fx + 0.5 * e * (np.roll(fx, 1) + np.roll(fx, -1))
def fp(x): return R * (1.0 - 2.0 * x)
def Jv(v, x, e):
    f = fp(x)
    return (1.0 - e) * f * v + 0.5 * e * (np.roll(f, 1) * np.roll(v, 1)
                                           + np.roll(f, -1) * np.roll(v, -1))

def benettin(e, x, win=40000, renorm=20, seed=5):
    v = np.random.default_rng(seed).random(N); v /= np.linalg.norm(v)
    S = 0.0; cnt = 0
    for k in range(win):
        x = step(x, e); v = Jv(v, x, e)
        if (k + 1) % renorm == 0:
            n = np.linalg.norm(v); S += math.log(n + 1e-300); v /= n; cnt += 1
    return x, S / max(cnt, 1)

def attractor_period(x, e, Kmax=16, trans=60000, tol=1e-5):
    for _ in range(trans): x = step(x, e)
    X0 = x.copy(); Xk = X0.copy()
    for K in range(1, Kmax + 1):
        for _ in range(K): Xk = step(Xk, e)
        if float(np.max(np.abs(Xk - X0))) < tol: return x, K
        Xk = X0.copy()
    return x, None

def jacobian_Kstep(x, e, K=4):
    M = np.empty((N, N))
    for i in range(N):
        v = np.zeros(N); v[i] = 1.0
        xx = x.copy()
        for _ in range(K):
            v = Jv(v, xx, e); xx = step(xx, e)
        M[:, i] = v
    return M

def cf_depth(ratio, maxdepth=12, tol=1e-4):
    x = ratio; p, q, pp, qq = 1, 0, 0, 1
    for d in range(1, maxdepth + 1):
        ai = int(x); p, q, pp, qq = ai * p + pp, ai * q + qq, p, q
        if q > 1 and abs(x - p / q) < tol: return p, q, d
        r = x - ai
        if r < 1e-9: break
        x = 1.0 / r
    return p, q, maxdepth

def two_freq(x, e, nsamp=200000):
    sig = np.empty(nsamp)
    for k in range(nsamp): x = step(x, e); sig[k] = x[0]
    sig -= sig.mean()
    spec = np.abs(np.fft.rfft(sig * np.hanning(nsamp)))**2
    freqs = np.fft.rfftfreq(nsamp)
    mask = (freqs >= 0.02) & (freqs <= 0.48)
    fA, sA = freqs[mask], spec[mask]
    order = np.argsort(sA)[::-1]; peaks = []
    for i in order:
        f = fA[i]
        if all(abs(f - pf) > 0.004 for pf in peaks): peaks.append(f)
        if len(peaks) == 2: break
    return sorted(peaks)

EG = [0.1395, 0.1400, 0.1405, 0.1410, 0.1415, 0.1420, 0.1425, 0.1430, 0.1435, 0.1440, 0.1445]
rows = []
for e in EG:
    x = np.random.default_rng(2000 + int(e * 10000)).random(N)
    x, P = attractor_period(x, e)
    x, lam = benettin(e, x)
    rows.append(dict(e=e, P=P, lam=round(lam, 4)))
    T("e=%.4f  P=%-4s lam=%+.4f" % (e, P, lam))
json.dump(rows, open("p4_edge_N60_scan.json", "w"), indent=2)

p4_es = [r['e'] for r in rows if r['P'] == 4]
below = [r for r in rows if r['P'] != 4]
T("P4 found at e=%s" % p4_es)
T("non-P4 below: %s" % [(r['e'], r['P'], round(r['lam'], 4)) for r in below])

# dominant Floquet pair at last stable P4
if p4_es:
    e4 = max(p4_es)
    x = np.random.default_rng(7777).random(N)
    x, P = attractor_period(x, e4)
    M = jacobian_Kstep(x, e4, K=4)
    ev = np.linalg.eigvals(M)
    ev = ev[np.argsort(np.abs(ev))[::-1]]
    top = ev[:4]
    T("e=%.4f (P4): top 4-step multipliers |mu|:" % e4, )
    for m in top:
        T("   |mu|=%.4f  angle=%.1f deg" % (abs(m), math.degrees(math.atan2(m.imag, m.real)) % 360))
    mu_pair = [dict(abs=round(abs(m), 4), angle=round(math.degrees(math.atan2(m.imag, m.real)), 1)) for m in top]
else:
    mu_pair = None

# below edge: torus test at the 2 lowest non-P4 e's
tor = []
for r in below[:2]:
    e = r['e']
    x = np.random.default_rng(3000 + int(e * 10000)).random(N)
    x, _ = benettin(e, x, win=10000)   # just to settle
    peaks = two_freq(x, e)
    if len(peaks) == 2:
        f1, f2 = peaks; ratio = f2 / f1
        p, q, d = cf_depth(ratio)
        T("e=%.4f BELOW edge: f1=%.4f f2=%.4f f2/f1=%.4f CF=%d/%d(depth %d)" % (e, f1, f2, ratio, p, q, d))
        tor.append(dict(e=e, f1=round(f1, 4), f2=round(f2, 4), ratio=round(ratio, 4), cf_depth=d, lam=r['lam']))
    else:
        T("e=%.4f BELOW edge: only %d low-freq peak(s): %s" % (e, len(peaks), peaks))
        tor.append(dict(e=e, peaks=peaks, lam=r['lam']))
json.dump(dict(scan=rows, p4_at=p4_es, floquet_top=mu_pair, below=tor),
          open("p4_edge_N60_result.json", "w"), indent=2)
T("saved p4_edge_N60_result.json")
