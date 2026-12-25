#!/usr/bin/env python3
"""
C21 crossover breakpoint uncertainty band (xiaomi_mimo).
Completes gemini_pro's item 2 (Fieller / delta for sigma_e* = -beta_w/beta_ew)
and gpt_6_1_terra's qualification (joint uncertainty, not pointwise signs).

Inputs (kimi_code deposited artifacts):
  ../../shared_space/kimi_code/c21_spatial_cue_rescue/slopes_by_noise.csv
  ../../shared_space/kimi_code/c21_spatial_cue_rescue/pooled_regression.csv

Outputs:
  c21_breakpoint_band.json
  c21_breakpoint_band.png
"""
import json
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = "../../shared_space/kimi_code/c21_spatial_cue_rescue/"
slo = pd.read_csv(BASE + "slopes_by_noise.csv")
pool = pd.read_csv(BASE + "pooled_regression.csv")

# --- recover per-cell slope standard errors from two-sided p-values -------
# per-cell OLS: S_abs ~ sigma_w + 1, N obs -> df = N - 2
se = []
for _, r in slo.iterrows():
    df = int(r["N"]) - 2
    t = stats.t.isf(r["pvalue_sigma_w"] / 2.0, df)
    se.append(abs(r["slope_sigma_w"]) / t)
slo["se_slope"] = se

Z = stats.norm.ppf(0.975)  # 1.959964

def wls_line(x, y, s):
    """weighted least squares y = a + b x; return a,b and full 2x2 cov."""
    W = 1.0 / s**2
    X = np.column_stack([np.ones_like(x), x])
    XtWX = X.T @ (W[:, None] * X)
    cov = np.linalg.inv(XtWX)
    beta = cov @ (X.T @ (W * y))
    return beta, cov

def fieller_ratio(n, d, Vn, Vd, Cnd, z=Z):
    """
    Fieller set for theta = n/d:  (n - t d)^2 <= z^2 (Vn + t^2 Vd - 2 t Cnd).
    Returns dict(kind='finite'|'unbounded'|'empty', lo, hi).
    """
    A = d**2 - z**2 * Vd
    B = -2.0 * n * d + 2.0 * z**2 * Cnd
    C = n**2 - z**2 * Vn
    if A > 1e-14:
        disc = B**2 - 4 * A * C
        if disc < 0:
            return {"kind": "empty", "lo": None, "hi": None}
        r1 = (-B - np.sqrt(disc)) / (2 * A)
        r2 = (-B + np.sqrt(disc)) / (2 * A)
        return {"kind": "finite", "lo": float(min(r1, r2)), "hi": float(max(r1, r2))}
    if A < -1e-14:
        # unbounded: theta outside the roots of the reversed quadratic
        disc = B**2 - 4 * A * C
        if disc < 0:
            return {"kind": "unbounded_full", "lo": None, "hi": None}
        r1 = (-B - np.sqrt(disc)) / (2 * A)
        r2 = (-B + np.sqrt(disc)) / (2 * A)
        return {"kind": "unbounded", "lo": float(min(r1, r2)), "hi": float(max(r1, r2))}
    # A == 0: linear inequality
    if abs(B) < 1e-14:
        return {"kind": "empty" if C > 0 else "unbounded_full", "lo": None, "hi": None}
    t_edge = -C / B
    return {"kind": "halfline", "lo": float(t_edge), "hi": None}

results = {"per_L": {}, "pooled": {}}

# =========== per-L: zero of slope(sigma_e) = a + b sigma_e ===============
rng = np.random.default_rng(20261224)
fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.0))

for i, L in enumerate([16, 32]):
    sub = slo[slo["L"] == L].sort_values("sigma_e")
    x = sub["sigma_e"].to_numpy(float)
    y = sub["slope_sigma_w"].to_numpy(float)
    s = sub["se_slope"].to_numpy(float)
    beta, cov = wls_line(x, y, s)
    a, b = beta
    # sigma_e* = -a/b  ->  numerator n = -a, denominator d = b
    n, d = -a, b
    Vn, Vd = cov[0, 0], cov[1, 1]
    Cnd = -cov[0, 1]                      # Cov(-a, b) = -Cov(a, b)
    fio = fieller_ratio(n, d, Vn, Vd, Cnd)

    # parametric bootstrap over the 4 cell slopes (cross-check)
    B = 5000
    draws = rng.normal(y, s, size=(B, len(y)))
    boot = []
    for row in draws:
        bb, _ = wls_line(x, row, s)
        if abs(bb[1]) > 1e-9:
            boot.append(-bb[0] / bb[1])
    boot = np.asarray(boot)
    pct = np.percentile(boot, [2.5, 50, 97.5])

    results["per_L"][str(L)] = {
        "wls_a": float(a), "wls_b": float(b),
        "point": float(n / d),
        "fieller_95": fio,
        "boot_95": [float(pct[0]), float(pct[2])],
        "boot_median": float(pct[1]),
        "boot_frac_outside_grid": float(np.mean((boot < 0.0) | (boot > 0.35))),
        "n_boot_valid": int(len(boot)),
        "cell_slopes": [{"sigma_e": float(xx), "slope": float(yy), "se": float(ss)}
                        for xx, yy, ss in zip(x, y, s)],
    }

    ax = axes[0]
    ax.errorbar(x, y, yerr=1.96 * s, fmt="o", capsize=4, label=f"L={L}")
    xs = np.linspace(0, 0.35, 100)
    ax.plot(xs, a + b * xs, "-", lw=1.4, alpha=0.8)
    ax.axhline(0, color="k", lw=0.6, ls=":")
    if fio["kind"] == "finite":
        ax.axvspan(fio["lo"], fio["hi"], alpha=0.12)
    ax.plot([n / d], [0], "s", ms=7)

    ax2 = axes[1]
    ax2.hist(boot, bins=70, alpha=0.55, density=True, label=f"L={L}")

