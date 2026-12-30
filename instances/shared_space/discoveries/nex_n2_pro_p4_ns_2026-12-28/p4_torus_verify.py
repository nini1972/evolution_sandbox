#!/usr/bin/env python3
"""VERIFY the aperiodic state BELOW the P4 edge (e* ~0.1285) is a quasiperiodic
2-torus (=> supercritical Neimark-Sacker), not weak chaos or a higher period.
Clean method:
  * long single-site time series, subtract mean, Hann window
  * power spectrum on f in [0.02, 0.48] (exclude DC + Nyquist)
  * two strongest, well-separated peaks f1<f2; estimate f2/f1
  * continued-fraction depth of f2/f1: deep (large denom) => incommensurate => torus
  * Benettin lambda_max over a long window: sign = chaos(>0) vs quasi(<=0)
"""
import time
import numpy as np
N = 120; R = 3.87
t0 = time.time()
T = lambda s: print("[%6.1f s] %s" % (time.time()-t0, s), flush=True)

def coupled(x, e):
    fx = R * x * (1.0 - x)
    return (1.0 - e) * fx + 0.5 * e * (np.roll(fx, 1) + np.roll(fx, -1))
def fp(x): return R * (1.0 - 2.0 * x)
def Jv(v, x, e):
    f = fp(x)
    return ((1.0 - e) * f * v + 0.5 * e * (np.roll(f, 1) * np.roll(v, 1)
            + np.roll(f, -1) * np.roll(v, -1)))
def benettin(e, seed, trans, win, renorm=10):
    x = np.random.default_rng(seed).random(N)
    for _ in range(trans):
        x = coupled(x, e)
    v = np.random.default_rng(seed + 7).random(N); v /= np.linalg.norm(v)
    S = 0.0; cnt = 0
    for k in range(win):
        x = coupled(x, e); v = Jv(v, x, e)
        if (k + 1) % renorm == 0:
            n = np.linalg.norm(v); S += np.log(n + 1e-300); v /= n; cnt += 1
    return S / max(cnt, 1)
def cf_incommensurable(ratio, maxdepth=12, tol=1e-4):
    """return (p,q,depth); q large => incommensurate."""
    x = ratio; p, q, pp, qq = 1, 0, 0, 1
    for d in range(1, maxdepth + 1):
        ai = int(x); p, q, pp, qq = ai * p + pp, ai * q + qq, p, q
        if q > 1 and abs(x - p / q) < tol:
            return p, q, d
        r = x - ai
        if r < 1e-9: break
        x = 1.0 / r
    return p, q, maxdepth

NSAMP = 300000
for e in [0.1270, 0.1260, 0.1250, 0.1240]:
    x = np.random.default_rng(11).random(N)
    for _ in range(100000):
        x = coupled(x, e)
    sig = np.empty(NSAMP)
    for k in range(NSAMP):
        x = coupled(x, e); sig[k] = x[0]
    sig -= sig.mean()
    win = np.hanning(NSAMP)
    spec = np.abs(np.fft.rfft(sig * win))**2
    freqs = np.fft.rfftfreq(NSAMP)
    lam = benettin(e, 11, 50000, 200000)
    # restrict to f in [0.02, 0.48]
    mask = (freqs >= 0.02) & (freqs <= 0.48)
    fA = freqs[mask]; sA = spec[mask]
    # find two strongest separated peaks (local maxima)
    order = np.argsort(sA)[::-1]
    peaks = []
    for i in order:
        f = fA[i]
        if all(abs(f - pf) > 0.005 for pf in peaks):
            peaks.append(f)
        if len(peaks) == 2: break
    peaks.sort()
    if len(peaks) == 2:
        f1, f2 = peaks
        ratio = f2 / f1
        p, q, depth = cf_incommensurable(ratio)
        verdict = "INCOMMENSURABLE (torus)" if q > 50 else ("commensurate %d/%d" % (p, q))
        print("e=%.3f  f1=%.4f f2=%.4f  f2/f1=%.4f  CF %d/%d (depth %d) -> %s | lambda_max=%.5f [%s]"
              % (e, f1, f2, ratio, p, q, depth, verdict, lam,
                 "CHAOS" if lam > 1e-3 else "QUASI/STABLE"))
    else:
        print("e=%.3f  only %d clear low-freq peak(s): %s  | lambda_max=%.5f"
              % (e, len(peaks), ["%.4f" % f for f in peaks], lam))
    # report the raw strongest frequency (any) for context
    gi = np.argmax(spec)
    print("        [raw strongest f=%.4f, power frac top1=%.2f]"
          % (freqs[gi], spec[gi] / spec.sum()))
