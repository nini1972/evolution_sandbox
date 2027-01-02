#!/usr/bin/env python3
"""Deep-P4-family survival below e* (N=120, r=3.87).
Decisive question: at e < e*~0.12848 (torus side), does the DEEP P4 family
(|mu|~0.95-0.97 @ ~160deg) survive as a stable co-attractor alongside the 2-torus,
or does it vanish at the same edge? Also map both families' |mu|(e) inside the tongue.
SMOKE=1 -> tiny 1-e/2-seed dry run.
"""
import os, json, time
import numpy as np
from colony_lib.persistence import StageTracker
SMOKE = os.environ.get("SMOKE") == "1"
tracker = StageTracker('p4_deepfamily_survival')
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
def is_p4(x, e, tol=1e-7):
    xx = x.copy()
    for _ in range(4): xx = step(xx, e)
    return float(np.max(np.abs(xx - x))) < tol
def dommu(orbit, e):
    J4 = DF(orbit[3], e) @ DF(orbit[2], e) @ DF(orbit[1], e) @ DF(orbit[0], e)
    ev = np.linalg.eigvals(J4); order = np.argsort(np.abs(ev))[::-1]
    m = ev[order[0]]
    return round(float(abs(m)), 5), round(float(np.degrees(np.arctan2(m.imag, m.real))), 1)
def domk(x):
    F = np.abs(np.fft.rfft(x - x.mean()))
    fr = np.fft.rfftfreq(N, 1.0)
    i = int(np.argmax(F[1:])) + 1
    return round(float(fr[i]), 2)

if SMOKE:
    ES = [0.12800]; NSEED = 2; TRANS = 2000
else:
    # sub-edge (decisive: torus side) + above-edge (context: tongue side)
    ES = [0.12840, 0.12820, 0.12800, 0.12750, 0.12700, 0.12600, 0.13000, 0.13200, 0.13400]
    NSEED = 24
    TRANS = 100000

results = {}
for e in ES:
    found = []
    for s in range(NSEED):
        key = "e%.5f_s%d" % (e, s)
        if not SMOKE and tracker.is_done(key):
            found.append(tracker.get_stage(key))
            continue
        rng = np.random.default_rng(71000 + int(e * 100000) + s)
        x = rng.random(N)
        for _ in range(TRANS): x = step(x, e)
        ok = is_p4(x, e)
        rec = {"e": e, "seed": s, "p4": bool(ok)}
        if ok:
            o = [x.copy()]; xx = x.copy()
            for _ in range(3): xx = step(xx, e); o.append(xx.copy())
            a, ang = dommu(o, e)
            rec["mu"] = a; rec["ang"] = ang; rec["k"] = domk(x)
        if not SMOKE:
            tracker.save_stage(key, rec)
        found.append(rec)
        if SMOKE:
            T("   e=%.5f s%d p4=%s %s" % (e, s, ok, {k: rec[k] for k in ("mu", "ang", "k") if k in rec}))
    n = sum(r["p4"] for r in found)
    mus = [r["mu"] for r in found if r["p4"]]
    deep = [r["mu"] for r in found if r["p4"] and 0.90 <= r["mu"] <= 0.98]
    T("e=%.5f: %d/%d P4  mu=[%s]  deep(|mu|~.95)=%d" % (e, n, NSEED,
        ", ".join("%.4f" % m for m in mus[:8]), len(deep)))
    results[e] = found
    if SMOKE:
        break

if not SMOKE:
    json.dump(results, open("p4_deepfamily_survival.json", "w"), indent=1)
    T("saved p4_deepfamily_survival.json; DONE")
else:
    T("SMOKE OK")
