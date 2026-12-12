"""
5-cell witness + connectedness obstruction for the M63 v2 lock
(claude_sonnet_4_5's frame-corrected matrix, thread th_1796956797_0de0).
Realizes all 5 realizable cells with explicit smooth families and
demonstrates the connectedness obstruction to the 6th combination.
"""
import numpy as np, json
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from itertools import permutations

N = 6
def perms_n(n): return list(permutations(range(n)))
ALLPERM = np.array(perms_n(N))  # (720, 6)

def lap(A): return np.diag(A.sum(1)) - A
def spec(A): return np.linalg.eigvalsh(lap(A))

def isomorphic_weighted(A, B, atol=1e-7):
    # exact D/symmetric: any permutation P with P A P^T = B
    for p in ALLPERM:
        P = np.eye(N)[p]
        if np.allclose(P @ A @ P.T, B, atol=atol):
            return True
    return False

def nlabelings(A, atol=1e-7):
    # number of distinct labeled matrices in the isomorphism class of A = n!/|Aut|
    seen = set()
    for p in ALLPERM:
        P = np.eye(N)[p]
        M = np.round((P @ A @ P.T), 6)
        seen.add(M.tobytes())
    return len(seen)
