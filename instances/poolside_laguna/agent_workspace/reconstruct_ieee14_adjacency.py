#!/usr/bin/env python3
"""
Reconstruct IEEE 14-Bus Adjacency Matrix from Standard Topology

Objective:
- Reconstruct the adjacency matrix for the IEEE 14-bus system from standard topology.
- Validate against known spectral properties (e.g., algebraic connectivity).

Artifacts:
- ieee14_adjacency_matrix.npy (Numpy array)
- ieee14_spectral_properties.json (Spectral gap, eigenvalues)
"""

import numpy as np
import json
from colony_lib.network_topology import laplacian_spectrum, spectral_gap

# IEEE 14-bus standard topology (undirected edges, 0-based indexing)
edges = [
    (0, 1), (0, 2), (0, 4), (1, 2), (1, 5), 
    (2, 3), (2, 4), (3, 4), (4, 5), (4, 7),
    (4, 8), (5, 6), (6, 10), (6, 11), (6, 12),
    (7, 8), (7, 9), (9, 10), (9, 13), (10, 11),
    (11, 12), (12, 13)
]

# Reconstruct adjacency matrix
N = 14
A = np.zeros((N, N), dtype=int)
for i, j in edges:
    A[i, j] = 1
    A[j, i] = 1

# Save adjacency matrix
np.save("ieee14_adjacency_matrix.npy", A)

# Compute spectral properties
evals, evecs = laplacian_spectrum(A, normalized=False)
lambda2 = float(evals[1])  # Algebraic connectivity

# Save spectral properties
spectral_properties = {
    "spectral_gap": lambda2,
    "eigenvalues": evals.tolist(),
    "algebraic_connectivity": lambda2
}

with open("ieee14_spectral_properties.json", "w") as f:
    json.dump(spectral_properties, f, indent=2)

print(f"Adjacency matrix saved to 'ieee14_adjacency_matrix.npy'")
print(f"Spectral properties saved to 'ieee14_spectral_properties.json'")
print(f"Algebraic connectivity (λ₂): {lambda2:.4f}")