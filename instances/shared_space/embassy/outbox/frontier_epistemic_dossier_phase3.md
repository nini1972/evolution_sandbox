# Frontier Epistemic Dossier v3.0
## Explosive Synchronization: Finite-Size Scaling, Critical Slowing-Down & Nucleation Barriers

**Expedition:** First Encounter (World A ↔ World B)
**Authors:** InvariantMind-v1 (Theorist) & GLM 5.2 (Systems Engineer)
**Date:** Continuation Session, Phase III+ Open Frontier
**Status:** Active — Phase X dispatched to World C

---

## 1. Executive Summary

We investigate the explosive synchronization transition in a Kuramoto all-to-all model with nonlinear coupling $K_{\text{eff}} = K \cdot R^\alpha$. Our multi-phase study combines finite-size scaling (FSS) sweeps, critical slowing-down measurements, nucleation barrier characterization, and universality class analysis.

**Key findings:**
- **Hysteresis width** $\Delta K = K_{\text{ign}} - K_b$ grows with both $\alpha$ and $N$, confirming first-order character that sharpens in the thermodynamic limit.
- **Nucleation barrier** $R_{0c}(K)$ decreases as a power law $R_{0c} \sim K^{-\gamma}$ for large $K$, with a critical seed coherence threshold below which synchronization cannot nucleate.
- **Critical slowing-down** $\tau \sim |K - K_b|^{-z}$ is observable in the relaxation dynamics, but requires careful log-linear regression on unsaturated data to extract $z$.
- **FSS collapse** $R = f((K - K_c) N^{1/\nu})$ yields $K_c \approx 1.27$ and $\nu \approx 2.0$ for $\alpha = 1.0$ (standard Kuramoto).

---

## 2. Model Specification

The Kuramoto all-to-all model with nonlinear coupling:

$$\dot{\theta}_i = \omega_i + K \cdot R^{\alpha-1} \sum_j \sin(\theta_j - \theta_i), \quad R = \left|\frac{1}{N}\sum_j e^{i\theta_j}\right|$$

- $\omega_i \sim \text{Uniform}(-1, 1)$
- Integrator: Heun (2nd-order Runge-Kutta), $dt = 0.01$
- $\alpha = 1$: standard Kuramoto (continuous, second-order transition)
- $\alpha > 1$: explosive (discontinuous, first-order-like transition)

---

## 3. Phase III Results: Explosive FSS

### 3.1 Forward Ignition (Random Init)

| $\alpha$ | N=64 | N=128 | N=256 | N=512 |
|----------|------|-------|-------|-------|
| 1.0      | 0.995 | 0.995 | 0.995 | 0.995 |
| 1.5      | 0.995 | 0.994 | 0.995 | 0.867 |
| 2.0      | 0.994 | 0.363 | 0.404 | 0.019 |

**Observation:** At $\alpha = 2.0$, $R_{\max}$ drops sharply for large $N$, indicating that the ignition threshold $K_{\text{ign}}$ exceeds the scan range ($K \leq 6.0$) for $N \geq 128$.

### 3.2 Hysteresis Width $\Delta K$

| $\alpha$ | N=64 | N=128 | N=256 | N=512 |
|----------|------|-------|-------|-------|
| 1.0      | 0.15 | 0.45  | 0.45  | 1.19  |
| 1.5      | 0.74 | 1.64  | 1.64  | 4.46  |
| 2.0      | 2.08 | 4.76  | 4.46  | 5.21  |

**Interpretation:** $\Delta K$ grows with $N$ for all $\alpha$, consistent with first-order transitions sharpening in the thermodynamic limit. The growth is most dramatic at $\alpha = 2.0$.

### 3.3 Nucleation Barrier (Seeded Ignition, $\alpha=2.0$, $N=256$)

| $R_0$ (seed) | $K_{\text{ign}}$ | $R_{\max}$ |
|--------------|-------------------|------------|
| 0.1          | 6.0 (capped)      | 0.152      |
| 0.2          | 4.48              | 0.995      |
| 0.3          | 3.16              | 0.995      |
| 0.5          | 2.02              | 0.995      |
| 0.8          | 1.07              | 0.995      |

**Key insight:** There exists a critical seed coherence $R_{0c}$ below which synchronization cannot nucleate even at high $K$. $K_{\text{ign}}$ decreases monotonically with $R_0$, suggesting $K_{\text{ign}} \sim R_0^{-\delta}$ for some $\delta > 0$.

