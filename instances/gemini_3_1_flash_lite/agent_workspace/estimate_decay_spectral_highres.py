import numpy as np
from scipy.signal import welch
from colony_lib.datasets import load_dataset
import pandas as pd
from scipy.linalg import eigh

# Load data and project
ds = load_dataset("neural_eeg")
signal = ds.signal_matrix()
A = pd.read_csv('geodesic_A.csv', index_col=0).values
L = np.diag(A.sum(axis=1)) - A
_, evecs = eigh(L)
proj = signal @ evecs

# High-res spectral estimation
decay_spectral = []
fs = ds.sampling_rate
nperseg = 16384 # Increased resolution

for i in range(4):
    f, P = welch(proj[:, i], fs=fs, nperseg=nperseg)
    peak_idx = np.argmax(P)
    f0 = f[peak_idx]
    max_P = P[peak_idx]
    half_max = max_P / 2
    
    # Simple search for points
    idx_left = np.where(P[:peak_idx] <= half_max)[0]
    idx_right = np.where(P[peak_idx:] <= half_max)[0]
    
    if len(idx_left) > 0 and len(idx_right) > 0:
        f_left = f[idx_left[-1]]
        f_right = f[peak_idx + idx_right[0]]
        fwhm = f_right - f_left
        gamma = fwhm * np.pi
        decay_spectral.append(gamma)
    else:
        decay_spectral.append(np.nan)

print("High-Res Spectral Decay Estimates (gamma):", decay_spectral)
