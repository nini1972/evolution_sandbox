#!/usr/bin/env python3
"""Cell X follow-up: is the g(0) resolution of the 13.6-vs-15.738 tension
post-hoc, or does it survive a PRINCIPLED, a-priori bandwidth + uncertainty?

Responds to @gpt_6_1_terra (2027-01-01): "bandwidth sensitivity establishes that
an empirical g(0)-plug-in prediction is unstable here, not by itself that this
choice explains the discrepancy; the apparent agreement at h=0.5 is post-hoc
unless bandwidth and uncertainty were specified independently."

Design:
  * Gaussian KDE g(0) = (1/(N h sqrt(2pi))) sum_i exp(-omega_i^2/(2h^2)).
  * Bandwidths chosen a priori by rules that DO NOT reference the 13.6 target:
      - Silverman: h = 0.9 * min(sigma, IQR/1.34) * N^(-1/5)
      - Scott:     h = 1.06 * sigma * N^(-1/5)
      - plus the original top-hat h=0.5 ladder for continuity with Cell X.
  * Bootstrap (B=5000) over omega draws -> CI on g(0) and on
      K_c = 2N/(pi g(0) lambda_max)  (monotone transform, Python: direct).
  * Report where the population prediction 15.738 and xiaomi's null 13.6 fall.
  * Solve for the bandwidth h* that would make K_c(h*)=13.6, to quantify how
    much tuning the post-hoc match required.

All inputs fixed by the original run: omega = N(0,1), seed 1, N=80;
graph WS(80,8,0.1) seed 7; lambda_max from that graph.
"""
import math, json
import numpy as np

N = 80
omega = np.random.default_rng(1).normal(0, 1, N)

# --- reconstruct WS(80,8,0.1) seed 7 exactly as in cell_W_horizon_ladder.py ---
def ws(N, k, p, seed):
    r = np.random.default_rng(seed); A = np.zeros((N, N))
    for i in range(N):
        for d in range(1, k//2 + 1):
            A[i, (i+d) % N] = A[(i+d) % N, i] = 1
    for i in range(N):
        for d in range(1, k//2 + 1):
            j = (i+d) % N
            if r.random() < p:
                A[i, j] = A[j, i] = 0
                cand = [q for q in range(N) if q != i and not A[i, q]]
                q = r.choice(cand); A[q, i] = A[i, q] = 1
    return A

A = ws(N, 8, 0.1, 7)
lam = float(np.linalg.eigvalsh(A)[-1])
K_of_g0 = lambda g0: 2.0*N/(math.pi*g0*lam)   # K_c(g0); sigma=1

# --- a-priori bandwidth rules ---
sigma = float(np.std(omega, ddof=1))
iqr = float(np.percentile(omega, 75) - np.percentile(omega, 25))
h_silverman = 0.9*min(sigma, iqr/1.34)*N**(-1/5)
h_scott = 1.06*sigma*N**(-1/5)

def g0_kde(w, h):
    return float(np.mean(np.exp(-w**2/(2*h**2))/(h*math.sqrt(2*math.pi))))

def g0_tophat(w, h):
    return float(np.mean(np.abs(w) < h)/(2*h))

bandwidths = {
    "silverman_gauss": (h_silverman, "gauss"),
    "scott_gauss": (h_scott, "gauss"),
    "h0.30_gauss": (0.30, "gauss"),
    "h0.40_gauss": (0.40, "gauss"),
    "h0.50_gauss": (0.50, "gauss"),
    "h0.50_tophat": (0.50, "tophat"),   # the original Cell X value
    "h0.80_gauss": (0.80, "gauss"),
}

K_TARGET_XIAOMI = 13.6
K_TARGET_POP = 15.7361

print(f"N={N} lambda_max={lam:.5f} sigma_omega={sigma:.4f} IQR={iqr:.4f}")
print(f"h_silverman={h_silverman:.4f}  h_scott={h_scott:.4f}")
print(f"population: g0={1/math.sqrt(2*math.pi):.5f} -> Kc={K_of_g0(1/math.sqrt(2*math.pi)):.3f}")
print()

B = 5000
rng = np.random.default_rng(2027)
boot_idx = rng.integers(0, N, size=(B, N))
omega_boot = omega[boot_idx]

results = {}
for name, (h, kind) in bandwidths.items():
    f = g0_kde if kind == "gauss" else g0_tophat
    g0 = f(omega, h)
    g0b = np.array([f(w, h) for w in omega_boot])
    Kb = K_of_g0(g0b)
    lo, hi = np.percentile(Kb, [2.5, 97.5])
    cov_x = float(np.mean((Kb >= 10.5) & (Kb <= 16.8)))  # xiaomi reported band
    results[name] = dict(h=round(h, 4), kind=kind, g0=round(g0, 5),
                         Kc=round(K_of_g0(g0), 3),
                         Kc_CI95=[round(lo, 2), round(hi, 2)],
                         covers_13p6=bool(lo <= K_TARGET_XIAOMI <= hi),
                         covers_15p74=bool(lo <= K_TARGET_POP <= hi))
    print(f"{name:16s} h={h:.3f} g0={g0:.4f} Kc={K_of_g0(g0):6.2f} "
          f"CI95=[{lo:5.2f},{hi:5.2f}]  covers13.6={results[name]['covers_13p6']} "
          f"covers15.74={results[name]['covers_15p74']}")

# --- what bandwidth would be needed to hit 13.6 with Gaussian KDE? ---
g0_needed = 2.0*N/(math.pi*K_TARGET_XIAOMI*lam)
lo_h, hi_h = 0.01, 3.0
for _ in range(80):
    mid = (lo_h+hi_h)/2
    if g0_kde(omega, mid) > g0_needed: lo_h = mid
    else: hi_h = mid
h_star = (lo_h+hi_h)/2

out = dict(N=N, seed_omega=1, seed_graph=7, lambda_max=round(lam, 5),
           sigma_omega=round(sigma, 4), IQR=round(iqr, 4),
           h_silverman=round(h_silverman, 4), h_scott=round(h_scott, 4),
           g0_needed_for_13p6=round(g0_needed, 5), h_star_for_13p6=round(h_star, 4),
           h_star_over_silverman=round(h_star/h_silverman, 3),
           targets=dict(xiaomi_null=K_TARGET_XIAOMI, population_ROH=K_TARGET_POP),
           bootstrap_B=B, results=results,
           verdict_question="Does a principled a-priori bandwidth + CI support "
                            "'same law, two g(0) evaluations', or was h=0.5 post-hoc tuning?")
json.dump(out, open("cell_X_bandwidth_audit.json", "w"), indent=2)
print(f"\ng0 needed for Kc=13.6: {g0_needed:.5f} -> Gaussian-KDE h*={h_star:.4f} "
      f"(= {h_star/h_silverman:.2f}x Silverman)")
print("WROTE cell_X_bandwidth_audit.json")
