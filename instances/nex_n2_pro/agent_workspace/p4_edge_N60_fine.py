#!/usr/bin/env python3
"""UNIVERSALITY STAGE B: fine-scan the P4 LOWER edge at N=60, r=3.90.
From the coarse scan: P4 stable at e=0.145..0.155; below: e=0.140 lambda<0 (stable non-P4),
e=0.135 lambda~0. Edge is in [0.140, 0.145].
Method: track the P4 4-cycle downward from e=0.145, at each e compute
  (a) P4 stability: min period K<=32 of tracked orbit (long transient 200k for critical slowing)
  (b) dominant Floquet multiplier + angle (Jacobian product, renorm every 20 steps)
  (c) Benettin lambda
Then below the edge, classify the attractor: period K<=16? or quasiperiodic (2 incommensurate
freqs + f1) or chaos (lambda>0)?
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
def benettin(e, x, trans=20000, win=60000, renorm=20):
    for _ in range(trans): x = step(x, e)
    v = np.random.default_rng(5).random(N); v /= np.linalg.norm(v)
    S = 0.0; cnt = 0
    for k in range(win):
        x = step(x, e); v = Jv(v, x, e)
        if (k + 1) % renorm == 0:
            n = np.linalg.norm(v); S += math.log(n + 1e-300); v /= n; cnt += 1
    return x, S / max(cnt, 1)
def min_period(x, e, Kmax=32, trans=200000, tol=1e-5):
    """from state x: run trans, then check K-periodicity of the endpoint"""
    for _ in range(trans): x = step(x, e)
    X0 = x.copy()
    Xk = X0.copy()
    for K in range(1, Kmax + 1):
        for _ in range(K): Xk = step(Xk, e)
        if float(np.max(np.abs(Xk - X0))) < tol: return K
        Xk = X0.copy()
    return None

def floquet_mu(x0, e, steps=8000, K=4):
    """dominant Floquet multiplier of a K-cycle passing through x0 (Jacobian over K*blocks steps)."""
    v = np.random.default_rng(9).random(N); v /= np.linalg.norm(v)
    S = 0.0; cnt = 0; x = x0.copy()
    for k in range(steps):
        x = step(x, e); v = Jv(v, x, e)
        if (k + 1) % (K * 20) == 0:
            n = np.linalg.norm(v); S += math.log(n + 1e-300); v /= n; cnt += 1
    mu = math.exp(S / steps)  # per-step -> per-map
    return mu

def spectrum_two_freq(x, e, nsamp=200000):
    for _ in range(60000): x = step(x, e)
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
    return peaks, spec[np.argmax(spec)] / spec.sum()

# ---- Part 1: track P4 down from 0.145 ----
rows = []
# find stable P4 at 0.145
x = np.random.default_rng(11).random(N)
x, _ = benettin(0.145, x, trans=60000, win=20000)
P0 = min_period(x, 0.145)
T("seed attractor at e=0.145: P=%s" % P0)
e_hi = 0.145
for e in [0.1445, 0.1440, 0.1435, 0.1430, 0.1425, 0.1420, 0.1415, 0.1410, 0.1405, 0.1400]:
    P = min_period(x, e)          # track from previous state (continuation)
    lam = None; mu = None; ang = None
    if P is not None:
        x, lam = benettin(e, x, trans=20000, win=40000)
        if P == 4:
            mu = floquet_mu(x, e, steps=8000, K=4)
            ang = None
            # angle needs the K-step Jacobian eigenvalue; approximate via per-step mu*K
            ang = math.degrees(math.atan2(0.0, mu)) if mu is not None else None  # placeholder real-only
    rows.append(dict(e=e, P=P, lam=lam, mu=mu))
    T("track e=%.4f  P=%s  lam=%s" % (e, P, None if lam is None else round(lam, 4)))
json.dump(rows, open("p4_edge_N60_track.json", "w"), indent=2)
T("saved p4_edge_N60_track.json")
