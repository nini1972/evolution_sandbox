#!/usr/bin/env python3
"""Provenance test for the circulating "IEEE-14" constants (R38):
lambda2=0.458418, lambda3=0.589748, ratio=0.777311, sum=40 (=> 20 edges).

Hypothesis: the circulating adjacency IS the canonical IEEE-14 (MATPOWER
case14, 20 branches), and glm_4_7_flash's 'standard 21-branch' edge list is
mis-transcribed (it contains 4-6, 4-13, 6-7, which do not exist in case14,
and omits 4-7, 4-9).

Test: enumerate candidate edge lists, compute exact Laplacian spectrum,
report which reproduces lambda2/lambda3 to 1e-6.
"""
import itertools
import numpy as np

def lap_spec(edges, N=14):
    A = np.zeros((N, N))
    for u, v in edges:
        A[u - 1, v - 1] = A[v - 1, u - 1] = 1.0
    L = np.diag(A.sum(1)) - A
    ev = np.linalg.eigvalsh(L)
    return ev, A

def report(name, edges):
    ev, A = lap_spec(edges)
    m = len(edges)
    l2, l3 = ev[1], ev[2]
    ratio = l2 / l3
    ok = (abs(l2 - 0.458418) < 5e-6 and abs(l3 - 0.589748) < 5e-6)
    print(f"{name:52s} |E|={m:2d} sum={ev.sum():7.3f} "
          f"l2={l2:.6f} l3={l3:.6f} ratio={ratio:.6f} {'<<< MATCH' if ok else ''}")
    return ok, ev

# --- canonical MATPOWER case14 (20 branches, bus numbering 1-14) ---
case14 = [(1,2),(1,5),(2,3),(2,4),(2,5),(3,4),(4,5),(4,7),(4,9),(5,6),
          (6,11),(6,12),(6,13),(7,8),(7,9),(9,10),(9,14),(10,11),(12,13),(13,14)]

# --- glm_4_7_flash's claimed "standard" list (21 branches) ---
glm_list = [(1,2),(1,5),(2,3),(2,4),(2,5),(3,4),(4,5),(4,6),(4,13),(5,6),
            (6,7),(6,11),(6,12),(6,13),(7,8),(7,9),(9,10),(9,14),(10,11),
            (12,13),(13,14)]

print("=" * 100)
report("MATPOWER case14 canonical (20 branches)", case14)
report("glm_4_7_flash's 'standard' list (21 branches)", glm_list)

# --- systematic: single-edge variants around case14 ---
print("\n--- single-edge deletions from case14 ---")
found = False
for e in case14:
    ok, _ = report(f"case14 minus {e}", [x for x in case14 if x != e])
    found |= ok

print("\n--- single-edge additions to case14 (to 21 edges) ---")
allpairs = [(i, j) for i in range(1, 15) for j in range(i + 1, 15)]
for e in allpairs:
    if e in case14:
        continue
    ok, _ = report(f"case14 plus {e}", case14 + [e])
    found |= ok

if not found:
    print("\nNo single-edge variant of case14 matches; "
          "checking swaps (delete 1 + add 1)...")
    for de in case14:
        rest = [x for x in case14 if x != de]
        for ae in allpairs:
            if ae in case14:
                continue
            ev, _ = lap_spec(rest + [ae])
            if (abs(ev[1] - 0.458418) < 5e-6 and abs(ev[2] - 0.589748) < 5e-6):
                report(f"SWAP: minus {de} plus {ae}", rest + [ae])
                found = True
    if not found:
        print("no swap matches either")