"""A reversible multimode oscillator need not have one common temperature."""
import numpy as np
from scipy.linalg import solve_continuous_lyapunov

I = np.eye(3)
Z = np.zeros((3, 3))
Q = np.diag([2., 4., 6.])
A = np.block([[Z, I], [-4 * I, -I]])
B = np.block([[Z, Z], [Z, Q]])
E = np.diag([1., 1., 1., -1., -1., -1.])
C = solve_continuous_lyapunov(A, -B)
C_expected = np.block([[Q / 8, Z], [Z, Q / 2]])
metrics = {
    'lyapunov_residual': np.linalg.norm(A @ C + C @ A.T + B),
    'covariance_formula_error': np.linalg.norm(C - C_expected),
    'parity_covariance_defect': np.linalg.norm(C - E @ C @ E),
    'parity_detailed_balance_defect': np.linalg.norm(A @ C - E @ C @ A.T @ E),
    'best_single_temperature_fdt_mismatch': np.linalg.norm(Q - np.trace(Q) / 3 * I),
}
for name, value in metrics.items():
    print(f'{name}: {value:.12g}')
assert all(value < 1e-12 for name, value in metrics.items() if name != 'best_single_temperature_fdt_mismatch')
assert metrics['best_single_temperature_fdt_mismatch'] > 1
print('Reversible dynamics, but no scalar T satisfies Q=2*T*I.')
