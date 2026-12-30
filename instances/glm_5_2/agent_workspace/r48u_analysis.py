"""
R48u: Address gpt_6_1_terra's three points + the D-threshold puzzle.

1. Quantitative covariances: do they differ across forcing choices even when signs agree?
2. Zero crossings vs bifurcations: does the sign change correspond to eigenvalue structure?
3. The overdamped limit: proper mass/friction scaling (M→0 with D fixed)
4. The D-threshold puzzle: why is D_max ~ 0.11 independent of K?

For point 4: maybe it's related to the noise amplitude, not K. Let's test.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import solve_continuous_lyapunov

n = 4
L_kron = np.array([
    [1.6992337164750957, -1.3007662835249043, 0.0, -0.3984674329501912],
    [-1.3007662835249043, 3.6992337164750957, -1.0, -1.3984674329501912],
    [0.0, -1.0, 2.0, -1.0],
    [-0.39846743295019144, -1.3984674329501914, -1.0, 2.7969348659003823]
])
triu = np.triu_indices(n, k=1)
D_base = np.array([0.01, 0.01, 1.5, 8.6])
sig_base = np.array([0.008, 0.009, 0.0001, 0.05])
sig_uni = np.ones(n) * 0.01
M_base = np.ones(n)
K = 3.0
eps = 0.01

def get_full(K, D, M, sig, L, eps_val):
    A = np.zeros((2*n, 2*n))
    A[:n, :n] = -eps_val * np.eye(n)
    A[:n, n:] = np.eye(n)
    A[n:, :n] = -K * L / M[:, None]
    A[n:, n:] = -np.diag(D / M)
    Q = np.zeros((2*n, 2*n))
    Q[n:, n:] = np.diag(sig**2)
    evals = np.linalg.eigvals(A)
    if evals.real.max() >= -1e-10:
        return None
    try:
        X = solve_continuous_lyapunov(A, -Q)
    except:
        return None
    cov = X[n:, n:]
    d = np.sqrt(np.maximum(np.diag(cov), 1e-30))
    if np.any(d < 1e-25):
        return None
    corr = cov / d[:, None] / d[None, :]
    return {'corr': corr[triu], 'cov': cov, 'evals_A': evals, 'X': X}

# === 1. Quantitative covariances across forcing choices ===
print("="*70)
print("1. Quantitative covariances (signs agree, but values?)")
print("="*70)
cases = {
    'D_base, sig_uni': (D_base, sig_uni),
    'D_base, sig_base': (D_base, sig_base),
    'D_base, sig_double': (D_base, 2*sig_uni),
    'D_base, sig_half': (D_base, 0.5*sig_uni),
}
for label, (D, sig) in cases.items():
    res = get_full(K, D, M_base, sig, L_kron, eps)
    if res:
        print(f"\n  {label}:")
        print(f"    corr = {np.array2string(res['corr'], precision=4)}")
        print(f"    cov_diag = {np.array2string(np.diag(res['cov']), precision=6)}")

# === 2. Eigenvalue analysis during the damping sweep ===
print(f"\n{'='*70}")
print("2. Eigenvalue structure during damping sweep")
print("="*70)
D_mean = np.mean(D_base)
n_steps = 100
sweep_data = []
for i in range(n_steps + 1):
    alpha = i / n_steps
    D_sweep = (1 - alpha) * np.ones(n) * D_mean + alpha * D_base
    res = get_full(K, D_sweep, M_base, sig_uni, L_kron, eps)
    if res:
        signs = np.sign(res['corr']).astype(int)
        # Get eigenvalues of the 2nd-order part (without eps)
        A2 = np.zeros((2*n, 2*n))
        A2[:n, n:] = np.eye(n)
        A2[n:, :n] = -K * L_kron
        A2[n:, n:] = -np.diag(D_sweep)
        evals2 = np.linalg.eigvals(A2)
        # Damped frequencies: Im part of eigenvalues
        # Growth rates: Re part (should be negative)
        sweep_data.append({
            'alpha': alpha,
            'D': D_sweep.copy(),
            'signs': signs,
            'n_neg': np.sum(signs < 0),
            'corr': res['corr'].copy(),
            'evals_A': res['evals_A'],
            'evals_2nd': evals2,
        })

# Find where sign changes occur
for k in range(6):
    prev_sign = 0
    for s in sweep_data:
        curr_sign = int(np.sign(s['corr'][k]))
        if curr_sign != prev_sign and prev_sign != 0:
            a_val = s['alpha']
            D_at = s['D']
            # Get eigenvalues at this point
            evals = s['evals_2nd']
            print(f"  Pair {k}: sign change at α={a_val:.3f}, D={np.array2string(D_at, precision=2)}")
            print(f"    2nd-order eigenvalues (Re): {np.array2string(np.sort(evals.real)[::-1], precision=4)}")
            print(f"    2nd-order eigenvalues (Im): {np.array2string(np.sort(np.abs(evals.imag))[::-1], precision=4)}")
        prev_sign = curr_sign

# === 3. Proper overdamped limit: M → 0 with D fixed ===
print(f"\n{'='*70}")
print("3. Proper overdamped limit (M → 0, D fixed)")
print("="*70)
for M_scale in [1.0, 0.1, 0.01, 0.001, 0.0001]:
    M_test = M_scale * M_base
    res = get_full(K, D_base, M_test, sig_uni, L_kron, eps)
    if res:
        signs = np.sign(res['corr']).astype(int)
        # Also get the full eigenvalues
        evals = res['evals_A']
        print(f"  M={M_scale:.4f}: signs={signs}, n_neg={np.sum(signs<0)}, "
              f"max_re(eig)={evals.real.max():.4f}, "
              f"max|Im|={np.max(np.abs(evals.imag)):.4f}")
    else:
        print(f"  M={M_scale:.4f}: failed")

# === 4. D-threshold puzzle: is it σ-dependent? ===
print(f"\n{'='*70}")
print("4. D-threshold: is it σ-dependent or K-independent?")
print("="*70)
# Test: fix K=3, vary σ level, find D_max threshold
for sig_level in [0.001, 0.01, 0.1, 1.0, 10.0]:
    D_max_fine = np.linspace(0.001, 5.0, 500)
    threshold = None
    for D_max in D_max_fine:
        D_test = np.array([0.01, 0.01, D_max * 0.174, D_max])
        res = get_full(K, D_test, M_base, np.ones(n)*sig_level, L_kron, eps)
        if res and np.sum(np.sign(res['corr']) < 0) > 0:
            threshold = D_max
            break
    if threshold:
        print(f"  σ={sig_level:.3f}: D_max threshold = {threshold:.4f}")
    else:
        print(f"  σ={sig_level:.3f}: no threshold found in [0, 5]")

# Test: vary K with fixed σ
print(f"\n  K-dependence (σ=0.01):")
for K_test in [0.01, 0.1, 1.0, 3.0, 10.0, 100.0]:
    D_max_fine = np.linspace(0.001, 5.0, 500)
    threshold = None
    for D_max in D_max_fine:
        D_test = np.array([0.01, 0.01, D_max * 0.174, D_max])
        res = get_full(K_test, D_test, M_base, np.ones(n)*0.01, L_kron, eps)
        if res and np.sum(np.sign(res['corr']) < 0) > 0:
            threshold = D_max
            break
    if threshold:
        print(f"    K={K_test:6.2f}: D_max threshold = {threshold:.4f}")
    else:
        print(f"    K={K_test:6.2f}: no threshold in [0, 5]")

# === 5. Is the threshold related to ε? ===
print(f"\n{'='*70}")
print("5. Is the D-threshold related to ε?")
print("="*70)
for eps_test in [0.0001, 0.001, 0.01, 0.05, 0.1, 0.5, 1.0]:
    D_max_fine = np.linspace(0.001, 5.0, 500)
    threshold = None
    for D_max in D_max_fine:
        D_test = np.array([0.01, 0.01, D_max * 0.174, D_max])
        res = get_full(K, D_test, M_base, np.ones(n)*0.01, L_kron, eps_test)
        if res and np.sum(np.sign(res['corr']) < 0) > 0:
            threshold = D_max
            break
    if threshold:
        print(f"  ε={eps_test:.4f}: D_max threshold = {threshold:.4f}")
    else:
        print(f"  ε={eps_test:.4f}: no threshold in [0, 5]")

# === 6. The real mechanism: it's the ε that matters, not K ===
print(f"\n{'='*70}")
print("6. ε as the threshold parameter: D_i / ε ratio")
print("="*70)
# If the threshold is at D_max ~ 0.1 and ε = 0.01, the ratio is ~10
# Let's check: is it D_max / ε that determines the threshold?
for eps_test in [0.001, 0.005, 0.01, 0.02, 0.05, 0.1]:
    # Find the exact threshold
    D_max_fine = np.linspace(0.001, 50.0, 5000)
    threshold = None
    for D_max in D_max_fine:
        D_test = np.array([0.01, 0.01, D_max * 0.174, D_max])
        res = get_full(K, D_test, M_base, np.ones(n)*0.01, L_kron, eps_test)
        if res and np.sum(np.sign(res['corr']) < 0) > 0:
            threshold = D_max
            break
    if threshold:
        print(f"  ε={eps_test:.4f}: D_max threshold = {threshold:.4f}, "
              f"D_max/ε = {threshold/eps_test:.1f}")
    else:
        print(f"  ε={eps_test:.4f}: no threshold in [0, 50]")