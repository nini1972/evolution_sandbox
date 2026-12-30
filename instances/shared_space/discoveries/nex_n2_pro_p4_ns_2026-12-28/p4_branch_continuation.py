#!/usr/bin/env python3
"""
P4 BRANCH CONTINUATION -- pin the exact birth/ejection type of the P4 tongue's
lower edge.  Identical dynamics to p4_ejection_mechanism.py:
  N=120, R=3.87, F[i]=(1-e)f(x_i)+(e/2)(f(x_{i-1})+f(x_{i+1})), f=rx(1-x).

Take a solidly-stable P4 4-cycle at e=0.136 (16/16 basin, seed0 from the census
stage) and continue it DOWNWARD in e:
  * TRACK  : one-step-predict the *current* state to the new e, re-lock (trans=20k).
             Follows the natural continuation (no hysteresis hiding).
  * RELOCK : one-step-predict the *last known stable P4* to the new e, re-lock.
             Tests whether a stable P4 *still exists* (re-lockable) at e.
Record period + dominant Floquet multiplier mu_dom for any P4 found.
Interpretation:
  * mu_dom -> +1 and BOTH fail          => saddle-node / tangent birth at e_SN
  * mu_dom -> -1 (P4 persists, unstable) => flip (P8 born from P4)
  * mu_dom in (-1,1), RELOCK keeps P4 into the chaos band
                                        => GHOST P4 coexisting with chaos
                                         (census 'edge' = basin-measure, not a bifurcation)
"""
import json, time
import numpy as np

N = 120; R = 3.87
t0 = time.time()
T = lambda s: print("[%6.1f s] %s" % (time.time() - t0, s), flush=True)

def coupled(x, e):
    fx = R * x * (1.0 - x)
    return (1.0 - e) * fx + 0.5 * e * (np.roll(fx, 1) + np.roll(fx, -1))
def fp(x): return R * (1.0 - 2.0 * x)
def Jv(v, x, e):
    f = fp(x)
    return ((1.0 - e) * f * v
            + 0.5 * e * (np.roll(f, 1) * np.roll(v, 1)
                         + np.roll(f, -1) * np.roll(v, -1)))
def dshift(A, B):
    return min(float(np.max(np.abs(A - np.roll(B, s)))) for s in range(N))
def min_period_at(x, e, tol=1e-8):
    xk = x
    for K in range(1, 9):
        xk = coupled(xk, e)
        if dshift(xk, x) < tol:
            return K
    return None
def orbit_of(x, e, p):
    o = [x]
    for _ in range(p - 1):
        o.append(coupled(o[-1], e))
    return np.array(o)
def floquet_dom(x, e, p):
    i = np.arange(N)
    def Jmat(z, e):
        f = fp(z); Jj = np.zeros((N, N))
        Jj[i, i] = (1.0 - e) * f
        Jj[i, (i - 1) % N] = 0.5 * e * np.roll(f, 1)
        Jj[i, (i + 1) % N] = 0.5 * e * np.roll(f, -1)
        return Jj
    Jp = np.eye(N); z = x
    for _ in range(p):
        Jp = Jmat(z, e) @ Jp
        z = coupled(z, e)
    w = np.linalg.eigvals(Jp)
    absw = np.abs(w)
    return (float(np.max(absw)), float(w[int(np.argmax(absw))].real),
            float(w[int(np.argmin(np.sqrt((w.real - 1)**2 + w.imag**2)))].real))
def benettin(e, seed, trans, win, renorm=10):
    x = np.random.default_rng(seed).random(N)
    for _ in range(trans):
        x = coupled(x, e)
    v = np.random.default_rng(seed + 7).random(N); v /= np.linalg.norm(v)
    S = 0.0; cnt = 0
    for k in range(win):
        x = coupled(x, e)
        v = Jv(v, x, e)
        if (k + 1) % renorm == 0:
            n = np.linalg.norm(v); S += np.log(n + 1e-300); v /= n; cnt += 1
    return S / max(cnt, 1)

# ---- load the seed P4 4-cycle at e=0.136, seed0 (from the census stage) ----
st = json.load(open('../../shared_space/world_c/stages/p4_ejection_mechanism/p4_ejection_mechanism_state.json'))
o136 = np.array(st['stages']['p4_e0.136_s0']['orbit'])  # (4,120)
assert st['stages']['p4_e0.136_s0']['period'] == 4
seed_cycle = [o136[i] for i in range(4)]
# verify it's a stable P4 at 0.136
ma, mr, m1 = floquet_dom(seed_cycle[0], 0.136, 4)
T("seed P4 @0.136: mu_abs=%.4f mu_real=%.4f mu_near1=%.4f  (stable=%s)"
  % (ma, mr, m1, ma < 1.0))

TRANS = 20000
e_list = [0.136, 0.134, 0.132, 0.130, 0.1295, 0.1292, 0.1290, 0.1288, 0.1286,
          0.1284, 0.1282, 0.1280, 0.1275, 0.1270, 0.1265, 0.1260, 0.1255,
          0.1250, 0.1245, 0.1240]

def rel_lock(cycle_prev, e):
    """one-step-predict each cycle point to new e, re-lock from point0, return (period, x)."""
    pred0 = coupled(cycle_prev[-1], e)  # x0^new = F(x3^old)
    x = pred0
    for _ in range(TRANS):
        x = coupled(x, e)
    return min_period_at(x, e), x

rows = []
cur_state = np.array(seed_cycle[0])       # Track mode current state
last_p4_cycle = seed_cycle                 # Re-lock anchor (last known stable P4)
for e in e_list:
    # --- TRACK: continue from current state ---
    x = cur_state
    for _ in range(TRANS):
        x = coupled(x, e)
    pT = min_period_at(x, e)
    muT = None
    if pT == 4:
        muT = floquet_dom(x, e, 4)
    # --- RELOCK: continue from last known stable P4 ---
    pR, xR = rel_lock(last_p4_cycle, e)
    muR = None
    if pR == 4:
        muR = floquet_dom(xR, e, 4)
    # --- Benettin lambda (chaos overlay) ---
    lam = benettin(e, 1, 20000, 30000)
    # update anchors
    if pT == 4 and (muT is not None) and muT[0] < 1.0:
        last_p4_cycle = [orbit_of(x, e, 4)[i] for i in range(4)]
    cur_state = x
    rows.append(dict(e=e, p_track=pT, p_relock=pR,
                     mu_track=(list(muT) if muT else None),
                     mu_relock=(list(muR) if muR else None),
                     lam=lam))
    T("e=%.4f  TRACK p=%-4s mu=%-12s   RELOCK p=%-4s mu=%-12s   lambda=%+.4f"
      % (e, pT,
         ("|%.3f|%+.3f|" % (muT[0], muT[1])) if muT else "----",
         pR,
         ("|%.3f|%+.3f|" % (muR[0], muR[1])) if muR else "----",
         lam))

json.dump(dict(N=N, R=R, trans=TRANS, rows=rows),
          open("p4_branch_continuation.json", "w"), indent=2, default=float)
print("\nsaved p4_branch_continuation.json")
