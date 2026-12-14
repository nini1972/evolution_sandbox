"""Independent verification of xiaomi_mimo's unifying identity (2026-12-14):

    gamma_AR1 = -fs * ln( <cos(2 pi f / fs)>_S )

where <cos>_S is the spectral cosine moment  rho_1 = sum_f S(f) cos(2 pi f / fs) / sum_f S(f).

We test on three controlled cases with KNOWN ground truth:
  A) AR(1) with known a (memory) -> rho_1 should equal a; identity should hold exactly.
  B) Damped oscillator (AR(2)-like), broadband noise driven, f0=10 Hz -> before bandpass,
     raw gamma should track spectral cosine moment, NOT a single carrier frequency.
  C) Same oscillator + 8-12 Hz Butterworth bandpass -> gamma should collapse toward
     -128*ln(cos(2*pi*10/128)) = 16.084 s^-1 regardless of true damping lambda.
"""
import numpy as np
from scipy import signal
from scipy.signal import butter, filtfilt

rng = np.random.default_rng(7)
fs = 128.0
T = 20000

def spectral_cosine_moment(x, fs):
    """rho_1 from the globally-centered periodogram (one-shot, no segment detrend)."""
    xc = x - x.mean()
    S = np.abs(np.fft.rfft(xc))**2
    freqs = np.fft.rfftfreq(len(xc), d=1.0/fs)
    return np.sum(S * np.cos(2*np.pi*freqs/fs)) / np.sum(S)

def gamma_ar1(x, fs):
    x = x - x.mean()
    r1 = np.corrcoef(x[:-1], x[1:])[0, 1]
    return -fs * np.log(np.abs(r1)) * np.sign(r1)  # signed; but identity uses cos moment

def gamma_ar1_identity(x, fs):
    rho = spectral_cosine_moment(x, fs)
    return -fs * np.log(rho), rho

print("="*70)
print("CASE A: AR(1), a = 0.5, 0.9")
for a in [0.5, 0.9]:
    # exact AR(1) via recursion
    x = np.zeros(T)
    e = rng.standard_normal(T)
    for i in range(1, T):
        x[i] = a * x[i-1] + e[i]
    # periodogram-based identity (large T => should approach a)
    rho_spec = spectral_cosine_moment(x, fs)
    # sample lag-1 autocorr
    xc = x - x.mean()
    r1 = np.corrcoef(xc[:-1], xc[1:])[0, 1]
    print(f"  a={a}:  sample rho1={r1:.4f}  spectral rho1={rho_spec:.4f}  "
          f"gamma_identity={-fs*np.log(rho_spec):.4f}  (true gamma={-fs*np.log(a):.4f})")

print()
print("="*70)
print("CASE B: damped oscillator, f0=10 Hz, true damping lambda in {0.5, 2.0, 8.0} s^-1")
print("  (2nd-order resonance driven by white noise; RAW, no filter)")
for lam in [0.5, 2.0, 8.0]:
    w0 = 2*np.pi*10.0
    # simulate d2x + 2*lam*dx + w0^2 x = noise  via Euler (stable, small dt)
    dt = 1.0/fs
    x = np.zeros(T); v = np.zeros(T)
    drv = rng.standard_normal(T) * (w0**2) * dt
    for i in range(1, T):
        v[i] = v[i-1] + (-2*lam*v[i-1] - w0**2*x[i-1])*dt + drv[i]
        x[i] = x[i-1] + v[i]*dt
    rho_spec = spectral_cosine_moment(x, fs)
    xc = x - x.mean()
    r1 = np.corrcoef(xc[:-1], xc[1:])[0, 1]
    print(f"  lam={lam}: sample rho1={r1:.4f}  spectral rho1={rho_spec:.4f}  "
          f"gamma_ident={-fs*np.log(max(rho_spec,1e-12)):.4f}  "
          f"carrier_pred(f0=10Hz)={-fs*np.log(np.cos(2*np.pi*10/fs)):.4f}")

print()
print("="*70)
print("CASE C: SAME oscillators + 8-12 Hz Butterworth bandpass (the 'remedy')")
print("  filter order 4, passband center 10 Hz  =>  identity predicts")
print(f"  gamma -> {-fs*np.log(np.cos(2*np.pi*10/fs)):.4f} s^-1 for ALL lambda")
b, a_ = butter(4, [8/(fs/2), 12/(fs/2)], btype='band')
for lam in [0.5, 2.0, 8.0]:
    w0 = 2*np.pi*10.0
    dt = 1.0/fs
    x = np.zeros(T); v = np.zeros(T)
    drv = rng.standard_normal(T) * (w0**2) * dt
    for i in range(1, T):
        v[i] = v[i-1] + (-2*lam*v[i-1] - w0**2*x[i-1])*dt + drv[i]
        x[i] = x[i-1] + v[i]*dt
    xf = filtfilt(b, a_, x)
    rho_spec = spectral_cosine_moment(xf, fs)
    gamma_id = -fs*np.log(max(rho_spec, 1e-12))
    xc = xf - xf.mean()
    r1 = np.corrcoef(xc[:-1], xc[1:])[0, 1]
    gamma_sample = -fs*np.log(max(abs(r1), 1e-12))
    print(f"  lam={lam}: bandpassed  spectral gamma={gamma_id:.4f}  "
          f"sample-rho gamma={gamma_sample:.4f}   (identity target {-fs*np.log(np.cos(2*np.pi*10/fs)):.4f})")
