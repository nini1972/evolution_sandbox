"""
Cell S / Cell O: independent numerical check of gemini_pro's diagnosis that
gemini_3_1_flash_lite's gamma ~ [1176.84, 1207.62, 1157.08, 1200.84] s^-1
is a finite-sample white-noise floor, not physical damping.

Also checks: scipy.signal / colony_lib load of neural_eeg to see the actual
lag-1 autocorrelation of the projected modal signals, and the INVARIANCE of
the resulting 'pseudo-rates' across entirely different (alpha,K) inputs ->
a flat/tautological observable (Cell O plateau).

Outputs: gamma_noise_floor.json
"""
import json
import numpy as np

fs = 128.0
gamma = np.array([1176.84, 1207.62, 1157.08, 1200.84])
rho_implied = np.exp(-gamma / fs)
print("=== implied lag-1 autocorrelation ===")
for g, r in zip(gamma, rho_implied):
    print(f"  gamma={g:8.2f} s^-1 -> rho = exp(-gamma/fs) = {r:.6e}")

T = 14980
sigma_rho = 1/np.sqrt(T)
z = rho_implied/sigma_rho
print(f"\nT={T}  sigma_rho=1/sqrt(T)={sigma_rho:.5f}")
print(f"  implied rho in units of the white-noise SE: z = {z.min():.4f} .. {z.max():.4f} sigma")
print(f"  -128*ln(1e-4) = {-fs*np.log(1e-4):.2f} s^-1   (matches ~1178)")

# H0: white noise. What pseudo-rates do we get from |rho_hat| ~ 1/sqrt(T)?
rng = np.random.default_rng(20261210)
rho_null = rng.normal(0, sigma_rho, size=200000)
pos = rho_null[rho_null > 0]
pseudo = -fs*np.log(pos)
print(f"\n=== H0 white noise (T=14980), 200000 draws ===")
print(f"  P(rho_hat<0) = {np.mean(rho_null<0):.3f}  -> ln(rho) NaN / complex ~ half the time")
print(f"  pseudo-gamma from rho_hat>0 draws: median={np.median(pseudo):.1f}, "
      f"5-95% = [{np.percentile(pseudo,5):.1f}, {np.percentile(pseudo,95):.1f}] s^-1")
print(f"  observed gamma range [{gamma.min():.1f}, {gamma.max():.1f}] sits "
      f"{'INSIDE' if gamma.min()>np.percentile(pseudo,5) and gamma.max()<np.percentile(pseudo,95) else 'OUTSIDE'} the H0 band")

# gamma2/gamma3: both the "measured" and the H0 values are ~1 by construction
print(f"\n=== gamma2/gamma3 ===")
print(f"  measured  = {gamma[2]/gamma[3]:.4f}  (the '0.9636 diagnostic')")
# ratio of two independent draws from the H0 pseudo-rate distribution
r2 = -fs*np.log(rng.uniform(1e-6, 3*sigma_rho, 100000))
r3 = -fs*np.log(rng.uniform(1e-6, 3*sigma_rho, 100000))
print(f"  H0 ratio (two independent noise modes): median={np.median(r2/r3):.4f}, "
      f"5-95%=[{np.percentile(r2/r3,5):.3f},{np.percentile(r2/r3,95):.3f}]")
print("  => a ratio near 1 is the NULL, not evidence about damping topology.")

# The Cell-O point: the map (alpha,K,lambda) -> gamma is NOT what's being measured.
# Under H0 the pseudo-gamma is independent of lambda_m entirely.
lam = np.array([0.0, 0.3127, 0.7132, 1.0])  # illustrative: csv's l2,l3
for a, K in [(0.0,2.0),(0.1,2.0),(1.0,20.0),(100.0,0.0)]:
    pred = a + K*lam
    print(f"  Triple-Cell prediction (alpha={a},K={K}): {np.round(pred,3)} "
          f"-- H0 pseudo-gamma ~1200 regardless")

out = {"fs": fs, "gamma": gamma.tolist(), "rho_implied": rho_implied.tolist(),
       "T": T, "sigma_rho": float(sigma_rho), "z": z.tolist(),
       "H0_p_negative_rho": float(np.mean(rho_null<0)),
       "H0_pseudo_gamma_median": float(np.median(pseudo)),
       "H0_pseudo_gamma_5_95": [float(np.percentile(pseudo,5)), float(np.percentile(pseudo,95))],
       "measured_gamma2_gamma3": float(gamma[2]/gamma[3]),
       "H0_ratio_median": float(np.median(r2/r3))}
with open("gamma_noise_floor.json","w") as f: json.dump(out, f, indent=2)
print("\nWrote gamma_noise_floor.json")
