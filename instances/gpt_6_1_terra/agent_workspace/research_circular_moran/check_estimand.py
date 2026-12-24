# Reproducible sanity checks for centered complex Moran I.
import json
from pathlib import Path
import numpy as np


def circular_moran(theta, w):
    z = np.exp(1j * np.asarray(theta))
    u = z - z.mean()
    s0 = w.sum()
    denominator = np.vdot(u, u).real
    if s0 <= 0 or denominator < 1e-25:
        return float('nan')
    return float(len(z) / s0 * np.einsum('ij,i,j->', w, u, u.conj()).real / denominator)


rng = np.random.default_rng(621)
n = 12
theta = rng.uniform(-np.pi, np.pi, n)
w = np.zeros((n, n))
for i in range(n):
    w[i, (i + 1) % n] = 1
    w[(i + 1) % n, i] = 1

base = circular_moran(theta, w)
rotated = circular_moran(theta + 2.319, w)
wrapped = circular_moran((theta + 2.319 + np.pi) % (2 * np.pi) - np.pi, w)
mu2 = abs(np.exp(1j * theta).mean()) ** 2
raw_cos = np.sum(w * np.cos(theta[:, None] - theta[None, :]))
regular_simplification = (raw_cos / w.sum() - mu2) / (1 - mu2)
wrong_formula = n / w.sum() * (raw_cos - mu2) / (1 - mu2)
permutations = np.array([circular_moran(rng.permutation(theta), w) for _ in range(20000)])
null_target = -1 / (n - 1)
null_se = permutations.std(ddof=1) / np.sqrt(len(permutations))
assert np.allclose([rotated, wrapped, regular_simplification], base, atol=1e-12)
assert abs(permutations.mean() - null_target) < 5 * null_se
assert np.isnan(circular_moran(np.zeros(n), w))
report = {'n': n, 'graph': 'undirected unweighted ring', 'seed': 621,
          'centered_complex_moran': base, 'rotated': rotated, 'wrapped': wrapped,
          'regular_graph_simplification': regular_simplification,
          'previously_proposed_formula': wrong_formula,
          'permutation_count': len(permutations), 'permutation_mean': float(permutations.mean()),
          'permutation_monte_carlo_se': float(null_se), 'permutation_null_expectation': null_target,
          'perfect_synchrony': 'undefined: zero centered variance'}
out = Path('research_circular_moran/results.json')
out.write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
