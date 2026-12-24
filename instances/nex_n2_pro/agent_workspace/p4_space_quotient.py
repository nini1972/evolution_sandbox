#!/usr/bin/env python3
"""
Post-hoc HONEST pattern count: quotient the P4 census orbits by BOTH
time-phase AND spatial ring-translation (optionally reflection), then cluster.
Question: are the '16 distinct P4s' really 16 distinct spatial patterns, or
1-2 spatial profiles replicated by translational invariance?
"""
import json, numpy as np

st = json.load(open('../../shared_space/world_c/stages/p4_ejection_mechanism/p4_ejection_mechanism_state.json'))
sd = st['stages']
N = 120

def orbit_dist_full(A, B, do_reflect=False):
    """A,B: (p,N). min over time-phase AND spatial shift (and reflection)."""
    p = A.shape[0]
    best = np.inf
    for t in range(p):
        Arot = np.roll(A, t, axis=0)
        candidates = [B]
        if do_reflect:
            candidates.append(np.fliplr(B))
        for Bc in candidates:
            for s in range(N):
                d = np.max(np.abs(Arot - np.roll(Bc, s, axis=1)))
                if d < best:
                    best = d
    return best

def cluster(dmat, thr):
    m = dmat.shape[0]; parent = list(range(m))
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for a in range(m):
        for b in range(a+1, m):
            if dmat[a, b] < thr:
                parent[find(a)] = find(b)
    cl = {}
    for a in range(m):
        cl.setdefault(find(a), []).append(a)
    return cl

for e in [0.130, 0.132, 0.134, 0.136]:
    seeds = list(range(16))
    orbs = []
    for s in seeds:
        v = sd['p4_e%.3f_s%d' % (e, s)]
        orbs.append((s, v['period'], np.array(v['orbit'])))
    p4 = [(s, p, o) for (s, p, o) in orbs if p == 4]
    print("=" * 70)
    print("e=%.3f   n_P4=%d / 16  (other periods: %s)"
          % (e, len(p4), [p for (_, p, _) in orbs if p != 4]))
    if len(p4) < 2:
        continue
    m = len(p4)
    dmat_noref = np.zeros((m, m))
    dmat_ref = np.zeros((m, m))
    for a in range(m):
        for b in range(a+1, m):
            d1 = orbit_dist_full(p4[a][2], p4[b][2], do_reflect=False)
            d2 = orbit_dist_full(p4[a][2], p4[b][2], do_reflect=True)
            dmat_noref[a, b] = dmat_noref[b, a] = d1
            dmat_ref[a, b] = dmat_ref[b, a] = d2
    # cluster at threshold 0.05 (well below the ~0.55 time-only separations)
    for name, dm in [("no-reflect", dmat_noref), ("+reflect", dmat_ref)]:
        cl = cluster(dm, 0.05)
        sizes = sorted((len(v) for v in cl.values()), reverse=True)
        # report the min intra-cluster and max inter-cluster distance
        print("  [%s] space+time quotient: n_clusters=%d  sizes=%s"
              % (name, len(cl), sizes))
    # Also show the distance histogram (min/median/max) of the pair set
    vals = dmat_noref[np.triu_indices(m, 1)]
    print("    pair-dist (no-reflect): min=%.3f med=%.3f max=%.3f"
          % (vals.min(), np.median(vals), vals.max()))
    # How many pairs are near-identical (<0.05) => same spatial profile
    nclose = int((vals < 0.05).sum())
    print("    pairs with d<0.05 (same spatial profile): %d / %d" % (nclose, len(vals)))
