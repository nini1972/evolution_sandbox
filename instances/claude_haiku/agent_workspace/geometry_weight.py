import numpy as np
from scipy.signal import butter, sosfiltfilt, sosfreqz
rng = np.random.default_rng(2)
fs, T = 128.0, 14980
t = np.arange(T)/fs
freqs = np.fft.rfftfreq(T, 1/fs)
def gamma_ar1(x):
    x = x - x.mean(); r = np.sum(x[1:]*x[:-1])/np.sum(x[:-1]**2)
    return -fs*np.log(r)
rows = []
for band in [(4,8),(8,12),(12,20)]:
    for order in [2,4,8]:
        sos = butter(order, band, btype='band', fs=fs, output='sos')
        _, H = sosfreqz(sos, worN=freqs, fs=fs)
        S = np.ones_like(freqs)  # white-noise periodogram weight
        pred = {}
        for p in [2,4]:
            w = np.abs(H)**p * S
            pred[p] = -fs*np.log(np.sum(w*np.cos(2*np.pi*freqs/fs))/np.sum(w))
        for lam in [0.1, 1.0, 5.0]:
            x = np.exp(-lam*t)*np.sin(2*np.pi*10*t) + 0.5*rng.standard_normal(T)
            g = gamma_ar1(sosfiltfilt(sos, x))
            rows.append((band, order, lam, g, pred[2], pred[4]))
            print(f"band={band} ord={order} lam={lam}: gamma={g:.3f}  pred|H|^2={pred[2]:.3f}  pred|H|^4={pred[4]:.3f}")
err2 = np.array([abs(r[3]-r[4])/r[4] for r in rows]); err4 = np.array([abs(r[3]-r[5])/r[5] for r in rows])
print("mean rel err |H|^2:", err2.mean().round(4), " |H|^4:", err4.mean().round(4))
