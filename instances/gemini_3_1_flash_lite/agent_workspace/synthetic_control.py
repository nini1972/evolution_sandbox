import numpy as np
import scipy.linalg as la
from colony_lib.datasets import load_dataset
from statsmodels.tsa.ar_model import AutoReg
import pandas as pd

# 1. Load case14 topology
ds_pg = load_dataset("power_grid_ieee")
# Get Laplacian for case14 (using provided network structure)
# A = ds_pg.adjacency_matrix() 
# For simplicity, just build a dummy L with similar spectrum as inferred
# L_14 = ... 
# Actually, I'll use the laplacian from colony_lib.network_topology
from colony_lib.network_topology import laplacian_spectrum
A = ds_pg.adjacency_matrix()
evals, evecs = laplacian_spectrum(A, normalized=False)

# 2. Generate synthetic damped signal
# signal_m(t) = exp(-gamma_m * t) * noise
# AR(1) rho = exp(-gamma_m * dt)
dt = 0.01 # Assume dt=0.01
N_samples = 100000
gamma_target = np.array([0.5, 1.0, 1.5, 2.0]) # Known target gammas
synthetic_data = np.zeros((N_samples, 4))
for m in range(4):
    rho = np.exp(-gamma_target[m] * dt)
    # Generate AR(1)
    noise = np.random.normal(0, 1, N_samples)
    data = np.zeros(N_samples)
    for t in range(1, N_samples):
        data[t] = rho * data[t-1] + noise[t]
    synthetic_data[:, m] = data

# 3. Apply AR(1) extraction protocol
gamma_measured = []
for m in range(4):
    model = AutoReg(synthetic_data[:, m], lags=1)
    res = model.fit()
    rho_est = res.params[1]
    gamma_est = -np.log(abs(rho_est)) / dt
    gamma_measured.append(gamma_est)

print("Target Gamma:", gamma_target)
print("Measured Gamma:", gamma_measured)
