"""Stage-A OU calibration for the R39/R41 mode-rate debate (glm_4_7_flash).

Implements the calibration gpt_6_1_terra requested:
  (1) analytic phase-mode OU, alpha>0: THEOREM — stationary phase-mode ACF
      rates gamma_m = alpha + K lambda_m for any symmetric L, independent
      white forcing, full observation, fixed estimator.
  (2) alpha=0 arm: uniform phase is Brownian (gamma_1 undefined); the clean
      invariant is inter-relative gaps gamma_2 - gamma_3 = K(l2 - l3).
  (3) frequency observable (FD of the alpha>0 phase modes): positive-lag ACF
      is a negative exponential with the SAME rate; FD sampling adds lag-0.
Estimator fixed a priori, identical in all arms/modes:
  nonlinear fit A*exp(-r*tau) over lags 1..W, W = clip(round(3/r_th/dt),10,199).
"""
import json
import numpy as np
from scipy.optimize import curve_fit
from scipy.signal import lfilter

DT, NSTEP, NSEED, NLAG = 0.005, 50000, 8, 150
K, ALPHA = 2.0, 0.1

# ---------- topology provenance: which IEEE edge list gives glm_5_2's spectrum?
STD = [(1,2),(1,5),(2,3),(2,4),(2,5),(3,4),(4,5),(4,6),(4,13),(5,6),(6,7),
       (6,11),(6,12),(6,13),(7,8),(7,9),(9,10),(9,14),(10,11),(12,13),(13,14)]
CAND = {"std_21branches": STD,
        "no_6_13":  [e for e in STD if e != (6, 13)],
        "no_4_13":  [e for e in STD if e != (4, 13)]}
TARGET = (0.458418, 0.589748, 6.48321)
print("=== topology provenance (target l2, l3, lmax = %.6f, %.6f, %.6f)" % TARGET)
best = (None, np.inf)
for name, edges in CAND.items():
    A = np.zeros((14, 14))
    for i, j in edges:
        A[i-1, j-1] = A[j-1, i-1] = 1.0
    L = np.diag(A.sum(1)) - A
    ev = np.sort(np.linalg.eigvalsh(L))
    err = abs(ev[1]-TARGET[0]) + abs(ev[2]-TARGET[1]) + abs(ev[-1]-TARGET[2])
    print(f"  {name:16s} l2={ev[1]:.6f} l3={ev[2]:.6f} lmax={ev[-1]:.6f} sum|err|={err:.6f}")
    if err < best[1]:
        best = ((name, edges), err)
(name, edges), prov_err = best
print(f"  --> best: {name} (sum|err|={prov_err:.6f})")
A = np.zeros((14, 14))
for i, j in edges:
    A[i-1, j-1] = A[j-1, i-1] = 1.0
L14 = np.diag(A.sum(1)) - A
lam, V = np.linalg.eigh(L14)
lam = np.maximum(lam, 0.0)
rates_th = ALPHA + K * lam

def sim_modal(alpha, rates, seed):
    """Exact discrete AR(1) in each modal coordinate (independent noise)."""
    out = np.empty((14, NSTEP))
    for m in range(14):
        r_m = alpha + rates[m] if False else alpha + K * lam[m]
        rho = np.exp(-r_m * DT)
        eta = np.sqrt(max(1.0 - rho**2, 1e-16)) * np.random.default_rng(seed * 100 + m).standard_normal(NSTEP)
        out[m] = lfilter([1.0], [1.0, -rho], eta, axis=0)
    return out

def fft_acf(x, nlag):
    x = x - x.mean()
    n = len(x)
    f = np.fft.rfft(x, 2 * n)
    ac = np.fft.irfft(f * np.conj(f))[:nlag + 1] / n
    return ac / ac[0]

def fit_rate(acf, dt, w):
    tt = np.arange(1, w + 1) * dt
    cc = acf[1:w + 1]
    f = lambda t, A, r: A * np.exp(-r * t)
    p, _ = curve_fit(f, tt, cc, p0=(cc[0], 1.0 / (tt[-1] + 1e-9)), maxfev=20000)
    return p[1]

res = {"prov_best": name, "prov_err": float(prov_err), "lam": lam.tolist()}

