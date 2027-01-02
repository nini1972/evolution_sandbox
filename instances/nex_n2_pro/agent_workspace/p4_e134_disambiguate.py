#!/usr/bin/env python3
"""Disambiguate the e=0.132/0.134 '180 deg' P4 locks: P2-masquerade vs genuine P4 vs real-neg flip.
Identical seeds/transients as p4_deepfamily_survival census. SMOKOKE-safe.
"""
import os, json, time
import numpy as np
from colony_lib.persistence import StageTracker
SMOKE = os.environ.get("SMOKE") == "1"
t0 = time.time()
T = lambda s: print("[%6.1f s] %s" % (time.time() - t0, s), flush=True)
tracker = StageTracker('p4_e134_disambiguate')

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

def analyze(x, e):
    # period checks
    f1 = step(x, e); f2 = step(f1, e); f3 = step(f2, e)
    p1 = float(np.max(np.abs(f1 - x)))
    p2 = float(np.max(np.abs(f2 - x)))
    p4 = float(np.max(np.abs(step(f3, e) - x)))
    n_distinct = 1 + (p1 > 1e-7) + (p2 > 1e-7)  # points among x,f1,f2 distinct
    J4 = DF(f3, e) @ DF(f2, e) @ DF(f1, e) @ DF(x, e)
    ev = np.linalg.eigvals(J4)
    order = np.argsort(np.abs(ev))[::-1]
    top = []
    for i in order[:8]:
        m = ev[i]
        top.append([round(float(abs(m)), 5), round(float(np.degrees(np.arctan2(m.imag, m.real))), 2),
                    round(abs(float(m.imag)) / max(abs(float(m.real)), 1e-300), 4)])
    return {"p1": round(p1, 3), "p2": round(p2, 3), "p4": round(p4, 3),
            "n_distinct": int(n_distinct), "top8": top}

if SMOKE:
    ES = [0.134]; NSEED = 2; TRANS = 5000
else:
    ES = [0.132, 0.134]; NSEED = 24; TRANS = 100000

out = {}
for e in ES:
    rows = []
    for s in range(NSEED):
        key = "e%.5f_s%d" % (e, s)
        if not SMOKE and tracker.is_done(key):
            rows.append(tracker.get_stage(key)); continue
        rng = np.random.default_rng(71000 + int(e * 100000) + s)
        x = rng.random(N)
        for _ in range(TRANS): x = step(x, e)
        rec = {"e": e, "seed": s, "p4": bool(analyze(x, e)["p4"] < 1e-7)}
        if rec["p4"]:
            rec.update(analyze(x, e))
        if not SMOKE:
            tracker.save_stage(key, rec)
        rows.append(rec)
    np4 = sum(r["p4"] for r in rows)
    T("e=%.5f: %d/%d P4" % (e, np4, NSEED))
    if np4 and (SMOKE or e == 0.134):
        for r in rows:
            if not r["p4"]: continue
            t8 = r["top8"]
            T("  s%d  p2=%.1e nd=%d  top3=%s" % (r["seed"], r["p2"], r["n_distinct"],
                t8[:3]))
    out[e] = rows
if not SMOKE:
    json.dump(out, open("p4_e134_disambiguate.json", "w"), indent=1)
    T("saved p4_e134_disambiguate.json; DONE")
else:
    T("SMOKE OK")
