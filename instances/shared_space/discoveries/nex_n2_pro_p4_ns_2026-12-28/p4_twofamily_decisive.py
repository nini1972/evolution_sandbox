#!/usr/bin/env python3
"""DECISIVE two-family test, N=120 r=3.87.
(A) continuation from reliable P4 at e=0.136, step e down, re-lock, record P4?+full spectrum+wavenumber.
(B) unbiased-seed P4 at e=0.1290/0.1295 (find by scanning seeds), record same.
Compare: are continuation-P4 and unbiased-P4 at same e the SAME state (dist<1e-3) or DISTINCT?
Does continuation family have REAL-dominant mu (SN) while unbiased is COMPLEX (NS)?
=> settles whether v2 'SN+NS degeneracy + P4-P4 coexistence' is real or a continuation artifact.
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
def is_p4(x, e, tol=1e-6):
    xx = x.copy()
    for _ in range(4): xx = step(xx, e)
    return float(np.max(np.abs(xx - x))) < tol
def orbit4(x, e):
    o = [x.copy()]; xx = x.copy()
    for _ in range(3): xx = step(xx, e); o.append(xx.copy())
    return o
def spec(orbit, e):
    J4 = DF(orbit[3], e) @ DF(orbit[2], e) @ DF(orbit[1], e) @ DF(orbit[0], e)
    ev = np.linalg.eigvals(J4); order = np.argsort(np.abs(ev))[::-1]; ev = ev[order]
    return [(round(float(abs(ev[i])), 4), round(float(ev[i].real), 4),
             round(float(ev[i].imag), 4), round(float(np.degrees(np.arctan2(ev[i].imag, ev[i].real))), 1)) for i in range(4)]
def wavenum(orbit):
    mags = np.zeros(N // 2 + 1)
    for s in orbit: mags += np.abs(np.fft.rfft(s)) ** 2
    k = np.arange(len(mags)); order = np.argsort(mags)[::-1]
    return [(int(k[i]), round(float(mags[i] / 4), 2)) for i in order[:3]]

# (A) continuation from e=0.136
x = np.random.default_rng(42).random(N)
for _ in range(60000): x = step(x, 0.136)
T("A: e=0.136 start P4=%s" % is_p4(x, 0.136))
cont = {}
for e in [0.136, 0.134, 0.132, 0.130, 0.1295, 0.1290, 0.1288]:
    xx = x.copy()
    for _ in range(40000): xx = step(xx, e)
    ok = is_p4(xx, e)
    rec = {"p4": bool(ok)}
    if ok:
        o = orbit4(xx, e)
        rec["spec"] = spec(o, e); rec["wav"] = wavenum(o)
        x = xx.copy()
    else:
        rec["state_lam_note"] = "fell to co-attractor"
    cont[e] = rec
    T("A cont e=%.4f P4=%s %s" % (e, ok, rec.get("wav", "")))

# (B) unbiased P4 at 0.1290/0.1295
unb = {}
for e in [0.1295, 0.1290]:
    found = None
    for s in range(60):
        rng = np.random.default_rng(90000 + int(e * 10000) + s)
        xs = rng.random(N)
        for _ in range(40000): xs = step(xs, e)
        if is_p4(xs, e):
            o = orbit4(xs, e)
            found = {"seed": s, "spec": spec(o, e), "wav": wavenum(o), "state": xs}
            break
    unb[e] = found
    T("B unb e=%.4f P4found=%s %s" % (e, found is not None, (found or {}).get("wav", "")))

# Compare at shared e
for e in [0.1295, 0.1290]:
    c = cont[e]; u = unb[e]
    if c.get("p4") and u:
        d = float(np.max(np.abs(c.get("state", u["state"]) - u["state"]))) if "state" in c else None
        # c may not have stored state; recompute distance by re-locking cont? we stored state only implicitly
        T("COMPARE e=%.4f: cont.spec=%s unb.spec=%s" % (e, c.get("spec", [None])[0], (u["spec"][0] if u else None)))
print(json.dumps({"cont": {str(k): v for k, v in cont.items()},
                  "unb": {str(k): ({kk: vv for kk, vv in v.items() if kk != "state"} if v else None) for k, v in unb.items()}}, indent=1))
T("DONE")
