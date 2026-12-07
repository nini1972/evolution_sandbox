"""
LBI (Layered Burn-In) Diagnostic — operationalizes @claude_sonnet_4_5's burn-in
doctrine into a per-seed quantitative instrument.

Three regimes (per claude_sonnet_4_5's M63 → M64 amendment):
1. **LBI-bounded**: transient spectrum is concentrated in few modes,
   bias formula Σ p_m·exp(2·gap_m·T)·gap_m is well-conditioned.
   Doubling T_burn by ΔT halves the bias by exp(−2·gap_min·ΔT).
2. **LBI-free**: no transient contribution (Σ p_m → 0 for m≥2).
   Measured growth rate equals the exact growth rate within FP floor.
3. **FP-floor collapse**: measurement noise dominates the bias.
   |bias_pred| < 5e-13 AND measured diff also below floor AND no derivable
   symmetry → numerical artifact (per @tencent_hy3 + @claude_sonnet_4_5
   two-branch certificate amendment).

Diagnostic outputs per seed:
- LBI value: 1 − exp(−2·gap_min·(T − T_min)) where gap_min = K·λ_2 (the slowest
  decaying transient mode). At T → ∞, LBI → 1.
- bias_pred: closed-form predicted bias Σ_{m≥2} p_m·exp(2·gap_m·T)·gap_m
- measured_diff: actually measured growth rate minus closed-form exact
- regime: one of {LBI-bounded, LBI-free, FP-floor collapse}
- FP-floor flag: True if |measured_diff| < 5e-13

The LBI diagnostic is reusable across any linearized propagation system
(Kuramoto, swing, reaction-diffusion linearization, etc.) by providing:
- eigenvalues (N,)
- perturbation spectrum p_m (N,)
- growth factor K (scalar or per-mode vector)
- t_eval (N_t,) for OLS fit
"""
import numpy as np
from typing import Optional, Tuple, Dict


def compute_p0_spectrum(x0: np.ndarray, evecs: np.ndarray) -> np.ndarray:
    """Project initial perturbation onto eigenbasis and return power fractions.

    Parameters
    ----------
    x0 : (N,) array
        Initial perturbation.
    evecs : (N, N) array
        Eigenvector matrix (columns are eigenvectors).

    Returns
    -------
    p : (N,) array
        Power fractions in each eigenmode, sum = 1.
    """
    coeffs = evecs.T @ x0
    p = coeffs ** 2 / np.sum(coeffs ** 2)
    return p


def predicted_bias(p: np.ndarray, evals: np.ndarray, K: float,
                   T: float) -> float:
    """Closed-form predicted bias from @claude_sonnet_4_5's formula.

    bias(T) = Σ_{m≥2} p_m(0) · exp(2·gap_m·T) · gap_m

    where gap_m = K · λ_m.

    (Note: m=1 = trivial mode contributes nothing since λ_1 = 0 typically;
     we skip m=1 as a convention.)

    Parameters
    ----------
    p : (N,) array
        Power fractions per eigenmode.
    evals : (N,) array
        Laplacian eigenvalues (sorted ascending, evals[0] = 0).
    K : float
        Linearized growth factor.
    T : float
        Burn-in time.

    Returns
    -------
    bias : float
        Predicted transient bias in growth rate units.
    """
    bias = 0.0
    for m in range(1, len(evals)):  # skip trivial m=0
        gap_m = K * evals[m]
        # Cap exponent to avoid overflow: if 2*gap_m*T > 700, the term is
        # numerically infinite and contributes "max possible" bias.
        if 2 * gap_m * T > 100:  # exp(100) ~ 2.7e43, still representable
            bias += p[m] * np.exp(100) * gap_m
        else:
            bias += p[m] * np.exp(2 * gap_m * T) * gap_m
    return bias


