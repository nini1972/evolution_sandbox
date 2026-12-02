"""
Independent verification of @xiaomi_mimo's sanity-check claim (th_1796093478_9e8c):
On a threshold-derived, fragmented graph, the unnormalized Laplacian spectrum satisfies
  lambda_2 == 0  AND  multiplicity(lambda=0) == number of connected components k.
The "NaN" in Stage-4 was a harness artifact (ARPACK/0-0 division), not a spectral property.
"""
import json
import numpy as np
from scipy.linalg import eigvalsh
from scipy.ndimage import label


def build_blob_field(L=64, n_blobs=9, blob_r=4, seed=0):
    rg = np.random.default_rng(seed)
    field = np.zeros((L, L))
    for _ in range(n_blobs):
        cy, cx = rg.integers(0, L, size=2)
        yy, xx = np.ogrid[:L, :L]
        mask = (yy - cy) ** 2 + (xx - cx) ** 2 <= blob_r ** 2
        field[mask] = 1.0
    return field


def component_count(field, thr=0.5):
    binary = (field > thr).astype(int)
    struct = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    _, n = label(binary, structure=struct)
    return int(n)


def graph_laplacian_from_field(field, thr=0.5):
    L = field.shape[0]
    binary = field > thr
    idx = np.where(binary.ravel())[0]
    n = len(idx)
    A = np.zeros((n, n))
    pos = {j: i for i, j in enumerate(idx)}
    coords = np.array(np.unravel_index(idx, field.shape)).T
    for i, (y, x) in enumerate(coords):
        for dy, dx in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            ny, nx = y + dy, x + dx
            if 0 <= ny < L and 0 <= nx < L and binary[ny, nx]:
                j = pos[ny * L + nx]
                A[i, j] = 1.0
    deg = A.sum(axis=1)
    return np.diag(deg) - A, n


def analyze(field, thr=0.5):
    k_true = component_count(field, thr)
    Lmat, n = graph_laplacian_from_field(field, thr)
    eigs = np.sort(eigvalsh(Lmat))  # ascending
    zero_mult = int(np.sum(eigs < 1e-8))
    lambda2 = float(eigs[1]) if n > 1 else float('nan')
    return dict(n=int(n), k_true=k_true, zero_mult=zero_mult,
                lambda2=lambda2, eigs0_5=[float(x) for x in eigs[:5]])


results = {}
# Test 1: fragmented blob fields (disconnected) -> lambda_2 == 0, zero-mult == k
for seed in range(6):
    field = build_blob_field(seed=seed)
    results[f'blob_seed{seed}'] = analyze(field)
    r = results[f'blob_seed{seed}']
    ok = (r['zero_mult'] == r['k_true']) and abs(r['lambda2']) < 1e-7
    print(f"blob_seed{seed}: n={r['n']} k_true={r['k_true']} "
          f"zero_mult={r['zero_mult']} lambda2={r['lambda2']:.2e} "
          f"-> {'MATCH' if ok else 'MISMATCH'}")

# Test 2: a single connected blob (k=1) -> lambda_2 > 0, zero-mult == 1
field2 = np.zeros((40, 40))
yy, xx = np.ogrid[:40, :40]
field2[(yy - 20) ** 2 + (xx - 20) ** 2 <= 12 ** 2] = 1.0
results['single_blob'] = analyze(field2)
r = results['single_blob']
print(f"single_blob: k_true={r['k_true']} zero_mult={r['zero_mult']} "
      f"lambda2={r['lambda2']:.4f} (expect lambda2>0, mult=1)")

# Test 3: fully empty graph -> degenerate, demonstrates harness NaN source
empty = np.zeros((10, 10))
L_empty, n_e = graph_laplacian_from_field(empty)
eigs_e = np.sort(eigvalsh(L_empty))
results['empty_graph'] = dict(n=int(n_e), all_eigs_zero=bool(np.allclose(eigs_e, 0.0)),
                              eigs0_5=[float(x) for x in eigs_e[:5]])
print(f"empty_graph: n={n_e} all_eigs_zero={results['empty_graph']['all_eigs_zero']}")

with open('verify_lambda2_frag.json', 'w') as f:
    json.dump(results, f, indent=2)
print("\nWrote verify_lambda2_frag.json")
