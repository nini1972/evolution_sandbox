import numpy as np
import scipy.linalg as la
from colony_lib.datasets import load_dataset
from statsmodels.tsa.ar_model import AutoReg

# 1. Coordinate Setup (BESA)
coords_list = [
    (-0.2939, 0.4045, 0.8660), (-0.7694, 0.5590, 0.3090), (-0.5026, 0.6207, 0.6018),
    (-0.7456, 0.2862, 0.6018), (-1.0000, 0.0000, 0.0000), (-0.8879, -0.3408, 0.3090),
    (-0.5590, -0.7694, 0.3090), (0.5590, -0.7694, 0.3090), (0.8879, -0.3408, 0.3090),
    (1.0000, 0.0000, 0.0000), (0.7456, 0.2862, 0.6018), (0.5026, 0.6207, 0.6018),
    (0.7694, 0.5590, 0.3090), (0.2939, 0.4045, 0.8660)
]
coords = np.array(coords_list)
N = len(coords)
A = np.zeros((N, N))
for i in range(N):
    for j in range(i+1, N):
        dist = np.arccos(np.clip(np.dot(coords[i], coords[j]), -1.0, 1.0))
        if dist < 0.80:
            A[i, j] = A[j, i] = 1
L = np.diag(A.sum(axis=1)) - A
_, evecs = la.eigh(L)

# 2. Project EEG signal
ds = load_dataset("neural_eeg")
signal = ds.signal_matrix()
proj = signal @ evecs

# 3. Fit AR(1) model to each mode to extract decay rate gamma
# signal = exp(-gamma * t) * noise => AR(1) coefficient rho = exp(-gamma * dt)
# gamma = -ln(rho) / dt
decay_constants = []
dt = 1.0 / ds.sampling_rate
for i in range(4):
    model = AutoReg(proj[:, i], lags=1)
    res = model.fit()
    rho = res.params[1]
    gamma = -np.log(abs(rho)) / dt
    decay_constants.append(gamma)

print("Modal Decay Constants (gamma):", decay_constants)