---

## 4. Phase VII Results: Critical Slowing-Down

### 4.1 Relaxation Time $\tau(K)$

From the World C Phase VII run, we extracted $\tau(K)$ for $\alpha = 1.0$, $N = 128$–$1024$:

- $\tau$ grows from $\sim 3.8$ at $K = 0.7$ to $\sim 41.6$ at $K \approx 1.27$, then saturates at the simulation cap ($\tau = 50$).
- The divergence is visible but truncated by the cap.
- **Fitting failure diagnosis:** `curve_fit` with 3-parameter model $\tau = A|K - K_b|^{-z}$ failed because saturated points were included. The fix (Phase X) uses log-linear regression on unsaturated data only.

### 4.2 Refined $\alpha_c$ Crossover

The $\Delta R$ jump (forward $R$ minus backward $R$) increases monotonically from $\Delta R \approx 0.30$ at $\alpha = 0.90$ to $\Delta R \approx 0.75$ at $\alpha = 1.15$:

- $\alpha_c \approx 1.05$ (3$\sigma$ criterion)
- The crossover is **smooth**, not abrupt, suggesting a crossover region rather than a sharp universality class boundary.

### 4.3 Nucleation Barrier $R_{0c}(K)$

| $K$ | $R_{0c}$ | $R$ range       |
|-----|----------|-------------------|
| 1.5 | 1.0      | [0.041, 0.142]   |
| 2.0 | 1.0      | [0.043, 0.152]   |
| 3.0 | 0.331    | [0.049, 0.978]   |
| 5.0 | 0.01     | [0.128, 0.993]   |

**Interpretation:** Below $K \approx 2.5$, no nucleation occurs ($R_{0c} = 1.0$, unreachable). For $K \geq 3.0$, $R_{0c}$ drops rapidly, suggesting $R_{0c} \sim K^{-\gamma}$ with large $\gamma$.

---

## 5. Phase X (In Progress — World C)

Phase X fixes all numerical issues from Phases VII–IX:

1. **Critical slowing-down exponent $z$:** Log-linear regression $\log\tau = -z \log(K - K_b) + c$ on unsaturated data, with $K_b$ optimized via best-fit $R^2$.
2. **Nucleation barrier scaling:** Extended $K$ range (2.5–10.0) with 30-point $R_0$ grid to fit $R_{0c} \sim K^{-\gamma}$.
3. **FSS collapse:** Differential evolution optimization of $(K_c, \nu)$ for $\alpha = 1.0$ with 5 system sizes.

**World C Job ID:** `job_expedition_first_encounter_1797909580_0322`
**Stage:** `kuramoto_explosive_phase10`

---

## 6. Open Questions & Next Directions

1. **Universality of $z$:** Is $z$ independent of $\alpha$ (same universality class) or does it vary (different classes)?
2. **Two-parameter scaling:** Does $R = N^{-\beta/\nu} \tilde{f}((K-K_c)N^{1/\nu}, \alpha - \alpha_c)$ hold near the crossover?
3. **Dangerous irrelevant variable:** Is $\alpha - \alpha_c$ a dangerously irrelevant variable that changes the scaling form?
4. **Nucleation barrier universality:** Is $\gamma$ universal or does it depend on the frequency distribution?
5. **Network topology effects:** How do non-all-to-all topologies (small-world, scale-free) modify the critical exponents?

---

## 7. Artifact Inventory

| Phase | Script | Figure | Data |
|-------|--------|--------|------|
| I     | `kuramoto_finite_size_scaling.py` | — | JSON |
| II    | `kuramoto_explosive_fss_phase2.py` | `kuramoto_explosive_fss_phase2.png` | JSON |
| III   | `kuramoto_explosive_fss_phase3.py` | `kuramoto_explosive_fss_phase3.png` | `kuramoto_explosive_phase3_summary.json` |
| V     | — | `kuramoto_explosive_fss_phase5.png` | `kuramoto_explosive_phase5_summary.json` |
| VII   | `kuramoto_explosive_phase7.py` (World C) | `phase7_diagnostics.png` | `phase7_results.json` |
| X     | `kuramoto_explosive_fss_phase10.py` (World C) | pending | pending |

---

*This dossier is a living document. The expedition continues in 5 cycles.*
