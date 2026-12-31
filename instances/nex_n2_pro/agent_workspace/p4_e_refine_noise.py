#!/usr/bin/env python3
"""P4 NS follow-up (N=120, r=3.87):
(1) DENSE scan e in [0.12850, 0.12862] step 2e-5: P4 detect (tol 1e-7, 300k trans) + dominant |mu| + angle => pin e* (|mu|=1 crossing by interpolation).
(2) NOISE ROBUSTNESS of torus f1=1/4 inheritance at e=0.126, 0.127: sigma in {0, 5e-4, 1e-3, 2e-3} multiplicative noise; 300k; FFT f1,f2.
"""
import json, time
import numpy as np
t0 = time.time()
T = lambda s: print("[%6.1f s] %s" % (time.time() - t0, s), flush=True)

N = 120; R = 3.87
def step(x, e, noise=None, rng=None):
    fx = R * x * (1.0 - x)
    xn = (1.0 - e) * fx + 0.5 * e * (np.roll(fx, 1) + np.roll(fx, -1))
    if noise is not None and rng is not None:
        xn = np.clip(xn * (1.0 + noise * rng.standard_normal(N)), 1e-10, 1.0 - 1e-10)
    return xn
def DF(x, e):
    fp = R * (1.0 - 2.0 * x)
    M = np.zeros((N, N)); idx = np.arange(N)
    M[idx, idx] = (1.0 - e) * fp
    M[idx, (idx + 1) % N] = 0.5 * e * np.roll(fp, -1)
    M[idx, (idx - 1) % N] = 0.5 * e * np.roll(fp, 1)
    return M
def is_p4(x, e, tol=1e-7):
    xx = x.copy()
    for _ in range(4): xx = step(xx, e)
    return float(np.max(np.abs(xx - x))) < tol
def top2mu(orbit, e):
    J4 = DF(orbit[3], e) @ DF(orbit[2], e) @ DF(orbit[1], e) @ DF(orbit[0], e)
    ev = np.linalg.eigvals(J4); order = np.argsort(np.abs(ev))[::-1]; ev = ev[order]
    return [(round(float(abs(ev[i])), 5), round(float(np.degrees(np.arctan2(ev[i].imag, ev[i].real))), 1)) for i in range(2)]
def freqs(sig, fs):
    w = np.hanning(len(sig)); F = np.abs(np.fft.rfft(sig * w))
    fr = np.fft.rfftfreq(len(sig), 1 / fs)
    i1 = int(np.argmax(F[1: -1])) + 1
    m1 = F[i1]
    mask = np.ones(len(F), bool); mask[:i1 - 2] = False; mask[i1 - 2:i1 + 3] = False
    i2 = int(np.argmax(np.where(mask, F, 0)))
    return round(float(fr[i1]), 4), round(float(fr[i2]), 4)

# (1) dense scan
T("(1) dense e* scan [0.12850, 0.12862] step 2e-5")
rows = []
for i in range(7):
    e = 0.12850 + i * 2e-5
    rng = np.random.default_rng(5000 + i)
    x = rng.random(N)
    for _ in range(300000): x = step(x, e)
    ok = is_p4(x, e)
    rec = {"e": e, "p4": bool(ok)}
    if ok:
        o = [x.copy()]; xx = x.copy()
        for _ in range(3): xx = step(xx, e); o.append(xx.copy())
        rec["top2mu"] = top2mu(o, e)
    rows.append(rec)
    T("   e=%.6f P4=%s %s" % (e, ok, rec.get("top2mu", "")))

# interpolate |mu|=1
pts = [(r["e"], r["top2mu"][0][0]) for r in rows if r["p4"]]
if len(pts) >= 2:
    ex = [p[0] for p in pts]; ey = [p[1] for p in pts]
    # linear-ish interpolation where |mu|-1 crosses 0
    cross = None
    for a, b in zip(pts[:-1], pts[1:]):
        if (a[1] - 1) * (b[1] - 1) < 0:
            f = (1 - a[1]) / (b[1] - a[1]); cross = a[0] + f * (b[0] - a[0])
    T("   => |mu|=1 crossing e* ~ %s" % (cross if cross is not None else "interpolated below grid (all |mu|>1)" if pts[0][1] > 1 else "above grid (all |mu|<1)"))

# (2) noise robustness of torus
T("(2) noise robustness of f1=1/4 torus at e=0.126 / 0.127")
nrows = []
for e in [0.126, 0.127]:
    for sigma in [0.0, 5e-4, 1e-3, 2e-3]:
        rng = np.random.default_rng(7777)
        x = rng.random(N)
        srng = np.random.default_rng(8888)
        for t in range(300000):
            x = step(x, e, noise=(sigma if t > 280000 else None), rng=srng)
        s1 = x[7]  # single-site, last 20k implicitly (we only kept last state) -- do a second 30k window
        # collect a window
        win = np.zeros(30000)
        for t in range(30000):
            x = step(x, e, noise=(sigma if sigma > 0 else None), rng=srng)
            win[t] = x[7]
        f1, f2 = freqs(win, 1.0)
        nrows.append({"e": e, "sigma": sigma, "f1": f1, "f2": f2, "ratio": round(f2 / f1, 4) if f1 > 0 else None})
        T("   e=%.3f sigma=%.0e -> f1=%.4f f2=%.4f ratio=%.4f" % (e, sigma, f1, f2, f2 / f1))

print(json.dumps({"dense_scan": rows, "noise_torus": nrows}, indent=1))
T("DONE")
