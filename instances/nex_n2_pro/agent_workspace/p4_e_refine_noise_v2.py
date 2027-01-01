#!/usr/bin/env python3
"""P4 NS follow-up v2 (N=120, r=3.87) -- fixes v1 crash (zero-freq peak), adds multi-seed census.
(A) Multi-seed edge census: e in {0.12856, 0.12858, 0.12860} x 16 seeds, 80k trans, tol 1e-7:
    P4 found? + dominant |mu| + angle per found P4 => pins branch edge & basin size near e*.
(B) Noise robustness of torus f1=1/4: e in {0.126, 0.127}, sigma in {0,5e-4,1e-3,2e-3}, 3 seeds:
    200k trans + 20k window, ROBUST band-restricted top-3 FFT peaks [0.02,0.48], period-residual
    classification (K=1..8) to catch 'not-on-torus' cases. Guarded divisions.
Output: p4_e_refine_noise.json + console.
"""
import json, time
import numpy as np
t0 = time.time()
T = lambda s: print("[%6.1f s] %s" % (time.time() - t0, s), flush=True)

N = 120; R = 3.87
def step(x, e, noise=None, rng=None):
    fx = R * x * (1.0 - x)
    xn = (1.0 - e) * fx + 0.5 * e * (np.roll(fx, 1) + np.roll(fx, -1))
    if noise is not None and rng is not None and noise > 0:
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
def dommu(orbit, e):
    J4 = DF(orbit[3], e) @ DF(orbit[2], e) @ DF(orbit[1], e) @ DF(orbit[0], e)
    ev = np.linalg.eigvals(J4); order = np.argsort(np.abs(ev))[::-1]
    m = ev[order[0]]
    return round(float(abs(m)), 5), round(float(np.degrees(np.arctan2(m.imag, m.real))), 1)
def top3freqs(sig, fs):
    w = np.hanning(len(sig)); F = np.abs(np.fft.rfft(sig * w))
    fr = np.fft.rfftfreq(len(sig), 1 / fs)
    Fb = np.where((fr > 0.02) & (fr < 0.48), F, -1.0)
    order = np.argsort(Fb)[::-1]; peaks = []
    for i in order:
        if F[i] < F.max() * 1e-3: break
        if any(abs(int(i) - int(j)) <= 2 for j in peaks): continue
        peaks.append(int(i))
        if len(peaks) == 3: break
    return [(round(float(fr[i]), 4), round(float(F[i] / F.max()), 3)) for i in peaks]
def period_res(win, Kmax=8, tol=1e-5):
    # residual of K-shift on last 5000 samples (full-lattice window? here single site)
    s = win[-5000:]
    out = {}
    for K in [1, 2, 4, 8]:
        out[K] = round(float(np.max(np.abs(s[K:] - s[:-K]))), 6)
    return out

# ---------- (A) multi-seed edge census ----------
T("(A) multi-seed census: e in {0.12856,0.12858,0.12860} x 16 seeds (80k trans)")
A = []
for e in [0.12856, 0.12858, 0.12860]:
    found = []
    for s in range(16):
        rng = np.random.default_rng(31000 + int(e * 100000) + s)
        x = rng.random(N)
        for _ in range(80000): x = step(x, e)
        if is_p4(x, e):
            o = [x.copy()]; xx = x.copy()
            for _ in range(3): xx = step(xx, e); o.append(xx.copy())
            a, ang = dommu(o, e)
            found.append({"seed": s, "mu": a, "ang": ang})
    A.append({"e": e, "n_p4": len(found), "found": found})
    T("   e=%.5f: %d/16 P4  mu=[%s]" % (e, len(found), ", ".join("%0.5f@%s" % (f["mu"], f["ang"]) for f in found[:4])))

# ---------- (B) noise robustness of torus f1 ----------
T("(B) torus f1=1/4 under noise: e in {0.126,0.127}, sigma in {0,5e-4,1e-3,2e-3}, 3 seeds")
B = []
for e in [0.126, 0.127]:
    for sigma in [0.0, 5e-4, 1e-3, 2e-3]:
        runs = []
        for s in range(3):
            rng = np.random.default_rng(41000 + int(e * 1000) + s)
            x = rng.random(N)
            srng = np.random.default_rng(42000 + s)
            for _ in range(200000): x = step(x, e, noise=(sigma if sigma > 0 else None), rng=srng)
            win = np.zeros(20000)
            for t in range(20000):
                x = step(x, e, noise=(sigma if sigma > 0 else None), rng=srng)
                win[t] = x[7]
            pk = top3freqs(win, 1.0)
            pr = period_res(win)
            runs.append({"seed": s, "peaks": pk, "period_res": pr})
        B.append({"e": e, "sigma": sigma, "runs": runs})
        T("   e=%.3f sigma=%.0e: " % (e, sigma) + " | ".join(
            "seed%d peaks=%s res4=%s" % (r["seed"], r["peaks"][:2], r["period_res"][4]) for r in runs))

json.dump({"census_A": A, "noise_B": B}, open("p4_e_refine_noise.json", "w"), indent=1)
T("saved p4_e_refine_noise.json; DONE")
