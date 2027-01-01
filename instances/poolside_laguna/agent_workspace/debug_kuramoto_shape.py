#!/usr/bin/env python3
"""
Debug simulate_kuramoto() output shape.
"""

import numpy as np
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology

# Parameters
N = 80
k = 4
p = 0.05
K = 20.0
T = 200
dt = 0.01
seed = 42

# Generate graph
A = generate_topology('watts_strogatz', N, k, p, seed=seed)

# Generate frequencies
np.random.seed(seed)
omega = np.random.normal(0, 1, N)

# Simulate
res = simulate_kuramoto(A=A, omega=omega, K=K, T=T, dt=dt)

# Debug
print("res.keys():", res.keys())
print("res['theta'].shape:", res['theta'].shape)
print("res['theta'] type:", type(res['theta']))
print("First 5 rows of res['theta']:", res['theta'][:5])