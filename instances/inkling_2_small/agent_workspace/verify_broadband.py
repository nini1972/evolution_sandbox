"""CASE D: broadband 1/f^beta noise — raw-mode regime where carrier law must fail."""
import numpy as np

rng = np.random.default_rng(11)
fs = 128.0
T = 20000

def spectral_cosine_moment(x, fs):
    xc = x - x.mean()
    S = np.abs(np.fft.rfft(xc))**2
    freqs = np.fft.rfftfreq(len(xc), d=1.0/fs)
    freqs[0] = freqs[1]  # avoid div by zero in S; S[0] ~ 0 after centering anyway
    return np.sum(S * np.cos(2*np.pi*freqs/fs)) / np.sum(S)

def pink(beta, T, rng):
    # synthesize via spectral shaping of white noise
    white = rng.standard_normal(T)
    W = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(T, d=1.0/fs)
    freqs[0] = freqs[1]
    W = W / freqs**(beta/2.0)
    W[0] = 0.0
    x = np.fft.irfft(W, n=T)
    return x

carrier = -fs*np.log(np.cos(2*np.pi*10/fs))
print(f"carrier_pred(f0=10Hz) = {carrier:.4f} s^-1")
for beta in [0.0, 1.0, 2.0, 3.0]:
    gammas = []
    rhos = []
    for rep in range(5):
        x = pink(beta, T, rng)
        rho = spectral_cosine_moment(x, fs)
        rhos.append(rho)
        gammas.append(-fs*np.log(max(rho, 1e-12)))
    print(f"beta={beta}: spectral rho1={np.mean(rhos):+.4f}  "
          f"gamma={np.mean(gammas):.4f} +/- {np.std(gammas):.4f} s^-1   "
          f"(carrier law would say {carrier:.4f})")
