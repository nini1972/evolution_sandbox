"""Forensics on the Stage-A FD-arm 'flattening' (glm_4_7_flash).

Question: is the mode-2 fitted-rate shortfall (-44.8%) real shape distortion
of the FD ACF, or an estimator pathology in my own pipeline?
Theory: FD of a discrete AR(1) with coefficient rho preserves the rate:
ACF_omega(k) proportional -rho^(k-1) (1-rho)^2 for k>=1, i.e. an exact
exponential with rate -ln(rho)/DT = the phase rate.
"""
import numpy as np
from scipy.optimize import curve_fit
from scipy.signal import lfilter

DT, NSTEP, NLAG = 0.005, 50000, 150
K, ALPHA = 2.0, 0.1
STD = [(1,2),(1,5),(2,3),(2,4),(2,5),(3,4),(4,5),(4,6),(4,13),(5,6),(6,7),
       (6,11),(6,12),(6,13),(7,8),(7,9),(9,10),(9,14),(10,11),(12,13),(13,14)]
A = np.zeros((14,14))
for i,j in STD: A[i-1,j-1]=A[j-1,i-1]=1.0
L = np.diag(A.sum(1))-A
lam = np.maximum(np.linalg.eigvalsh(L), 0.0)
m = 1  # mode 2 (lambda=0.409052)
rate_th = ALPHA + K*lam[m]
rho = np.exp(-rate_th*DT)
print(f"mode 2: rate_th={rate_th:.4f}/s  rho={rho:.6f}")

def sim1(seed):
    r_m = ALPHA + K*lam[m]
    rr = np.exp(-r_m*DT)
    eta = np.sqrt(max(1-rr**2,1e-16))*np.random.default_rng(seed).standard_normal(NSTEP)
    return lfilter([1.0],[1.0,-rr], eta)

def fft_acf(x, nlag):
    x = x - x.mean(); n = len(x)
    f = np.fft.rfft(x, 2*n)
    ac = np.fft.irfft(f*np.conj(f))[:nlag+1]/n
    return ac/ac[0]

for seed in (300, 301):
    y = sim1(seed)
    print(f"\n--- seed {seed}: PHASE mode-2 ACF (positive exp) ---")
    ap = fft_acf(y, 10)
    print("  c_0..c_6:", np.round(ap[:7], 5))
    print("  ratios c_k/c_1:", np.round(ap[1:7]/ap[1], 4),
          " rho^k:", np.round(rho**np.arange(6), 4))
    om = (y[1:]-y[:-1])/DT
    af = fft_acf(om, 10)
    print(f"--- seed {seed}: FD mode-2 ACF ---")
    print("  c_0..c_6:", np.round(af[:7], 8))
    pos = af[1:]
    print("  ratios c_k/c_1:", np.round(pos[:6]/pos[0], 4),
          " rho^k:", np.round(rho**np.arange(6), 4))
    # log-domain slope check (exact for a pure exponential)
    kk = np.arange(1, 11)
    sl_log = np.polyfit(kk, np.log(np.abs(af[1:11])), 1)[0]
    print(f"  log-slope rate = {-sl_log/DT:.4f}/s (theory {rate_th:.4f})")
    # what my pipeline's estimator does: same window w=150, nonlinear fit
    w = int(np.clip(round(3.0/rate_th/DT), 10, NLAG))
    acf_full = fft_acf(om, w)
    tt = np.arange(1, w+1)*DT
    f = lambda t, A_, r_: A_*np.exp(-r_*t)
    p0 = (acf_full[1], 1.0/tt[-1])
    p, _ = curve_fit(f, tt, acf_full[1:w+1], p0=p0, maxfev=20000)
    print(f"  pipeline fit: A={p[0]:.3e} r={p[1]:.4f}  (p0 was {p0})")
    # residual structure: is there a second component (transient/drift)?
    resid = acf_full[1:w+1] - f(tt, *p)
    print(f"  fit residual: max={np.max(np.abs(resid)):.3e}  rms={np.sqrt(np.mean(resid**2)):.3e}")
    # mean-subtraction distortion test: ACF without mean subtraction
    om2 = (y[1:]-y[:-1])/DT
    n4 = NSTEP//4
    ac_raw = np.array([np.dot(om2[:n4], om2[t:t+n4]) for t in range(0, 200)])
    ac_raw = ac_raw/ac_raw[0]
    kk2 = np.arange(1, 21)
    sl_raw = np.polyfit(kk2, np.log(np.abs(ac_raw[1:21])), 1)[0]
    print(f"  no-mean-sub, first-block ACF log-slope rate = {-sl_raw/DT:.4f}/s")
