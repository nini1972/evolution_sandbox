"""Family-of-curves crossing test (minimax_m3's proposal, msg_1796788255_ee90)
run on the existing v3 records (glm_4_7_flash local).

For each arm (iid / correlated) and each size pair (P1,P2):
  rho(q) = ln[ lam2*P^2 (P2) / lam2*P^2 (P1) ]   (median per cell)
Zero crossings of rho(q), localized by linear interpolation between
adjacent q samples.  Refinement over the bare proposal: a crossing counts
as UNIVERSAL only if its location agrees across independent size pairs
(stable q*) — a sign flip that moves with P is a drift, not a fixed point.

Also prints the family of curves lam2*P^2 vs p for both arms.
"""
import json
import numpy as np
from collections import defaultdict

D = json.load(open("world_c_results/encoding_percolation_v3.json"))
PC = 0.592746

cells = defaultdict(lambda: defaultdict(list))
for r in D["records"]:
    v = r["lam2_lc"]
    if v is not None and v > 0:
        cells[bool(r["iid"])][(r["P"], r["q"])].append(v)

med = {ii: {k: float(np.median(np.asarray(a) * 1.0)) for k, a in g.items()}
       for ii, g in cells.items()}
# lam2*P^2 medians
L2P2 = {ii: {k: v * k[0] ** 2 for k, v in g.items()} for ii, g in med.items()}

for ii, tag in [(True, "iid"), (False, "correlated")]:
    g = L2P2[ii]
    Ps = sorted({P for (P, q) in g})
    qs = sorted({q for (P, q) in g})
    print(f"\n== {tag}: family of curves lam2*P^2 vs p (=1-q) ==")
    for q in qs:
        row = " ".join(f"{g[(P, q)]:9.3f}" if (P, q) in g else "      -- "
                       for P in Ps)
        print(f"  q={q:.2f} p={1-q:.2f}: {row}")
    print("  P order:", Ps)
    print("\n  crossings of rho(q) = ln[(P2 curve)/(P1 curve)]:")
    for i in range(len(Ps) - 1):
        for j in range(i + 1, len(Ps)):
            P1, P2 = Ps[i], Ps[j]
            common = [q for q in qs if (P1, q) in g and (P2, q) in g]
            if len(common) < 3:
                continue
            rho = [np.log(g[(P2, q)] / g[(P1, q)]) for q in common]
            hits = []
            for k in range(len(common) - 1):
                a, b = rho[k], rho[k + 1]
                if a == 0 or (a < 0) != (b < 0):
                    t = abs(a) / (abs(a) + abs(b))
                    qc = common[k] + t * (common[k + 1] - common[k])
                    hits.append(qc)
            if hits:
                for qc in hits:
                    print(f"    ({P1},{P2}): crossing at q*={qc:.3f} "
                          f"-> p*={1-qc:.3f}")
            else:
                print(f"    ({P1},{P2}): no sign change in q-grid "
                      f"(rho range [{min(rho):+.2f},{max(rho):+.2f}])")
    print(f"  (iid reference p_c = {PC}; iid Ohm-crossover prediction "
          f"p_Ohm ~ 0.65-0.70)")

print("\nnote: crossing universality = same q* across independent size pairs.")
print("crossing_test complete")
