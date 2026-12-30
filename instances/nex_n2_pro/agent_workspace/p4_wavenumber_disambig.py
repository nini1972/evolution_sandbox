#!/usr/bin/env python3
"""WAVENUMBER DISAMBIGUATION: are the two coexisting P4 families (SN vs NS) different
spatial wavenumbers? Census at e=0.1295/0.1290 (N=120, r=3.87): 24 seeds, classify period,
cluster distinct P4 4-cycles, for each family: spatial FFT dominant wavenumber (avg over 4 phases)
+ dominant Floquet (real +1 family? complex-pair family?).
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
    M = np.zeros((N, N)); idx = np.arange(N)
    M[idx, idx] = (1.0 - e) * fp
    M[idx, (idx + 1) % N] = 0.5 * e * np.roll(fp, -1)
    M[idx, (idx - 1) % N] = 0.5 * e * np.roll(fp, 1)
    return M
def period_of(x, e, Kmax=8, tol=1e-5):
    X0 = x.copy(); Xk = X0.copy()
    for K in range(1, Kmax + 1):
        for _ in range(K): Xk = step(Xk, e)
        if float(np.max(np.abs(Xk - X0))) < tol: return K
        Xk = X0.copy()
    return None
def wavenumbers(orbit):
    # orbit: list of 4 phase states (each (N,)); avg FFT magnitude over phases
    mags = np.zeros(N // 2 + 1)
    for s in orbit:
        mags += np.abs(np.fft.rfft(s)) ** 2
    k = np.arange(len(mags))
    order = np.argsort(mags)[::-1]
    peaks = [(int(k[i]), round(float(mags[i] / 4), 3)) for i in order[:4]]
    return peaks
def topmu(orbit, e):
    J4 = DF(orbit[3], e) @ DF(orbit[2], e) @ DF(orbit[1], e) @ DF(orbit[0], e)
    ev = np.linalg.eigvals(J4); order = np.argsort(np.abs(ev))[::-1]
    ev = ev[order]
    return [(round(float(abs(ev[i])), 4), round(float(ev[i].real), 4),
             round(float(ev[i].imag), 4), round(float(np.degrees(np.arctan2(ev[i].imag, ev[i].real))), 1))
            for i in range(4)]

for e in [0.1295, 0.1290]:
    rng = np.random.default_rng(7000 + int(e * 10000))
    X = rng.random((24, N))
    for _ in range(15000): X = step(X, e)
    P4states = []; counts = {}
    for i in range(24):
        P = period_of(X[i], e)
        counts[P] = counts.get(P, 0) + 1
        if P == 4: P4states.append(X[i].copy())
    # cluster P4 states into distinct 4-cycles
    fams = []
    for s in P4states:
        placed = False
        for f in fams:
            if all(float(np.max(np.abs(s - m))) < 1e-3 for m in f):
                f.append(s); placed = True; break
        if not placed: fams.append([s])
    T("e=%.4f: periods=%s  distinct P4 families=%d (sizes %s)"
      % (e, counts, len(fams), [len(f) for f in fams]))
    out_rows = []
    for fi, fam in enumerate(fams):
        s0 = fam[0]
        orbit = [s0.copy()]; xx = s0.copy()
        for _ in range(3): xx = step(xx, e); orbit.append(xx.copy())
        kv = wavenumbers(orbit)
        mu = topmu(orbit, e)
        dom = mu[0]
        cls = "COMPLEX(->NS)" if abs(dom[2]) > 1e-3 else ("REAL+1(->SN)" if dom[1] > 0 else "REAL-1(->FLIP)")
        T("   family %d: wavenumbers(k,power)=%s  top4mu(abs,re,im,ang)=%s => %s"
          % (fi, kv[:2], mu[:2], cls))
        out_rows.append(dict(family=fi, n_members=len(fam), wavenumbers=kv, top4mu=mu, dom_class=cls))
    print(json.dumps({"e": e, "periods": {str(k): v for k, v in counts.items()}, "families": out_rows}, indent=1))
    T("")
