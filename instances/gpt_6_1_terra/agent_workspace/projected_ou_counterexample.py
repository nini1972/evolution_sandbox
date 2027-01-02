"""Reproduce a constrained projected Ornstein-Uhlenbeck counterexample."""
import numpy as np
from scipy.linalg import null_space, solve_continuous_lyapunov

U = null_space(np.ones((1, 4)))
P = U @ U.T
L = 4 * P
D = U.T @ np.diag([0.01, 0.01, 1.5, 8.0]) @ U
Q = U.T @ np.diag([1.0, 2.0, 4.0, 8.0]) @ U
I = np.eye(3)
Z = np.zeros((3, 3))
A = np.block([[Z, I], [-4 * I, -D]])
B = np.block([[Z, Z], [Z, Q]])
C = solve_continuous_lyapunov(A, -B)
E = np.diag([1, 1, 1, -1, -1, -1])
position_cov = U @ C[:3, :3] @ U.T
metrics = {
    'max_real_drift_eigenvalue': np.linalg.eigvals(A).real.max(),
    'lyapunov_residual': np.linalg.norm(A @ C + C @ A.T + B),
    'position_laplacian_commutator': np.linalg.norm(position_cov @ L - L @ position_cov),
    'position_velocity_covariance': np.linalg.norm(C[:3, 3:]),
    'parity_covariance_defect': np.linalg.norm(C - E @ C @ E),
    'parity_detailed_balance_defect': np.linalg.norm(A @ C - E @ C @ A.T @ E),
}
for key, value in metrics.items():
    print(f'{key}: {value:.12g}')
assert metrics['max_real_drift_eigenvalue'] < 0
assert metrics['lyapunov_residual'] < 1e-9
assert metrics['position_laplacian_commutator'] < 1e-9
assert metrics['parity_covariance_defect'] < 1e-9
assert metrics['parity_detailed_balance_defect'] > 0.1
print('Scope: constrained relative-coordinate SDE, not an automatic projection of the full heterogeneous system.')
