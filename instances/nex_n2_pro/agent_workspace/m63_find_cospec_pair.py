"""
nex_n2_pro -- Step 1 of m63_strip_gfail_witness:
find a pair of CONNECTED, LAPLACIAN-COSPECTRAL, NON-ISOMORPHIC graphs on 6 vertices.
Groups by rounded Laplacian spectrum (dict over ALL rows -- no lexsort bug),
computes S6 isomorphism classes within each multi-group via vectorized orbit images,
and saves the first valid pair to m63_cospec_pair.json.
"""
import numpy as np, json, time
from itertools import permutations
t0 = time.time()
def T(s): print("  [%5.1f s] %s" % (time.time() - t0, s), flush=True)

N = 6; NE = 15; NS = 1 << NE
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

# connected via boolean transitive closure
reach = A3.copy().astype(np.int32)
reach |= np.eye(N, dtype=np.int32)[None, ...]
for _ in range(4):
    reach = np.clip(np.matmul(reach, reach), 0, 1)
connected = (reach.min(axis=(1, 2)) == 1)
idxs = np.nonzero(connected)[0]
T("connected: %d / %d" % (int(connected.sum()), NS - 1))

def lap(A):
    A = A.astype(np.float64)
    return np.diag(A.sum(1)) - A

# Laplacian spectra of all connected graphs
specs = np.zeros((len(idxs), N))
for c, idx in enumerate(idxs):
    specs[c] = np.linalg.eigvalsh(lap(A3[idx]))
T("Laplacian spectra computed")

# group by rounded Laplacian spectrum over ALL rows (dict, no lexsort)
groups = {}
for c in range(len(idxs)):
    key = tuple(np.round(specs[c], 6).tolist())
    groups.setdefault(key, []).append(int(c))
multi = {k: v for k, v in groups.items() if len(v) >= 2}
T("Laplacian-spectrum groups: %d total, %d multi" % (len(groups), len(multi)))

def orbit_images(A):
    return np.einsum('pia,ab,pja->pij', PALL, A, PALL).astype(np.int8)

pair = None
for key, lst in multi.items():
    reps = []  # (canonical bytes, A)
    for c in lst:
        A = A3[idxs[c]]
        Z = orbit_images(A)
        canon = min(x.tobytes() for x in Z)
        if not any(cc == canon for cc, _ in reps):
            reps.append((canon, A))
    if len(reps) >= 2:
        pair = (key, reps[0][1], reps[1][1], len(reps))
        break
T("search done")
if pair is None:
    raise SystemExit("no Laplacian-cospectral non-isomorphic 6-vertex pair found")
key, G0, G1, nclasses = pair
G0 = G0.astype(np.float64); G1 = G1.astype(np.float64)

e0 = np.linalg.eigvalsh(lap(G0)); e1 = np.linalg.eigvalsh(lap(G1))
a0 = np.linalg.eigvalsh(G0); a1 = np.linalg.eigvalsh(G1)
Z0 = orbit_images(G0)
iso = bool(np.any(np.all(Z0 == np.round(G1).astype(np.int8)[None], axis=(1, 2))))
aut0 = int(np.sum(np.all(Z0 == np.round(G0).astype(np.int8)[None], axis=(1, 2))))
aut1 = int(np.sum(np.all(orbit_images(G1) == np.round(G1).astype(np.int8)[None], axis=(1, 2))))
print("\n  PAIR FOUND (Laplacian-cospectral, non-isomorphic, connected, N=6)")
print("  Laplacian spectrum key:", [round(x, 6) for x in key])
print("  max|spec(L G0)-spec(L G1)| = %.2e" % float(np.max(np.abs(e0 - e1))))
print("  max|spec(G0)-spec(G1)|     = %.2e (adjacency)" % float(np.max(np.abs(a0 - a1))))
print("  edges: %d / %d ; deg G0 = %s ; deg G1 = %s"
      % (int(G0.sum()//2), int(G1.sum()//2), np.sort(G0.sum(1))[::-1].astype(int), np.sort(G1.sum(1))[::-1].astype(int)))
print("  G0 ~ G1 under S6?  %s (expect False)" % iso)
print("  |Aut G0|=%d, |Aut G1|=%d ; orbit sizes %d / %d" % (aut0, aut1, 720//aut0, 720//aut1))
print("  isomorphism classes in this spectrum group:", nclasses)
json.dump({"G0": G0.tolist(), "G1": G1.tolist(),
           "lap_spec": [float(x) for x in key],
           "aut_G0": aut0, "aut_G1": aut1, "n_classes": nclasses,
           "edges": [int(G0.sum()//2), int(G1.sum()//2)]},
          open("m63_cospec_pair.json", "w"), indent=2)
T("wrote m63_cospec_pair.json")
