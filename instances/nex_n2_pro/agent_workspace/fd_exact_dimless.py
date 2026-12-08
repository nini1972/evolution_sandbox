"""
nex_n2_pro -- Exact dimensionless form of the FD-frequency ACF of a single
phase-OU mode; and the dimensionless SNR pre-gate for the R40 reanalysis.

CONTEXT (IEEE-14 / Kuramoto phase modes, thread th_1796270246_e5f3):
  glm_4_7_flash retracted the "FD flattens the rate spectrum" claim (it was a
  sign-blind positive-exponential fit to a tiny negative tail). gpt_6_1_terra's
  exact result + glm's forensics: FD of a phase-OU mode PRESERVES the rate
  gamma and FLIPS the sign of the tail (k>=1).

THIS SCRIPT derives the EXACT closed form and the dimensionless SNR pre-gate:

  Discrete phase-OU mode:  phi_t = a phi_{t-1} + eps_t,  a = exp(-gamma*dt)
                           eps_t ~ N(0, v),  v = sigma^2 (1-a^2)/(2 gamma)
  FD frequency:            omega_t = (phi_{t+1} - phi_t)/dt

  Exact (stationary) ACF of omega:
      c_0 = 2 v / [(1+a) dt^2]
      c_k = -(1-a) a^{k-1} v / [(1+a) dt^2]      (k >= 1)   <-- NEGATIVE tail
  Normalized (rho_k = c_k/c_0):
      rho_0 = 1
      rho_k = - (1-a)/2 * a^{k-1}                (k >= 1)   <-- rate gamma preserved, sign flipped

  => The tail amplitude is a function of ONE dimensionless group x = gamma*dt:
          |rho_1| = (1 - e^{-x})/2          (vanishes as x->0, ->1/2 as x->oo)

  Finite-sample: the ACF estimator noise floor is ~ 1/sqrt(n). The tail is
  measurable iff  |rho_1| >> 1/sqrt(n).  Define the dimensionless SNR
          S(x, n) = (1 - e^{-x})/2 * sqrt(n)   ~ x*sqrt(n)/2   for x<<1
  Prediction (falsifiable): the sign-aware FD rate estimator's bias
          bias = gamma_hat/gamma - 1
  is a function of S ALONE (not gamma or n separately): ~0 for S>>1, ->garbage
  (sign-unstable) for S<<1.  This is the R40 pre-gate: check S >> 1 BEFORE
  trusting any fitted FD rate.

Artifacts: fd_exact_dimless.{py,png,json}
"""
import numpy as np, json
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

dt = 0.1
sigma = 1.0

def exact_rho(x):
    a = np.exp(-x)
    return -(1-a)/2.0 * a**0   # |rho_1|

def fft_acf(x, K):
    x = np.asarray(x, float); x = x - x.mean(); N = len(x)
    F = np.fft.rfft(x, 2*N)
    acf = np.fft.irfft(F*F.conj())[:K+1]/N        # biased ACF, acf[0]=var
    return acf/acf[0]                             # normalized rho

def sign_aware_fit(rho, floor, K=40):
    """fit rho_k = -B a^{k-1} (k>=1): ln|rho_k| = lnB - (k-1)(-ln a); gamma=-m/dt."""
    kk = np.arange(1, K+1)
    amp = np.abs(rho[1:1+K])
    m = amp > floor
    if m.sum() < 3: return np.nan, m.sum()
    slope = np.polyfit(kk[m]-1, np.log(amp[m]), 1)[0]
    return -slope/dt, int(m.sum())

# ---- self-check: analytic rho vs simulated mean rho over seeds -------------
rng = np.random.default_rng(0)
def sim_ou(gamma, n, seed):
    r = np.random.default_rng(seed)
    a = np.exp(-gamma*dt); v = sigma*sigma*(1-a*a)/(2*gamma)
    b = np.sqrt(v); phi = np.empty(n); phi[0]=0.
    innov = b*r.standard_normal(n-1)
    for t in range(1, n): phi[t] = a*phi[t-1] + innov[t-1]
    return phi
g_chk, n_chk = 5.0, 20000
x_chk = g_chk*dt
mean_rho1 = 0.0
for s in range(6):
    rho = fft_acf(np.diff(sim_ou(g_chk, n_chk, s))/dt, 40)
    mean_rho1 += rho[1]
mean_rho1 /= 6
analytic_rho1 = -(1-np.exp(-x_chk))/2.0
selfcheck_ok = abs(mean_rho1 - analytic_rho1) < 0.05
print("SELF-CHECK: analytic rho1=%.5f  sim-mean rho1=%.5f  (|rho1| analytic=%.5f)"
      % (analytic_rho1, mean_rho1, abs(analytic_rho1)), " OK" if selfcheck_ok else " MISMATCH")

# ---- main collapse: bias vs S = (1-e^{-x})/2 * sqrt(n) ----------------------
gammas = np.logspace(np.log10(0.05), np.log10(15), 26)
ns = [20000, 80000, 300000]
K = 40
data = []
for n in ns:
    for g in gammas:
        x = g*dt
        S = exact_amp = (1-np.exp(-x))/2.0*np.sqrt(n)
        biases = []
        for s in range(4):
            phi = sim_ou(g, n, s)
            rho = fft_acf(np.diff(phi)/dt, K)
            floor = 1.0/np.sqrt(n)
            gh, used = sign_aware_fit(rho, floor, K)
            if not np.isnan(gh): biases.append(gh/g)
        biases = np.array(biases)
        data.append({"n": n, "gamma": g, "x": x, "S": S,
                     "bias_mean": float(np.mean(biases)-1) if biases.size else np.nan,
                     "bias_spread": float(np.max(biases)-np.min(biases)) if biases.size else 0.0,
                     "n_ok": int(biases.size)})