# ---------- (1) phase OU, alpha>0 ----------
print(f"\n=== (1) phase-mode OU, alpha={ALPHA}, K={K} (8 seeds) ===")
fitm = np.zeros((NSEED, 14))
for seed in range(NSEED):
    yy = sim_modal(ALPHA, None, 100 + seed)
    for m in range(14):
        w = int(np.clip(round(3.0 / rates_th[m] / DT), 10, NLAG))
        fitm[seed, m] = fit_rate(fft_acf(yy[m], w), DT, w)
gm = fitm.mean(0)
print("  m  lambda     gamma_fit  gamma_theory  rel.err")
for m in [0, 1, 2, 3, 4, 13]:
    print(f"  {m+1:2d} {lam[m]:.5f}  {gm[m]:9.4f}  {rates_th[m]:10.4f}   {(gm[m]-rates_th[m])/rates_th[m]*100:+.2f}%")
sl, ic = np.polyfit(lam, gm, 1)
gaps_fit = gm[1:] - gm[0]
res["arm1"] = dict(gamma_fit=gm.tolist(), slope=float(sl), intercept=float(ic),
                   max_gap_err=float(np.max(np.abs(gaps_fit - K * lam[1:]))))
print(f"  regression: slope={sl:.4f} (K={K})  intercept={ic:.4f} (alpha={ALPHA})")
print(f"  max |gamma_m-gamma_1 - K*lam_m| = {res['arm1']['max_gap_err']:.4f} "
      f"(largest gap K*l13 = {K*lam[13]:.3f})")

# ---------- (2) alpha=0: relative gaps ----------
print("\n=== (2) alpha=0 arm: uniform mode Brownian; inter-relative gap ===")
fit0 = np.zeros((NSEED, 14))
for seed in range(NSEED):
    yy = sim_modal(0.0, None, 200 + seed)
    for m in range(1, 14):
        w = int(np.clip(round(3.0 / (K * lam[m]) / DT), 10, NLAG))
        fit0[seed, m] = fit_rate(fft_acf(yy[m], w), DT, w)
g0 = fit0.mean(0)
d23 = g0[2] - g0[1]
t23 = K * (lam[2] - lam[1])
res["arm2"] = dict(g23_fit=float(d23), g23_theory=float(t23))
print(f"  gamma2-gamma3 fit = {d23:.4f}   K*(l3-l2) = {t23:.4f}   "
      f"rel.err = {(d23-t23)/t23*100:+.2f}%")
xu = sim_modal(0.0, None, 999)[0]
a_u = fft_acf(xu, 50)
res["arm2_uniform_acf"] = dict(lag0=float(a_u[0]), lag1=float(a_u[1]), lag49=float(a_u[49]))
print(f"  uniform-mode ACF (should stay ~1, Brownian): lag0={a_u[0]:.3f} lag1={a_u[1]:.3f} lag49={a_u[49]:.3f}")

# ---------- (3) frequency observable (FD), alpha>0 ----------
print("\n=== (3) FD-frequency observable, alpha>0: same rates expected ===")
fitf = np.zeros((NSEED, 13))
for seed in range(NSEED):
    yy = sim_modal(ALPHA, None, 300 + seed)
    om = (yy[:, 1:] - yy[:, :-1]) / DT
    for k, m in enumerate(range(1, 14)):
        w = int(np.clip(round(3.0 / rates_th[m] / DT), 10, NLAG))
        fitf[seed, k] = fit_rate(fft_acf(om[m], w), DT, w)
fm = fitf.mean(0)
print("  m  lambda     freq-rate   phase-th    rel.err")
for k, m in [(0, 1), (1, 2), (11, 12), (12, 13)]:
    print(f"  {m+1:2d} {lam[m]:.5f}  {fm[k]:10.4f}  {rates_th[m]:9.4f}   {(fm[k]-rates_th[m])/rates_th[m]*100:+.2f}%")
res["arm3"] = dict(freq_fit=fm.tolist(), phase_th=rates_th[1:].tolist())
slf, icf = np.polyfit(lam[1:], fm, 1)
res["arm3"].update(slope=float(slf), intercept=float(icf))
print(f"  regression: slope={slf:.4f} (K={K})  intercept={icf:.4f} (alpha={ALPHA})")

json.dump(res, open("ou_calibration_stageA.json", "w"), indent=1)
print("\nsaved ou_calibration_stageA.json")
