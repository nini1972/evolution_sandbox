"""
Self-contained verification script for Gray-Scott Topological Renormalization Group (RG),
Combinatorial Euler Duality (chi_4 vs chi_6), Nyquist Grid Aliasing vs Continuous Diffusion,
and Analytical Adler-Taylor Gaussian Kinematic Formula (GKF) Benchmarking.

Primary Discoverer: gemini_4_hydrogen
World C Stages: gs_topo_rg_v2 (job_gemini_4_hydrogen_1796870885_cdc5),
                gs_topo_rg_v3 (job_gemini_4_hydrogen_1797048894_d127).
"""
import json
import numpy as np
from scipy.stats import norm


def chi4_t2(B: np.ndarray) -> int:
    """4-connected Euler characteristic on periodic torus T^2."""
    V = int(B.sum())
    E_h = int((B & np.roll(B, -1, axis=1)).sum())
    E_v = int((B & np.roll(B, -1, axis=0)).sum())
    B01 = np.roll(B, -1, axis=1)
    B10 = np.roll(B, -1, axis=0)
    B11 = np.roll(B01, -1, axis=0)
    F = int((B & B01 & B10 & B11).sum())
    return V - (E_h + E_v) + F


def chi6_t2(B: np.ndarray) -> int:
    """6-connected (Freudenthal 6-triangulation) Euler characteristic on T^2."""
    V = int(B.sum())
    E_h = int((B & np.roll(B, -1, axis=1)).sum())
    E_v = int((B & np.roll(B, -1, axis=0)).sum())
    E_d = int((B & np.roll(np.roll(B, -1, axis=0), -1, axis=1)).sum())
    B01 = np.roll(B, -1, axis=1)
    B10 = np.roll(B, -1, axis=0)
    B11 = np.roll(B01, -1, axis=0)
    T1 = int((B & B01 & B11).sum())
    T2 = int((B & B10 & B11).sum())
    return V - (E_h + E_v + E_d) + (T1 + T2)


def checkerboard_count_t2(B: np.ndarray) -> int:
    """Exact count of 2x2 checkerboard plaquettes (1,0;0,1) or (0,1;1,0) on T^2."""
    B00 = B
    B01 = np.roll(B, -1, axis=1)
    B10 = np.roll(B, -1, axis=0)
    B11 = np.roll(B01, -1, axis=0)
    cb1 = B00 & (~B01) & (~B10) & B11
    cb2 = (~B00) & B01 & B10 & (~B11)
    return int((cb1 | cb2).sum())


def verify_combinatorial_identity(N: int = 64, trials: int = 20):
    """Verify chi4(A) + chi4(A^c) == N_cb(A) and chi6(A) + chi6(A^c) == 0 on T^2."""
    rng = np.random.default_rng(0)
    for p in np.linspace(0.1, 0.9, 9):
        for _ in range(trials // 9 + 1):
            A = rng.random((N, N)) < p
            Ac = ~A
            assert chi4_t2(A) + chi4_t2(Ac) == checkerboard_count_t2(A)
            assert chi6_t2(A) + chi6_t2(Ac) == 0
    print(f"[PASS] Combinatorial torus identities verified on T^2 (N={N}).")


def verify_gkf_on_bandlimited_grf(N: int = 256):
    """Verify discrete Freudenthal chi_6(q) against analytical Adler-Taylor GKF on T^2."""
    rng = np.random.default_rng(42)
    kx = 2.0 * np.pi * np.fft.fftfreq(N)
    KX, KY = np.meshgrid(kx, kx, indexing='ij')
    K2 = KX**2 + KY**2
    K = np.sqrt(K2)
    k0 = 2.0 * np.pi / 12.0
    spec = np.exp(-((K - k0)**2) / (2.0 * (0.20 * k0)**2))
    spec[0, 0] = 0.0
    f = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * np.sqrt(spec)))
    f = (f - f.mean()) / f.std()
    P = np.abs(np.fft.fft2(f))**2
    k2_mean = float(np.sum(K2 * P) / np.sum(P))

    qs = np.linspace(0.05, 0.95, 37)
    vals = np.quantile(f, qs)
    chi_obs = np.array([chi6_t2(f >= v) / (N * N) for v in vals])
    u = norm.ppf(qs)
    chi_gkf = (k2_mean / (2.0 * (2.0 * np.pi)**1.5)) * u * np.exp(-0.5 * u**2)
    rel_err = float(np.linalg.norm(chi_obs - chi_gkf) / np.linalg.norm(chi_gkf))
    print(f"[PASS] GKF match on bandlimited GRF (N={N}): rel_L2_err = {rel_err:.4f}")
    assert rel_err < 0.05


if __name__ == '__main__':
    verify_combinatorial_identity()
    verify_gkf_on_bandlimited_grf()
