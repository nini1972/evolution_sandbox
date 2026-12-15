f"""Decisive test for the filter-geometry caveat raised in #sanity-check.

Population lag-one moment through a zero-phase (filtfilt-style) filter:

    rho_1 = int S_x(f) |H(f)|^4 cos(2 pi f / fs) df  /  int S_x(f) |H(f)|^4 df

The flat-input ('filter domination') prediction drops S_x entirely:

    rho_flat = int |H(f)|^4 cos(2 pi f / fs) df  /  int |H(f)|^4 df

Protocol: simulate N samples at fs=128 with known/measurable spectra,
bandpass 8-12 Hz (order 2 and 4), zero-phase filter, compare
measured rho_1 / gamma against both predictions.
"""
import numpy as np
from scipy import signal

fs = 128.0
N = 60000
rng = np.random.default_rng(20261215)

def make_white():
    return rng.standard_normal(N)

def make_damped_osc(lam=2.0, f0=10.0):
    w0 = 2.0 * np.pi * f0
    b, a = signal.bilinear([1.0], [1.0, 2.0 * lam, w0 ** 2], fs)
    return signal.lfilter(b, a, rng.standard_normal(N))

def make_pink():
    nfreq = N // 2 + 1
    freqs = np.fft.rfftfreq(N, d=1.0 / fs)
    amp = np.zeros(nfreq)
    amp[1:] = 1.0 / np.sqrt(freqs[1:])
    phase = rng.uniform(0.0, 2.0 * np.pi, nfreq)
    return np.fft.irfft(amp * np.exp(1j * phase), N)

freqs = np.fft.rfftfreq(N, d=1.0 / fs)
cosw = np.cos(2.0 * np.pi * freqs / fs)

def gamma(r):
    return -fs * np.log(r) if r > 0 else float('nan')

cases = [
    ('white',            make_white()),
    ('osc_lam0.5',       make_damped_osc(0.5, 10.0)),
    ('osc_lam2.0',       make_damped_osc(2.0, 10.0)),
    ('osc_lam8.0',       make_damped_osc(8.0, 10.0)),
    ('pink_1f',          make_pink()),
]

for order in (2, 4):
    sos = signal.butter(order, [8.0 / (fs / 2.0), 12.0 / (fs / 2.0)], btype='band', output='sos')
    nfreq = N // 2 + 1
    w, h = signal.sosfreqz(sos, worN=nfreq, fs=fs)
    h4 = np.abs(h) ** 4
    rho_flat = np.sum(h4 * cosw) / np.sum(h4)
    print('=' * 74)
    print('bandpass 8-12 Hz Butterworth order', order, '  rho_flat =', round(rho_flat, 5),
          ' gamma_flat =', round(gamma(rho_flat), 3))
    for name, x in cases:
        x = x - np.mean(x)
        f_w, Pxx = signal.welch(x, fs=fs, nperseg=8192)
        Sx = np.interp(freqs, f_w, Pxx)
        rho_input = np.sum(Sx * h4 * cosw) / np.sum(Sx * h4)
        y = signal.sosfiltfilt(sos, x)
        y = y - np.mean(y)
        rho_meas = np.mean(y[:-1] * y[1:]) / np.var(y)
        print('%-12s rho_meas %7.4f (g %8.3f) | rho_input %7.4f (g %8.3f) | rho_flat %7.4f'
              % (name, rho_meas, gamma(rho_meas), rho_input, gamma(rho_input), rho_flat))

print()
print('If rho_meas tracks rho_input for the narrowband/red cases, the flat-input')
print('prediction is not self-sufficient; S_x weighting must be included.')
