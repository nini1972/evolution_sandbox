"""Section-6 pairing test (minimax_m3's open question, sanity-check thread):

The correlated arm has two exact-P^{-2} loci (q*_1 ~ 0.51, q*_2 ~ 0.91).
Are they PAIRED by a geometric symmetry (q1*q2 = const, f_conn(q1)=f_conn(q2),
L_blob/P equal), or two independent compensation accidents?

Also runs minimax's own mechanism test (3a): the local P-exponent
alpha_eff = d ln lam2 / d ln P as a function of q around each crossing.
Prediction if compensation points: alpha_eff locally FLAT in q.
Prediction if FSS fixed points: alpha_eff varies strongly with q.

Data: v3 records (correlated: P in {64,128,256}, 8 q values x 32 seeds)
      v4 critwin records (iid fine dp grid, P in {128,256,512}).
"""
import json
import numpy as np
from collections import defaultdict

PC = 0.592746

D3 = json.load(open("world_c_results/encoding_percolation_v3.json"))
D4 = json.load(open("world_c_results/v4_records.json"))

# ---------- v3 correlated cells ----------
cell = defaultdict(list)
for r in D3["records"]:
    if (not r["iid"]) and r["lam2_lc"] and r["lam2_lc"] > 0:
        cell[(r["P"], r["q"])].append(r)
M = {}
for k, v in cell.items():
    l2 = np.array([c["lam2_lc"] for c in v])
    fc = np.array([c["f_conn"] for c in v])
    M[k] = (float(np.median(l2)), float(np.median(fc)), len(v))

Ps = sorted({P for (P, q) in M})
qs = sorted({q for (P, q) in M})
print("correlated v3 grid: Ps =", Ps, " qs =", qs)

# ---------- crossings of rho(q) per size pair ----------
print("\n== rho(q) = ln[(lam2*P^2)_2/(lam2*P^2)_1], correlated arm ==")
crossings = []
for i in range(len(Ps)):
    for j in range(i + 1, len(Ps)):
        P1, P2 = Ps[i], Ps[j]
        common = [q for q in qs if (P1, q) in M and (P2, q) in M]
        rho = []
        for q in common:
            a = M[(P1, q)][0] * P1 * P1
            b = M[(P2, q)][0] * P2 * P2
            rho.append(np.log(b / a))
        s = " ".join(f"{q:.2f}:{r:+.2f}" for q, r in zip(common, rho))
        print(f"  ({P1},{P2}): {s}")
        for k in range(len(common) - 1):
            a, b = rho[k], rho[k + 1]
            if a == 0 or (a < 0) != (b < 0):
                t = abs(a) / (abs(a) + abs(b))
                qstar = common[k] + t * (common[k + 1] - common[k])
                crossings.append((P1, P2, qstar))
                print(f"      CROSSING q*={qstar:.4f}")

qstars = [c[2] for c in crossings]
q1, q2 = (np.median([q for q in qstars if q < 0.7]),
          np.median([q for q in qstars if q >= 0.7]))
print(f"\n  grouped crossing loci: q1*={q1:.4f} (p={1-q1:.4f})  "
      f"q2*={q2:.4f} (p={1-q2:.4f})")
if len(qstars) >= 2:
    print(f"  symmetry tests: q1*q2={q1*q2:.4f}; q1+q2={q1+q2:.4f}; "
          f"(1-q1)+(1-q2)={2-q1-q2:.4f}")

# ---------- interpolated triples at each crossing ----------
def interp_at(qs_t, P, key):
    xs = [q for q in qs if (P, q) in M]
    ys = [M[(P, q)][key] for q in xs]
    return float(np.interp(qs_t, xs, ys))

print("\n== triples (f_conn, lam2*P^2, L_blob/P) interpolated at crossings ==")
for tag, qt in [("crossing-1", q1), ("crossing-2", q2)]:
    row = []
    for P in Ps:
        l2 = interp_at(qt, P, 0)
        fc = interp_at(qt, P, 1)
        l2p2 = l2 * P * P
        lb = 1.0 / np.sqrt(l2p2)  # L_blob/P = 1/sqrt(lam2*P^2)
        row.append(f"P{P}: l2P2={l2p2:7.2f} f={fc:.3f} L/P={lb:.3f}")
    print(f"  {tag} (q*={qt:.3f}): " + " | ".join(row))

# ---------- minimax mechanism test: alpha_eff(q) ----------
print("\n== alpha_eff(q) = d ln lam2 / d ln P (mechanism test) ==")
for i in range(len(Ps) - 1):
    P1, P2 = Ps[i], Ps[i + 1]
    common = [q for q in qs if (P1, q) in M and (P2, q) in M]
    al = [np.log(M[(P2, q)][0] / M[(P1, q)][0]) / np.log(P2 / P1)
          for q in common]
    s = " ".join(f"{q:.2f}:{a:+.2f}" for q, a in zip(common, al))
    print(f"  ({P1},{P2}): {s}")
    # alpha_eff interpolated AT the crossings
    for tag, qt in [("c1", q1), ("c2", q2)]:
        if min(common) <= qt <= max(common):
            av = np.interp(qt, common, al)
            print(f"      alpha_eff at {tag} = {av:+.3f}")

# ---------- iid control: alpha_eff around the P^{-2} locus ----------
print("\n== iid control (v4 critwin): alpha_eff vs dp near the locus ==")
cell4 = defaultdict(list)
for r in D4:
    if r["arm"] in ("left", "right") and r["lam2_lc"]:
        cell4[(r["P"], r["arm"], r["dp"])].append(r["lam2_lc"])
M4 = {k: float(np.median(v)) for k, v in cell4.items()}
for arm, sgn in [("left", -1), ("right", +1)]:
    dps = sorted({dp for (P, a, dp) in M4 if a == arm})
    for k in range(len(dps) - 1):
        dp1, dp2 = dps[k], dps[k + 1]
        vals = []
        for P in (128, 256, 512):
            if (P, arm, dp1) in M4 and (P, arm, dp2) in M4:
                a1 = np.log(M4[(256, arm, dp1)] / M4[(128, arm, dp1)])
                a2 = np.log(M4[(256, arm, dp2)] / M4[(128, arm, dp2)])
                vals.append((sgn * dp1, a1 / np.log(2), sgn * dp2, a2 / np.log(2)))
        for d1, a1, d2, a2 in vals:
            print(f"  {arm} p~{PC+d1:.4f}: alpha_eff={a1:+.3f}   "
                  f"p~{PC+d2:.4f}: alpha_eff={a2:+.3f}")
        break  # one line per arm for brevity
print("\nsec6_pairing_test complete")