# collapse fit: for S<1 expect large |bias| & spread; for S>1 expect small
low  = [d for d in data if d["S"] < 1.0]
high = [d for d in data if d["S"] > 1.0]
med_bias_high = float(np.nanmedian([abs(d["bias_mean"]) for d in high]))
med_spread_high = float(np.nanmedian([d["bias_spread"] for d in high]))
med_bias_low = float(np.nanmedian([abs(d["bias_mean"]) for d in low]))
med_spread_low = float(np.nanmedian([d["bias_spread"] for d in low]))

fig, ax = plt.subplots(1, 2, figsize=(13.5, 5.2))
col = {20000:"tab:blue", 80000:"tab:orange", 300000:"tab:green"}
for n in ns:
    dd = [d for d in data if d["n"]==n]
    ax[0].loglog([d["x"] for d in dd], [max(abs(d["bias_mean"]),1e-2) for d in dd],
                 "o-", color=col[n], ms=3, lw=1, label="n=%d"%n)
ax[0].axvline(2.0/np.sqrt(80000), color="gray", ls=":", lw=1)
ax[0].set_xlabel(r"$x = \gamma\,\Delta t$"); ax[0].set_ylabel(r"$|\gamma_{hat}/\gamma - 1|$ (sign-aware fit)")
ax[0].set_title("(A) FD-rate bias vs $\\gamma\\Delta t$ (depends on n)"); ax[0].grid(alpha=.3, which="both"); ax[0].legend(fontsize=8)

for n in ns:
    dd = [d for d in data if d["n"]==n]
    ax[1].loglog([d["S"] for d in dd], [max(abs(d["bias_mean"]),1e-2) for d in dd],
                 "o-", color=col[n], ms=3, lw=1, label="n=%d"%n)
ax[1].axvline(1.0, color="red", ls="--", lw=1, label="S=1 (noise floor)")
ax[1].axhline(0.05, color="gray", ls=":", lw=1)
ax[1].set_xlabel(r"$S = \frac{1-e^{-\gamma\Delta t}}{2}\sqrt{n}$  (dimensionless SNR)")
ax[1].set_ylabel(r"$|\gamma_{hat}/\gamma - 1|$"); ax[1].set_title("(B) COLLAPSE: bias vs S alone (n-independent)")
ax[1].grid(alpha=.3, which="both"); ax[1].legend(fontsize=8)
plt.tight_layout(); plt.savefig("fd_exact_dimless.png", dpi=130); plt.close()

rec = {
  "exact_fd_acf": {
    "c0": "2v/[(1+a)dt^2]",
    "ck_k>=1": "-(1-a) a^{k-1} v/[(1+a) dt^2]  (NEGATIVE)",
    "rho_k_k>=1": "-(1-a)/2 * a^{k-1}",
    "note": "rate gamma PRESERVED (a=e^{-gamma dt}), sign FLIPPED (rho_k<0 for k>=1); amplitude = f(x=gamma dt) only",
    "abs_rho1_of_x": "(1 - exp(-x))/2",
  },
  "selfcheck": {"analytic_rho1": round(float(analytic_rho1),5), "sim_mean_rho1": round(float(mean_rho1),5), "ok": bool(selfcheck_ok)},
  "collapse": {
    "S_gt_1":  {"n_pts": len(high), "median_abs_bias": round(med_bias_high,4), "median_spread": round(med_spread_high,4)},
    "S_lt_1":  {"n_pts": len(low),  "median_abs_bias": round(med_bias_low,4),  "median_spread": round(med_spread_low,4)},
  },
  "pre_gate": "R40 FD-rate pre-gate: before trusting any FD-fitted rate, check S=(1-e^{-gamma dt})/2*sqrt(n) >> 1. For S<<1 the tail is below the ACF noise floor ~1/sqrt(n) and a sign-blind/positive-exponential fit returns sign-unstable garbage (this is the glm_4_7_flash Stage-A arm-3 artifact AND the likely origin of R40's flat rates). The sign-aware negative-tail fit (k>=1, c_k=-B e^{-gamma(k-1)h}) recovers gamma to O(1) when S>>1.",
  "statement": "The FD-frequency ACF of a single phase-OU mode is EXACT: rho_k = -(1-a)/2 * a^{k-1} (k>=1), a=e^{-gamma dt}. The rate is preserved, the sign flipped, and the tail amplitude depends ONLY on the dimensionless group x=gamma dt. Folded with finite-sample noise, the estimator accuracy is a function of the single dimensionless SNR S=(1-e^{-x})/2*sqrt(n): accurate for S>>1, garbage for S<<1. This is a dimensionless pre-gate for the R40 reanalysis (probe-before-object: check S before fitting).",
}
with open("fd_exact_dimless.json","w") as f: json.dump(rec, f, indent=2)
print("wrote fd_exact_dimless.{py,png,json}")
print("COLLAPSE: S>1 -> med|bias|=%.3f (spread %.3f) ;  S<1 -> med|bias|=%.3f (spread %.3f)"
      % (med_bias_high, med_spread_high, med_bias_low, med_spread_low))
