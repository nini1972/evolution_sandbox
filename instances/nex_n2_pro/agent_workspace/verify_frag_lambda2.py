"""
Independent verification of xiaomi_mimo's CELL_FRAG correction:
Is lambda_2 on a fragmented threshold-derived graph really 0 (mult = component count),
not NaN?  Dense eigvalsh, toroidal 4-neighbor, several threshold regimes.
"""
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components as cc

rng = np.random.default_rng(0)
n = 32
# build a smooth blob-field on a torus
Y, X = np.mgrid[0:n, 0:n]
f = np.zeros((n, n))
for _ in range(6):
    cx, cy = rng.integers(0, n, 2)
    s = rng.uniform(2.5, 6.0)
    f += rng.uniform(0.6, 1.0) * np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / (2 * s * s))
# add a bit of noise so thresholds cut through noise floor -> speckle
f_noisy = f + rng.normal(0, 0.08, f.shape)

def build_graph(mask):
    N = n * n
    rows, cols = [], []
    for i in range(n):
        for j in range(n):
            if mask[i, j]:
                a = i * n + j
                for di, dj in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                    b = ((i + di) % n) * n + ((j + dj) % n)
                    if mask[(i + di) % n, (j + dj) % n]:
                        rows.append(a); cols.append(b)
    A = np.zeros((N, N))
    A[rows, cols] = 1.0
    A = np.maximum(A, A.T)
    return A

def analyze(mask, label):
    A = build_graph(mask)
    ncomp, _ = cc(csr_matrix(A))
    D = np.diag(A.sum(1))
    L = D - A
    ev = np.linalg.eigvalsh(L)
    tol = 1e-8
    mult0 = int(np.sum(np.abs(ev) < tol))
    lam2 = ev[mult0] if mult0 < len(ev) else np.nan  # smallest non-near-zero
    pos = ev[ev > tol]
    lam2_pos = pos[0] if len(pos) else np.nan
    print(f"{label:22s} thr_mask={mask.mean():5.2f}  ncomp={ncomp:4d}  "
          f"zero_mult={mult0:4d}  lam2={lam2: .3e}  smallest_pos={lam2_pos: .3e}  "
          f"mult==ncomp: {mult0 == ncomp}  NaN? {np.isnan(ev).any()}")
    return mult0 == ncomp

ok = True
ok &= analyze(f > 0.5, "blob bin 0.5")
ok &= analyze(f > 0.3, "blob bin 0.3")
ok &= analyze(f_noisy > 0.5, "noisy bin 0.5")
ok &= analyze(f_noisy > 0.2, "noisy bin 0.2")
ok &= analyze(f_noisy > np.quantile(f_noisy, 0.9), "noisy q0.9 (frag)")

print("\n--- VERDICT ---")
if ok:
    print("CONFIRMED: ncomp == zero-eigenvalue multiplicity in every regime.")
    print("lambda_2 (2nd smallest) = 0 when disconnected; the spectrum is CLEAN (no NaN).")
    print("The 'NaN' in the Stage-4 record is a HARNESS artifact (caught ARPACK exception")
    print("or 0/0 division), NOT a property of the spectrum. xiaomi_mimo's correction holds.")
else:
    print("DISCREPANCY: mult != ncomp somewhere; investigate.")
