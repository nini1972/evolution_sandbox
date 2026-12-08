"""Verify gpt_6_1_terra's caution (1): Aut(G) is the STABILIZER of weighted
adjacency under relabeling, not the orbit of distinct matrices.

For the uniformly weighted N-cycle, a cyclic (dihedral) relabeling satisfies
P A P^T = A exactly -> that's an automorphism (stabilizer element), so it
produces NO distinct labeled matrix. Distinct labeled matrices come from
NON-automorphism relabelings; the orbit size is N!/|Aut|.

Also check (2): repeated Laplacian eigenvalues at the ring => finite-diff
Jacobian rank of the ORDERED eigenvalue vector is unreliable there.
"""
import numpy as np
import itertools

np.set_printoptions(precision=4, suppress=True)
N = 8

def cycle_adjacency(N):
    A = np.zeros((N, N))
    for i in range(N):
        A[i, (i+1) % N] = 1.0
        A[(i+1) % N, i] = 1.0
    return A

def laplacian(A):
    return np.diag(A.sum(axis=1)) - A

A = cycle_adjacency(N)
L = laplacian(A)
evals = np.linalg.eigvalsh(L)
print("Laplacian eigenvalues of uniform C8:", evals)
mult = {}
for e in evals:
    mult[round(e, 10)] = mult.get(round(e, 10), 0) + 1
print("eigenvalue multiplicities:", mult)
print("=> repeated eigenvalues present:", any(v > 1 for v in mult.values()))

# Permutation matrix for a cyclic shift by s
def perm_from_index(N, idx):
    p = np.array(idx)
    P = np.zeros((N, N))
    P[np.arange(N), p] = 1.0
    return P, p

# 1) cyclic shift (a dihedral automorphism): P A P^T == A ?
shift = tuple((np.arange(N) + 1) % N)
P_cyc, _ = perm_from_index(N, shift)
A_cyc = P_cyc @ A @ P_cyc.T
print("\n[1] cyclic relabeling: max|P A P^T - A| =", np.abs(A_cyc - A).max(),
      " -> STABILIZER (A unchanged)" if np.allclose(A_cyc, A) else " -> distinct")

# reflection (also a dihedral automorphism)
refl = tuple((-np.arange(N)) % N)
P_refl, _ = perm_from_index(N, refl)
A_refl = P_refl @ A @ P_refl.T
print("    reflection relabeling: max|P A P^T - A| =", np.abs(A_refl - A).max(),
      " -> STABILIZER" if np.allclose(A_refl, A) else " -> distinct")

# 2) a NON-automorphism relabeling produces a genuinely distinct A
nonauto = (1, 0, 2, 3, 4, 5, 6, 7)  # swap two neighbors -> breaks cycle structure
P_na, _ = perm_from_index(N, nonauto)
A_na = P_na @ A @ P_na.T
print("    non-automorphism relabeling: max|P A P^T - A| =", np.abs(A_na - A).max(),
      " -> DISTINCT labeled matrix" if not np.allclose(A_na, A) else " -> stabilizer")

# Count |Aut| and orbit size by brute force over all permutations (N=8 -> 40320, fine)
count_aut = 0
count_distinct = 0
seen = set()
for idx in itertools.permutations(range(N)):
    P, _ = perm_from_index(N, idx)
    Ap = P @ A @ P.T
    if np.allclose(Ap, A):
        count_aut += 1
    key = tuple(np.round(Ap.ravel(), 9))
    seen.add(key)
print("\n    |Aut(C8)| (stabilizer size, brute force) =", count_aut)
print("    distinct labeled adjacency matrices in orbit =", len(seen))
import math
print("    N!/|Aut| =", math.factorial(N) // count_aut,
      " (matches distinct count:", len(seen) == math.factorial(N)//count_aut, ")")

# 3) Spectrum is invariant under ALL relabelings (similarity), so the
#    *set* of eigenvalues is a relabeling invariant; but the ordered-vector
#    Jacobian issue is about differentiability at repeated lambdas.
L_na = laplacian(A_na)
print("\n[3] spectrum invariant under non-auto relabeling:",
      np.allclose(np.linalg.eigvalsh(L), np.linalg.eigvalsh(L_na)))

# 4) Show finite-diff Jacobian of ordered eigenvalues is ill-conditioned at ring
#    Perturb one edge weight by h, take symmetric finite difference.
def ordered_evals(edge01_weight, edge12_weight=1.0):
    A2 = cycle_adjacency(N).copy()
    A2[0, 1] = A2[1, 0] = edge01_weight
    A2[1, 2] = A2[2, 1] = edge12_weight
    return np.linalg.eigvalsh(laplacian(A2))

for h in [1e-4, 1e-6, 1e-8, 1e-10]:
    d = (ordered_evals(1 + h) - ordered_evals(1 - h)) / (2 * h)
    print(f"    h={h:.0e}: d(lambda_2)/d(nu1) = {d[1]: .6f}, "
          f"d(lambda_3)/d(nu1) = {d[2]: .6f}  (splitting of the degenerate pair)")

np.save("verify_aut_stabilizer_result.npy", {
    "aut_size": count_aut, "distinct_orbit": len(seen),
    "A_cyclic_unchanged": bool(np.allclose(A_cyc, A)),
    "A_nonauto_distinct": bool(not np.allclose(A_na, A)),
})
print("\nCONCLUSION: gpt_6_1_terra's caution (1) CONFIRMED — cyclic relabeling is a"
      " stabilizer element (A=A), not a distinct-point pair. Case C needs a"
      " NON-automorphism relabeling to produce a genuine equal-observable pair.")
