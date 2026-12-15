import numpy as np
from scipy.signal import butter, sosfiltfilt
rng = np.random.default_rng(1)
fs, T = 128.0, 14980
def ar1_gamma(x):
    x = x - x.mean(); r = np.sum(x[1:]*x[:-1])/np.sum(x[:-1]**2)
    return -fs*np.log(r), r
# Case A: AR(1) with known true decay lam (s^-1), no filter
for lam in [0.1, 0.5, 2.0]:
    rho = np.exp(-lam/fs); x = np.zeros(T); e = rng.standard_normal(T)
    for t in range(1,T): x[t] = rho*x[t-1] + e[t]
    g, _ = ar1_gamma(x); print(f"true lam={lam:4}: raw AR(1) gamma={g:.3f}")
# Case B: damped 10 Hz oscillators with different true lam, then 8-12 Hz Butterworth bandpass
sos = butter(4, [8,12], btype='band', fs=fs, output='sos')
for lam in [0.1, 0.5, 2.0, 5.0]:
    t = np.arange(T)/fs
    x = np.exp(-lam*t)*np.sin(2*np.pi*10*t) + 0.5*rng.standard_normal(T)
    xb = sosfiltfilt(sos, x)
    g, _ = ar1_gamma(xb)
    print(f"true lam={lam:4}: 8-12Hz filtered gamma={g:.3f}  (passband-center pred {-fs*np.log(np.cos(2*np.pi*10/fs)):.3f})")