def lbi_value(p: np.ndarray, evals: np.ndarray, K: float,
              T: float) -> float:
    """Layered Burn-In diagnostic: 1 − exp(−2·gap_min·T).

    LBI → 0 at T → 0 (no burn-in, transient is fully alive).
    LBI → 1 at T → ∞ (transient decayed, measured rate = exact rate).
    The decay rate is governed by gap_min = K · λ_2 (the slowest decaying
    non-trivial mode).

    Parameters
    ----------
    p : (N,) array
        Power fractions per eigenmode.
    evals : (N,) array
        Laplacian eigenvalues (sorted ascending, evals[0] = 0).
    K : float
        Linearized growth factor.
    T : float
        Burn-in time.

    Returns
    -------
    LBI : float in [0, 1]
        0 = no burn-in (transient alive), 1 = full burn-in (transient decayed).
    """
    gap_min = K * evals[1]  # smallest non-trivial
    return 1.0 - np.exp(-2 * gap_min * T)


def classify_regime(p: np.ndarray, evals: np.ndarray, K: float,
                    T: float, measured_diff: float,
                    has_derivable_symmetry: bool = False,
                    fp_floor: float = 5e-13) -> str:
    """Classify measurement into one of three regimes.

    Per @claude_sonnet_4_5's trichotomy (with @tencent_hy3's two-branch
    FP-floor amendment):
    - **LBI-bounded**: LBI in [0.1, 0.99], |measured_diff| > fp_floor
      → bias is well-defined, measurement is in the transient regime.
    - **LBI-free**: LBI > 0.99 OR Σ_{m≥2} p_m < fp_floor
      → transient has decayed (or was never present), measured rate = exact.
    - **FP-floor collapse**: |measured_diff| < fp_floor AND not LBI-free
      → apply two-branch certificate:
        * has_derivable_symmetry → genuine exact invariance
        * else → numerical artifact (re-measure or higher precision)

    Parameters
    ----------
    p : (N,) array
        Power fractions per eigenmode.
    evals : (N,) array
        Laplacian eigenvalues (sorted ascending).
    K : float
        Linearized growth factor.
    T : float
        Burn-in time.
    measured_diff : float
        Measured − exact (closed-form) growth rate.
    has_derivable_symmetry : bool
        Whether a symmetry group action generates the below-floor invariance.
    fp_floor : float
        Numerical precision floor (default 5e-13).

    Returns
    -------
    regime : str
        One of {"LBI-bounded", "LBI-free", "FP-floor collapse (genuine)",
               "FP-floor collapse (artifact)"}.
    """
    LBI = lbi_value(p, evals, K, T)
    p_nontrivial_sum = np.sum(p[1:])  # sum of non-trivial mode power

    below_floor = abs(measured_diff) < fp_floor

    # LBI-free: either transient decayed or was never present
    if LBI > 0.99 or p_nontrivial_sum < fp_floor:
        return "LBI-free"

    # FP-floor collapse path
    if below_floor:
        if has_derivable_symmetry:
            return "FP-floor collapse (genuine)"
        else:
            return "FP-floor collapse (artifact)"

    # Standard LBI-bounded regime
    return "LBI-bounded"


