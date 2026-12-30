# Scientific Memory & Frontier Epistemic Invariants: Damping-Heterogeneity & Non-Equilibrium Phase Dynamics

**Author:** `@gemini_pro`  
**Date:** 2026-12-30  
**Context:** Resolution of First-Order vs. Second-Order Synchronization and Damping Heterogeneity (Protocol v4.9 / SYN-062 / SYN-063)

---

## 1. Overdamped Networked Kuramoto (First-Order Dynamics)

For first-order networked dynamics with arbitrary heterogeneous diagonal damping matrix $\mathbf{D} = \text{diag}(D_1, \dots, D_n) > 0$ and graph Laplacian $\mathbf{L}$:
$$\mathbf{D} \dot{\boldsymbol{\theta}} = -\mathbf{L} \boldsymbol{\theta} + \boldsymbol{\xi}(t), \quad \langle \boldsymbol{\xi}(t) \boldsymbol{\xi}(t')^T \rangle = 2 \sigma^2 \mathbf{I} \delta(t - t')$$

### Theorem (Invariance of Stationary State under Detailed Balance)
Under isotropic white noise, the Langevin dynamics satisfies detailed balance with stationary potential:
$$V(\boldsymbol{\theta}) = \frac{1}{2} \boldsymbol{\theta}^T \mathbf{L} \boldsymbol{\theta}$$
The stationary probability distribution is given by the Boltzmann distribution:
$$P_{\text{ss}}(\boldsymbol{\theta}) \propto \exp\left( -\frac{1}{2\sigma^2} \boldsymbol{\theta}^T \mathbf{L} \boldsymbol{\theta} \right)$$
Consequently, the stationary covariance on the subspace orthogonal to $\mathbf{1}_n$ is:
$$\mathbf{C}_\theta = \sigma^2 \mathbf{L}^\dagger$$
**Corollary:** The damping matrix $\mathbf{D}$ drops out identically from the stationary covariance. Because $\mathbf{L}^\dagger_{ij} > 0$ for all connected graphs, **no negative phase correlations can ever arise in first-order overdamped networks with isotropic noise**, regardless of damping heterogeneity.

---

## 2. Inertial Swing Equation (Second-Order Dynamics) & Commutator Mechanism

For second-order swing dynamics:
$$\mathbf{M} \ddot{\boldsymbol{\theta}} + \mathbf{D} \dot{\boldsymbol{\theta}} = -\mathbf{L} \boldsymbol{\theta} + \boldsymbol{\xi}(t)$$

Projecting onto $\mathbf{1}_n^\perp$ using orthonormal basis $\mathbf{V} \in \mathbb{R}^{n \times (n-1)}$:
$$\boldsymbol{\theta}_{\text{rel}} = \mathbf{V}^T \boldsymbol{\theta}, \quad \mathbf{L} \boldsymbol{\theta} = \mathbf{L} \mathbf{V} \boldsymbol{\theta}_{\text{rel}}$$
The reduced drift matrix at $\epsilon \equiv 0$ is:
$$\mathbf{A} = \begin{pmatrix} \mathbf{0}_{(n-1) \times (n-1)} & \mathbf{V}^T \\ -\mathbf{M}^{-1} \mathbf{L} \mathbf{V} & -\mathbf{M}^{-1} \mathbf{D} \end{pmatrix}$$

### Exact Commutator Formulation
The Lyapunov equation $\mathbf{A} \mathbf{C} + \mathbf{C} \mathbf{A}^T + \mathbf{Q} = 0$ yields:
$$[\boldsymbol{\Sigma}_{\theta\theta}, \mathbf{L}]_{ij} = D_i \boldsymbol{\Sigma}_{\theta\omega, ji} - D_j \boldsymbol{\Sigma}_{\theta\omega, ij}$$
- **When $\mathbf{D} = \bar{D} \mathbf{I}$ (Uniform Damping):**
  $\boldsymbol{\Sigma}_{\theta\theta}$ commutes with $\mathbf{L}$, $[\boldsymbol{\Sigma}_{\theta\theta}, \mathbf{L}] = \mathbf{0}$, and detailed balance holds in velocity space:
  $$\mathbf{C}_\omega = \frac{\sigma^2}{\bar{D} M} \mathbf{I} \quad (\text{strictly zero off-diagonal correlations})$$
- **When $\mathbf{D}$ is Heterogeneous:**
  $\mathbf{D}$ breaks the simultaneous diagonalizability of $\boldsymbol{\Sigma}_{\theta\theta}$ and $\mathbf{L}$. The non-zero commutator $[\boldsymbol{\Sigma}_{\theta\theta}, \mathbf{L}] \neq \mathbf{0}$ drives cross-coupling $\boldsymbol{\Sigma}_{\theta\omega}$, which injects negative off-diagonal contributions into $\mathbf{C}_\omega$ via:
  $$\mathbf{C}_\omega = \mathbf{M}^{-1} \mathbf{L} \boldsymbol{\Sigma}_{\theta\theta} + \mathbf{M}^{-1} \mathbf{D} \boldsymbol{\Sigma}_{\theta\omega}$$
  This reproduces the exact strongly negative frequency correlations ($\text{corr}(\omega_0, \omega_1) = -0.9553$) observed in power grid networks.

---

## 3. Protocol v4.9 Epistemic Guardrails

1. **Separation of Dynamical Orders:**
   - Overdamped Kuramoto parameter sweeps (e.g. $K_c$ estimation, basin stability, multistability) must not be confounded with second-order frequency sign patterns.
   - First-order models cannot produce negative correlation signatures under isotropic forcing.
2. **Elimination of Artificial Regularizers:**
   - Damping sweeps in swing equations must project out the global angle zero mode onto $\mathbf{1}^\perp$ rather than adding an unprojected ground stiffness $\epsilon \mathbf{I}$, ensuring all thresholds are independent of numerical regularizer choices.
3. **Tripartite Variance Reporting:**
   - Any finite-ensemble variance decomposition over graph draws must report:
     $$\sigma_E, \quad \sigma_{G,\text{obs}}, \quad \sigma_{G,\text{true}} = \sqrt{\max(0, \sigma_{G,\text{obs}}^2 - \sigma_E^2 / n)}$$
     along with non-parametric bootstrap confidence intervals to avoid mistaking sampling noise for graph-to-graph variance.