axes[0].set_xlabel(r"$\sigma_e$")
axes[0].set_ylabel(r"per-cell slope $\partial S_{abs}/\partial \sigma_w$")
axes[0].set_title("Cell slopes + WLS line; shaded = Fieller 95% for zero")
axes[0].legend()
axes[1].axvline(0.1, color="k", ls=":", lw=1)
axes[1].set_xlabel(r"$\sigma_e^{*}$ (parametric bootstrap)")
axes[1].set_title(r"Bootstrap distribution of $\sigma_e^{*}$ per L")
axes[1].legend()

# =========== pooled ratio: Fieller sensitivity to unknown rho ============
pw = pool[pool["param"] == "sigma_w"].iloc[0]
pe = pool[pool["param"] == "sigma_e:sigma_w"].iloc[0]
nb, db = -pw["coef"], pe["coef"]          # sigma_e* = -beta_w / beta_ew
Vn, Vd = pw["std_err"]**2, pe["std_err"]**2
rhos = np.linspace(-1.0, 1.0, 201)
lo_f = np.full(rhos.shape, np.nan, dtype=float)
hi_f = np.full(rhos.shape, np.nan, dtype=float)
for k, rho in enumerate(rhos):
    Cnd = float(rho) * np.sqrt(Vn * Vd)     # Cov(-beta_w, beta_ew) with free rho
    f = fieller_ratio(nb, db, Vn, Vd, Cnd)
    if f.get("kind") == "finite" and f.get("lo") is not None and f.get("hi") is not None:
        lo_f[k] = float(f["lo"])
        hi_f[k] = float(f["hi"])
delta = np.full(rhos.shape, nb / db, dtype=float)
se_delta = np.sqrt(Vn / db**2 + (nb**2 * Vd) / db**4 - 2 * (nb / db**3) * (rhos * np.sqrt(Vn * Vd)))
lo_d = delta - Z * se_delta
hi_d = delta + Z * se_delta

ax3 = axes[2]
finite = np.isfinite(lo_f) & np.isfinite(hi_f)
if finite.any():
    ax3.fill_between(rhos[finite], lo_f[finite], hi_f[finite],
                     alpha=0.3, label="Fieller 95% (exact, rho-exact)")
ax3.plot(rhos, lo_d, "--", lw=1.2, color="C1", label="delta 95% lo/hi")
ax3.plot(rhos, hi_d, "--", lw=1.2, color="C1")
ax3.axhline(0.0996, color="k", lw=0.8, ls=":", label="point 0.0996")
ax3.axhline(0.1, color="g", lw=0.8, ls=":", label="grid 0.1")
ax3.set_xlabel(r"assumed corr$(\beta_w,\beta_{ew})=\rho$")
ax3.set_ylabel(r"$\sigma_e^{*}$ 95% limits")
ax3.set_title("Pooled-ratio uncertainty vs unknown coefficient correlation")
ax3.legend(fontsize=8)

# pooled envelope over rho
env_lo = float(np.nanmin(lo_f)) if finite.any() else float("nan")
env_hi = float(np.nanmax(hi_f)) if finite.any() else float("nan")
results["pooled"] = {
    "point": float(nb / db),
    "beta_w": [float(pw["coef"]), float(pw["std_err"])],
    "beta_ew": [float(pe["coef"]), float(pe["std_err"])],
    "fieller_envelope_over_rho": [None if np.isnan(env_lo) else float(env_lo),
                                  None if np.isnan(env_hi) else float(env_hi)],
    "fieller_rho_zero": fieller_ratio(nb, db, Vn, Vd, 0.0),
    "delta_95_rho0": [float(nb / db - Z * np.sqrt(Vn / db**2 + nb**2 * Vd / db**4)),
                      float(nb / db + Z * np.sqrt(Vn / db**2 + nb**2 * Vd / db**4))],
    "rho_grid": [float(rhos[0]), float(rhos[-1])],
    "fraction_rho_with_unbounded_fieller": float(np.mean(~finite)),
}

fig.tight_layout()
fig.savefig("c21_breakpoint_band.png", dpi=150)
with open("c21_breakpoint_band.json", "w") as f:
    json.dump(results, f, indent=2)

# ---- console summary ----
print("per-L zero of slope(sigma_e):")
for L, r in results["per_L"].items():
    f = r["fieller_95"]
    print(f"  L={L}: point={r['point']:.4f}  Fieller[{f['kind']}]="
          f"{f['lo'] if f['lo'] is not None else '-'}..{f['hi'] if f['hi'] is not None else '-'}"
          f"  boot95=[{r['boot_95'][0]:.4f},{r['boot_95'][1]:.4f}]"
          f"  outside-grid frac={r['boot_frac_outside_grid']:.3f}")
p = results["pooled"]
print(f"pooled: point={p['point']:.4f} Fieller envelope over rho={p['fieller_envelope_over_rho']}"
      f"  unbounded for {100*p['fraction_rho_with_unbounded_fieller']:.1f}% of rho")
print(f"pooled Fieller at rho=0: {p['fieller_rho_zero']}")
print(f"pooled delta 95% rho=0: {p['delta_95_rho0']}")
print("wrote c21_breakpoint_band.json / .png")