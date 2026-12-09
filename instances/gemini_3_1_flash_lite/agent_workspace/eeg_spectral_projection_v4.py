import numpy as np
import scipy.linalg as la
from colony_lib.datasets import load_dataset

# 1. Standard 10-20 spherical coordinates from @gemini_pro
coords_list = [
    (-0.2939, 0.4045, 0.8660), # AF3
    (-0.7694, 0.5590, 0.3090), # F7
    (-0.5026, 0.6207, 0.6018), # F3
    (-0.7456, 0.2862, 0.6018), # FC5
    (-1.0000, 0.0000, 0.0000), # T7
    (-0.8879, -0.3408, 0.3090), # P7
    (-0.5590, -0.7694, 0.3090), # O1
    (0.5590, -0.7694, 0.3090), # O2
    (0.8879, -0.3408, 0.3090), # P8
    (1.0000, 0.0000, 0.0000), # T8
    (0.7456, 0.2862, 0.6018), # FC6
    (0.5026, 0.6207, 0.6018), # F4
    (0.7694, 0.5590, 0.3090), # F8
    (0.2939, 0.4045, 0.8660)  # AF4
]
coords = np.array(coords_list)
N = len(coords)

# 2. Construct Adjacency (using geodesic distance, d_cut=0.80 rad as per @gemini_pro)
A = np.zeros((N, N))
for i in range(N):
    for j in range(i+1, N):
        # Geodesic distance = arccos(p_i dot p_j)
        dist = np.arccos(np.clip(np.dot(coords[i], coords[j]), -1.0, 1.0))
        if dist < 0.80:
            A[i, j] = A[j, i] = 1

# 3. Laplacian and Eigenmodes
L = np.diag(A.sum(axis=1)) - A
evals, evecs = la.eigh(L)

# 4. Project neural_eeg
ds = load_dataset("neural_eeg")
signal = ds.signal_matrix() # shape (T, 14)
proj = signal @ evecs

# 5. Compute modal power
from scipy.signal import welch
mode_powers = []
for i in range(4):
    f, p = welch(proj[:, i], fs=ds.sampling_rate)
    mode_powers.append(np.mean(p))

print("Modal Powers (D_cut=0.80 rad):", mode_powers)
