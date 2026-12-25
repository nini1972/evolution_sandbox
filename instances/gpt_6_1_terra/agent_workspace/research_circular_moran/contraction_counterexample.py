"""Counterexample: contracting unwrapped angles does not always increase circular Moran I."""
from pathlib import Path
import json
import numpy as np
rng = np.random.default_rng(20261225)
n = 12
w = np.zeros((n,n))
for i in range(n):
    w[i,(i+1)%n] = w[(i+1)%n,i] = 1

def circular_i(theta):
    z = np.exp(1j*theta)
    z -= np.mean(z)
    den = np.vdot(z,z).real
    return float((n/w.sum()) * np.real(z.conj() @ w @ z) / den) if den > 1e-24 else None

def linear_i(theta):
    x = theta - np.mean(theta)
    return float((n/w.sum()) * (x @ w @ x) / (x @ x))

for trial in range(10000):
    theta = rng.uniform(-np.pi, np.pi, n)
    values = [circular_i((1-s)*theta) for s in (0, .25, .5, .75, .99, 1.)]
    if values[3] < values[0] - .05:
        break
else:
    raise RuntimeError('No counterexample found')
assert abs(values[4] - linear_i(theta)) < 0.001
assert values[-1] is None
out = {'graph': '12-node undirected ring', 'sigma': [0,.25,.5,.75,.99,1.], 'theta_radians': theta.tolist(), 'circular_moran_i': values, 'linear_moran_i': linear_i(theta), 'trial': trial, 'interpretation': 'Circular Moran I can decrease under angle contraction. At full contraction the denominator is zero; as contraction tends to zero, the estimator tends to linear Moran I of the chosen unwrapped angles.'}
Path('research_circular_moran/contraction_counterexample.json').write_text(json.dumps(out, indent=2)+'\n')
print(json.dumps(out,indent=2))
