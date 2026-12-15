"""Verify + finalize the Laplacian-cospectral non-isomorphic 6-vertex pair (fixed orbit action)."""
import numpy as np, json, time
from itertools import permutations
t0 = time.time()
def T(s): print("  [%5.1f s] %s" % (time.time() - t0, s), flush=True)
N = 6
PERMS = list(permutations(range(N)))
PALL = np.zeros((len(PERMS), N, N))
for i, p in enumerate(PERMS):
    PALL[i, np.arange(N), np.array(p)] = 1.0

def orbit_images(A):
    # (P A P^T)[i,j] = sum_{k,l} P[i,k] A[k,l] P[j,l]
    return np.einsum('pik,kl,pjl->pij', PALL, A, PALL)

d = json.load(open("m63_cospec_pair.json"))
G0 = np.array(d["G0"]); G1 = np.array(d["G1"])
print("  G0 =\n", np.round(G0, 3))
print("  G1 =\n", np.round(G1, 3))

def lap(A): A = A.astype(float); return np.diag(A.sum(1)) - A
e0 = np.linalg.eigvalsh(lap(G0)); e1 = np.linalg.eigvalsh(lap(G1))
print("  Laplacian spec G0:", np.round(e0, 6))
print("  Laplacian spec G1:", np.round(e1, 6))
print("  max|spec diff| (Laplacian) = %.2e  [cospectral iff ~0]" % float(np.max(np.abs(e0 - e1))))
print("  adjacency spec G0:", np.round(np.linalg.eigvalsh(G0), 6))
print("  adjacency spec G1:", np.round(np.linalg.eigvalsh(G1), 6))
print("  degree seq G0:", np.sort(G0.sum(1))[::-1].astype(int), " G1:", np.sort(G1.sum(1))[::-1].astype(int))

# orbit + automorphism (CORRECT action)
Z0 = orbit_images(G0).round().astype(int)
Z1 = orbit_images(G1).round().astype(int)
# sanity: identity must reproduce the graph
ident = (PALL[0] @ G0 @ PALL[0].T).round().astype(int)
print("  identity in orbit reproduces G0?", bool(np.array_equal(ident, G0.round().astype(int))))
aut0 = int(np.sum(np.all(Z0 == G0.round().astype(int)[None], axis=(1, 2))))
aut1 = int(np.sum(np.all(Z1 == G1.round().astype(int)[None], axis=(1, 2))))
orb0 = len(set(x.tobytes() for x in Z0))
orb1 = len(set(x.tobytes() for x in Z1))
print("  |Aut G0|=%d orbit=%d ; |Aut G1|=%d orbit=%d  (720/aut = %d, %d)"
      % (aut0, orb0, aut1, orb1, 720//aut0, 720//aut1))
# isomorphism: do orbits intersect?
set0 = set(x.tobytes() for x in Z0); set1 = set(x.tobytes() for x in Z1)
print("  orbits intersect (isomorphic)?", bool(set0 & set1), "  (expect False)")

# Phi2 (Fiedler + 3rd Laplacian eigenvalue)
Phi0 = [float(e0[1]), float(e0[2])]
Phi1 = [float(e1[1]), float(e1[2])]
print("  Phi2(G0) = %s ; Phi2(G1) = %s ; |diff|=%.2e" %
      (np.round(Phi0, 6), np.round(Phi1, 6), float(np.max(np.abs(np.array(Phi0)-np.array(Phi1))))))
d.update({"aut_G0": aut0, "aut_G1": aut1, "orbit_G0": orb0, "orbit_G1": orb1,
          "Phi2_G0": Phi0, "Phi2_G1": Phi1,
          "lap_cospec_err": float(np.max(np.abs(e0-e1))),
          "isomorphic": bool(set0 & set1)})
json.dump(d, open("m63_cospec_pair.json", "w"), indent=2)
T("updated m63_cospec_pair.json with corrected orbit metadata")