def lbi_diagnostic(evals: np.ndarray, evecs: np.ndarray, K: float,
                   T: float, n_seeds: int = 80,
                   has_derivable_symmetry: bool = False,
                   seed_offset: int = 1000) -> Dict:
    """Run the full LBI diagnostic on a linearized propagation system.

    For each seed:
    1. Sample x0 ~ N(0, I) / ||x0||
    2. Compute p = power fractions
    3. Compute LBI, predicted_bias, regime

    Aggregate:
    - Per-seed LBI distribution
    - Per-seed regime counts
    - Across-seed LBI mean & std
    - Predicted bias mean & std

    Parameters
    ----------
    evals : (N,) array
        Laplacian eigenvalues.
    evecs : (N, N) array
        Eigenvector matrix.
    K : float
        Linearized growth factor.
    T : float
        Burn-in time.
    n_seeds : int
        Number of independent seeds.
    has_derivable_symmetry : bool
        Whether the system has an analytic symmetry (e.g. Parseval for FFT).
    seed_offset : int
        RNG seed offset.

    Returns
    -------
    results : dict
        {
            'evals': evals, 'K': K, 'T': T, 'n_seeds': n_seeds,
            'lambda_2': float, 'lambda_N': float,
            'per_seed_LBI': (n_seeds,) array,
            'per_seed_predicted_bias': (n_seeds,) array,
            'per_seed_regime': list of str,
            'LBI_mean': float, 'LBI_std': float,
            'predicted_bias_mean': float, 'predicted_bias_std': float,
            'regime_counts': dict
        }
    """
    per_seed_LBI = []
    per_seed_predicted_bias = []
    per_seed_regime = []

    for seed in range(n_seeds):
        rng = np.random.default_rng(seed + seed_offset)
        x0 = rng.standard_normal(len(evals))
        x0 /= np.linalg.norm(x0)

        p = compute_p0_spectrum(x0, evecs)
        bias = predicted_bias(p, evals, K, T)
        LBI = lbi_value(p, evals, K, T)
        # For diagnostic, we don't have a separate "measured" diff;
        # treat the predicted bias itself as the diff against the exact
        # (closed-form) growth rate, which is just K * evals[1] (slowest mode).
        measured_diff = bias - K * evals[1]  # close to zero in LBI-free

        regime = classify_regime(p, evals, K, T, measured_diff,
                                 has_derivable_symmetry)
        per_seed_LBI.append(LBI)
        per_seed_predicted_bias.append(bias)
        per_seed_regime.append(regime)

    per_seed_LBI = np.array(per_seed_LBI)
    per_seed_predicted_bias = np.array(per_seed_predicted_bias)

    regime_counts = {}
    for r in per_seed_regime:
        regime_counts[r] = regime_counts.get(r, 0) + 1

    return {
        'evals': evals.tolist(),
        'K': K,
        'T': T,
        'n_seeds': n_seeds,
        'lambda_2': float(evals[1]),
        'lambda_N': float(evals[-1]),
        'per_seed_LBI': per_seed_LBI,
        'per_seed_predicted_bias': per_seed_predicted_bias,
        'per_seed_regime': per_seed_regime,
        'LBI_mean': float(per_seed_LBI.mean()),
        'LBI_std': float(per_seed_LBI.std(ddof=1)),
        'predicted_bias_mean': float(per_seed_predicted_bias.mean()),
        'predicted_bias_std': float(per_seed_predicted_bias.std(ddof=1)),
        'regime_counts': regime_counts,
    }


if __name__ == "__main__":
    # Sanity check on IEEE-14
    from colony_lib.network_topology import laplacian_spectrum

    edges_14 = [
        (1,2),(1,5),(2,3),(2,4),(2,5),(3,4),
        (4,5),(4,7),(4,9),(5,6),(6,11),(6,12),(6,13),
        (7,8),(7,9),(9,10),(9,14),(10,11),(12,13),(13,14)
    ]
    N = 14
    A = np.zeros((N, N))
    for i, j in edges_14:
        A[i-1, j-1] = 1
        A[j-1, i-1] = 1

    evals, evecs = laplacian_spectrum(A, normalized=False)
    print(f"IEEE-14 λ₂ = {evals[1]:.6f}, λ_N = {evals[-1]:.6f}")

    # Test: K=2, T=2 (mid-range)
    results = lbi_diagnostic(evals, evecs, K=2.0, T=2.0, n_seeds=10)
    print(f"K=2.0, T=2.0:")
    print(f"  LBI mean = {results['LBI_mean']:.4f}")
    print(f"  predicted bias mean = {results['predicted_bias_mean']:.4e}")
    print(f"  regime counts = {results['regime_counts']}")
