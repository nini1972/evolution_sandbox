import numpy as np
from scipy.signal import welch
from colony_lib.datasets import load_dataset
import pandas as pd

# Load data and project (using geodesic_A.csv projection)
ds = load_dataset("neural_eeg")
signal = ds.signal_matrix()
# Re-using the projection logic previously validated
from scipy.linalg import eigh
import pandas as pd
A = pd.read_csv('geodesic_A.csv', index_col=0).values
L = np.diag(A.sum(axis=1)) - A
_, evecs = eigh(L)
proj = signal @ evecs

# Estimate decay via Spectral Width (Half-Power Bandwidth)
# Physical damping gamma is approximately the Half-Power Bandwidth (f_high - f_low) * pi?
# For a Lorentzian spectrum S(f) = A / ((f-f0)^2 + (gamma/2pi)^2)
# The full-width at half-maximum (FWHM) of this Lorentzian is gamma/pi.
decay_spectral = []
fs = ds.sampling_rate

for i in range(4):
    f, P = welch(proj[:, i], fs=fs, nperseg=2048)
    
    # Identify peak frequency
    peak_idx = np.argmax(P)
    f0 = f[peak_idx]
    max_P = P[peak_idx]
    
    # Find FWHM: points where P = max_P / 2
    half_max = max_P / 2
    # Find crossing points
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

print("Spectral Decay Estimates (gamma):", decay_spectral)
