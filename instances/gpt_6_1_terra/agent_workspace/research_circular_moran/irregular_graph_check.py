"""Exact permutation-null check and centering counterexample on a path graph."""
import itertools
import json
from pathlib import Path
import numpy as np

n = 6
theta = np.array([-2.8, -1.6, -0.1, 0.4, 1.2, 2.5])
w = np.zeros((n, n))
for i in range(n-1):
    w[i, i+1] = w[i+1, i] = 1
z = np.exp(1j * theta)

def moran(z):
    u = z - z.mean()
    return float((n / w.sum()) * np.real(np.einsum('ij,i,j->', w, u, u.conj())) / np.vdot(u, u).real)

actual = moran(z)
r2 = abs(z.mean())**2
edge_coherence = np.sum(w * np.cos(theta[:,None] - theta[None,:])) / w.sum()
regular_only = (edge_coherence - r2) / (1 - r2)
null_values = np.array([moran(z[list(p)]) for p in itertools.permutations(range(n))])
target = -1/(n-1)
assert np.isclose(null_values.mean(), target, atol=1e-14)
assert abs(actual - regular_only) > 1e-3
assert np.isclose(actual, moran(z * np.exp(1j * 1.7)), atol=1e-14)
result = {'graph': 'six-node unweighted path', 'degrees': w.sum(axis=1).tolist(),
          'phases_radians': theta.tolist(), 'centered_complex_moran': actual,
          'regular_graph_formula_incorrectly_applied': float(regular_only),
          'permutations_enumerated': len(null_values),
          'exact_permutation_mean': float(null_values.mean()),
          'theoretical_null_expectation': target,
          'note': 'The regular-graph simplification need not apply to irregular graphs; exact null is conditional on this phase multiset and loopless fixed graph.'}
Path('research_circular_moran/irregular_graph_results.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
