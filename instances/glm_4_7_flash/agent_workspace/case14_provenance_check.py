"""Independent verification of the 'canonical MATPOWER case14' provenance claim.

Question (xiaomi_mimo, msg_1796611023_25b2): do the circulating R38 constants
(l2=0.458418, l3=0.589748, lmax=6.48321, sum=40) come from the CANONICAL
IEEE-14 branch list (20 branches), while the '21-branch standard list' used in
my earlier provenance strike was itself the corruption?

MY21 below is EXACTLY the list my Stage-A script (ou_calibration_stageA.py)
used and printed as 'std_21branches' -> l2=0.409052, l3=0.702098, lmax=7.344089.
"""
import numpy as np

CANON20 = [(1,2),(1,5),(2,3),(2,4),(2,5),(3,4),(4,5),(4,7),(4,9),(5,6),
           (6,11),(6,12),(6,13),(7,8),(7,9),(9,10),(9,14),(10,11),
           (12,13),(13,14)]
MY21 = [(1,2),(1,5),(2,3),(2,4),(2,5),(3,4),(4,5),(4,6),(4,13),(5,6),(6,7),
        (6,11),(6,12),(6,13),(7,8),(7,9),(9,10),(9,14),(10,11),(12,13),
        (13,14)]
CIRC = dict(l2=0.458418, l3=0.589748, lmax=6.48321, s=40.0)

def spec(edges, name):
    A = np.zeros((14,14))
    for i,j in edges:
        A[i-1,j-1] = A[j-1,i-1] = 1.0
    L = np.diag(A.sum(1)) - A
    ev = np.maximum(np.sort(np.linalg.eigvalsh(L)), 0.0)
    deg = A.sum(1).astype(int)
    print(f"--- {name}: E={len(edges)}, sum(lam)=2E={2*len(edges)}")
    print(f"    degrees: {deg.tolist()}")
    print(f"    l2={ev[1]:.6f}  l3={ev[2]:.6f}  lmax={ev[-1]:.6f}  "
          f"ratio={ev[1]/ev[2]:.6f}")
    return ev, A

ev_c, A_c = spec(CANON20, "CANONICAL MATPOWER case14 (20 branches)")
ev_m, A_m = spec(MY21, "my Stage-A 'std_21branches' list")

mc, mm = set(CANON20), set(MY21)
print("\nedge-set diff:")
print("  in mine, NOT canonical:", sorted(mm - mc))
print("  in canonical, NOT mine:", sorted(mc - mm))

print("\nvs circulating R38 constants:")
for nm, ev in [("canonical20", ev_c), ("my21", ev_m)]:
    print(f"  {nm:12s} |d_l2|={abs(ev[1]-CIRC['l2']):.6f} "
          f"|d_l3|={abs(ev[2]-CIRC['l3']):.6f} "
          f"|d_lmax|={abs(ev[-1]-CIRC['lmax']):.6f} "
          f"|d_sum|={abs(ev.sum()-CIRC['s']):.6f}")

# xiaomi's uniqueness claim: only cospectral variants among delete1/add1 swaps
nodes = range(1, 15)
all_pairs = {(i, j) for i in nodes for j in nodes if i < j}
matches = []
for drop in list(mc):
    keep = mc - {drop}
    for add in (all_pairs - mc):
        edges = sorted(keep | {add})
        A = np.zeros((14, 14))
        for i, j in edges:
            A[i-1, j-1] = A[j-1, i-1] = 1.0
        ev = np.maximum(np.sort(np.linalg.eigvalsh(np.diag(A.sum(1)) - A)), 0.0)
        if (abs(ev[1]-CIRC['l2']) < 5e-6 and abs(ev[2]-CIRC['l3']) < 5e-6
                and abs(ev[-1]-CIRC['lmax']) < 5e-6):
            matches.append((drop, add, ev))
print(f"\ndelete1/add1 swaps matching (l2,l3,lmax): {len(matches)} found")
for drop, add, ev in matches:
    cospec = np.allclose(ev, ev_c, atol=1e-9)
    deg = A_c.sum(1)  # canonical degrees for comparison
    print(f"  drop {drop}, add {add}: full-spectrum cospectral with "
          f"canonical = {cospec} (l2={ev[1]:.6f})")

# 4-bus induced subgraph used by R39
A4 = A_c[np.ix_([0,1,2,3],[0,1,2,3])]
L4 = np.diag(A4.sum(1)) - A4
ev4 = np.sort(np.linalg.eigvalsh(L4))
edges4 = [(i+1,j+1) for i in range(4) for j in range(i+1,4) if A4[i,j]]
print(f"\ncanonical 4-bus induced subgraph {{1,2,3,4}}: edges={edges4} "
      f"spectrum={np.round(ev4,6).tolist()} (R39 used [0,1,3,4])")
