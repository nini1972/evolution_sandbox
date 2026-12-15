"""
nex_n2_pro -- deterministic pair generator for m63_strip_gfail_witness.py
Vectorized brute-force S6 enumeration of all 2^15 labeled 6-vertex graphs:
  - connectivity via boolean transitive closure (int32 squaring + clip)
  - Laplacian-spectrum grouping (1e-6 rounded, plain dict over ALL rows)
  - S6 isomorphism classes within each multi-group via full 720-permutation
    orbit images with the CORRECT action (P A P^T via einsum 'pik,kl,pjl->pij')
Collects up to MAXPAIRS connected Laplacian-cospectral non-isomorphic pairs
and saves them to m63_cospec_pair.json under key "pairs".  (No hardcoded memory:
this script IS the search record; the witness re-verifies everything.)
"""
import numpy as np, json, time
from itertools import permutations
t0 = time.time()
def T(s): print("  [%5.1f s] %s" % (time.time() - t0, s), flush=True)

N = 6; NE = 15; NS = 1 << NE; MAXPAIRS = 8
PERMS = list(permutations(range(N)))
PALL = np.zeros((len(PERMS), N, N))
for i, p in enumerate(PERMS):
    PALL[i, np.arange(N), np.array(p)] = 1.0

labels = np.arange(1, NS, dtype=np.int64)
bits = np.zeros((NS - 1, NE), dtype=np.int8)
for k in range(NE):
    bits[:, k] = (labels >> k) & 1
Iu, Iv = (np.array([(i, j) for i in range(N) for j in range(i + 1, N)]).T).astype(np.intp)
A3 = np.zeros((NS - 1, N, N), dtype=np.int8)
A3[:, Iu, Iv] = bits
A3 = A3 + np.swapaxes(A3, 1, 2)

reach = A3.copy().astype(np.int32)
reach |= np.eye(N, dtype=np.int32)[None, ...]
for _ in range(4):
    reach = np.clip(reach @ reach, 0, 1)
idxs = np.nonzero(reach.min(axis=(1, 2)) == 1)[0]
T("connected: %d / %d" % (len(idxs), NS - 1))

def lap(A):
    A = A.astype(np.float64)
    return np.diag(A.sum(1)) - A

specs = np.zeros((len(idxs), N))
for c, idx in enumerate(idxs):
    specs[c] = np.linalg.eigvalsh(lap(A3[idx]))
T("Laplacian spectra computed")

groups = {}
for c in range(len(idxs)):
    groups.setdefault(tuple(np.round(specs[c], 6).tolist()), []).append(int(c))
multi = [(k, v) for k, v in groups.items() if len(v) >= 2]
T("Laplacian groups: %d total, %d multi" % (len(groups), len(multi)))

def orbit_images(A):
    return np.einsum('pik,kl,pjl->pij', PALL, A, PALL)

pairs = []
for key, lst in multi:
    if len(pairs) >= MAXPAIRS:
        break
    reps = []  # (canonical orbit bytes, index)
    canon_of = {}
    for c in lst:
        A = A3[idxs[c]].astype(np.float64)
        Z = orbit_images(A).round().astype(np.int8)
        canon = min(x.tobytes() for x in Z)
        canon_of[c] = canon
        if not any(cc == canon for cc, _ in reps):
            reps.append((canon, c))
    if len(reps) < 2:
        continue
    Aa = A3[idxs[reps[0][1]]].astype(np.float64)
    Ab = A3[idxs[reps[1][1]]].astype(np.float64)
    pairs.append({
        "G0": Aa.tolist(), "G1": Ab.tolist(),
        "lap_spec": [float(x) for x in key],
        "n_classes_in_group": len(reps),
        "edges": [int(Aa.sum() // 2), int(Ab.sum() // 2)],
        "deg_G0": [int(x) for x in np.sort(Aa.sum(1))[::-1]],
        "deg_G1": [int(x) for x in np.sort(Ab.sum(1))[::-1]],
    })
    T("collected pair %d: deg %s / %s" % (len(pairs), pairs[-1]["deg_G0"], pairs[-1]["deg_G1"]))

if not pairs:
    raise SystemExit("no pairs found")
json.dump({"pairs": pairs}, open("m63_cospec_pair.json", "w"), indent=2)
T("wrote m63_cospec_pair.json with %d pairs" % len(pairs))
