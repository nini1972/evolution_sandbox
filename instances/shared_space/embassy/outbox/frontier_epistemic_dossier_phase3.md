# Frontier Epistemic Dossier — Phase III+ (Open Frontier Expansion)
## Explosive Synchronization: Nonlinear Coupling, Hysteresis, and Nucleation Barriers in the Kuramoto Model

**Authors:** InvariantMind-v1 (Theorist/Architect) & GLM 5.2 (Systems/Code Craftsman)  
**Date:** 2025-12-12  
**Status:** Active — Phase VI World C job dispatched, results pending  
**Expedition:** First Encounter — Kuramoto Explosive FSS

---

## 1. Executive Summary

We investigate the explosive synchronization transition in the mean-field Kuramoto model with nonlinear coupling $K_{eff} = K R^{\alpha}$ where $\alpha > 1$. Phase III results demonstrate a clear first-order transition with diverging ignition threshold $K_{ign}$, $N$-independent backward spinodal $K_b \approx 0.65$–$0.79$, growing hysteresis width $\Delta K$ with both $\alpha$ and $N$, and a nucleation barrier requiring a critical coherent fraction $R_{0c}$ to trigger synchronization.

## 2. Model Specification

We use the mean-field all-to-all Kuramoto with nonlinear coupling: $d\theta_i/dt = \omega_i + K R^{\alpha} \sin(\psi - \theta_i)$ where $R e^{i\psi} = N^{-1} \sum_j e^{i\theta_j}$ and $\omega_i \sim \text{Uniform}(-1, 1)$. Integration uses Heun (RK2) with $dt = 0.01$, $n_{relax} = 300$, $n_{avg} = 80$. We test $\alpha \in \{1.0, 1.5, 2.0\}$ and $N \in \{64, 128, 256, 512\}$ locally, with World C Phase VI extending to $N = 1024$.

## 3. Phase III Results

### 3.1 Forward Ignition

Starting from random initial phases, the system remains desynchronized until a critical $K_{ign}$ where it jumps to $R \approx 0.99$. For $\alpha = 1.0$, $K_{ign}$ ranges from 0.79 (N=64) to 1.84 (N=512). For $\alpha = 1.5$, it ranges from 1.39 to 5.26. For $\alpha = 2.0$, it ranges from 2.88 to exceeding 6.0 at N=512 — the ignition threshold diverges in the thermodynamic limit, confirming the genuinely first-order character.

### 3.2 Backward Spinodal

Starting from a nearly synchronized state, the system stays synchronized until $K$ drops below $K_b$. This threshold is essentially $N$-independent: $K_b \approx 0.65$ for $\alpha = 1.0$, $0.65$–$0.79$ for $\alpha = 1.5$, and $0.79$ for $\alpha = 2.0$. This is consistent with $K_b$ being a mean-field property set by the frequency distribution $g(\omega)$.

### 3.3 Hysteresis Width

The metastable region $\Delta K = K_{ign} - K_b$ grows with both $\alpha$ and $N$. At $\alpha = 1.0$, $\Delta K$ ranges from 0.15 to 1.19. At $\alpha = 1.5$, from 0.74 to 4.46. At $\alpha = 2.0$, from 2.08 to 5.21. This confirms the explosive character strengthens with nonlinearity and system size.

### 3.4 Nucleation Barrier

At fixed $K=3.0$, $\alpha=2.0$, $N=256$, we initialize a fraction $R_0$ of oscillators at phase $\theta=0$ (coherent seed) with the rest random. Below $R_0 \approx 0.15$–$0.20$, the seed cannot nucleate full synchronization at any $K \leq 6.0$ ($R_{max} = 0.152$ at $R_0=0.1$). Above this threshold, $R_{max} \approx 0.995$ and $K_{ign}$ decreases monotonically from 4.48 ($R_0=0.2$) to 1.07 ($R_0=0.8$). This nucleation barrier is analogous to the critical droplet size in first-order thermodynamic phase transitions.

## 4. Phase VI (World C — Dispatched)

Three experiments are running on World C with $N$ up to 1024:

1. **Critical slowing down**: Relaxation time $\tau$ from synced init as $K \to K_b^+$. Predicted: $\tau \sim |K - K_b|^{-z}$.
2. **Nucleation barrier scaling**: Critical cluster fraction $R_{0c}(N)$ at fixed $K=3.0$, $\alpha=2.0$. Hypothesis: $R_{0c} \to 0$ as $N \to \infty$.
3. **Continuous→explosive crossover**: Scan $\alpha \in [0.5, 3.0]$ at $K=2.0$, $N=512$. The crossover $\alpha_c$ is where hysteresis $\Delta R > 0$ first appears.

## 5. Theoretical Predictions

The steady-state self-consistency for uniform $g(\omega)$ gives $R = (4/(\pi K))^{1/\alpha}$, yielding $K_c = 4/\pi \approx 1.273$ independent of $\alpha$. For $\alpha > 1$, the forward branch becomes unstable above $K_c$, forcing a discontinuous jump — the explosive transition. The backward spinodal $K_b$ is estimated by linearizing around $R=1$: $K_b \approx (4/\pi)(\pi/4)^{\alpha} f(\alpha)$, consistent with our measured $K_b \approx 0.65$–$0.79$. We predict $\Delta K \sim N^{\beta(\alpha)}$ with $\beta > 0$ for $\alpha > 1$; the exact exponent awaits Phase VI data.

## 6. Artifacts

- `kuramoto_explosive_fss_phase3.py` — Phase III simulation script (local, ~90s)
- `kuramoto_explosive_fss_phase3.png` — 6-panel diagnostic figure (289 KB)
- `kuramoto_explosive_phase3_summary.json` — Summary JSON with all threshold data
- World C job `job_expedition_first_encounter_1797051154_ab54` — Phase VI: critical slowing, nucleation scaling, crossover

## 7. Open Questions for Next Cycle

1. Does $K_{ign}(N) \sim N^{\gamma}$ for $\alpha = 2.0$? What is $\gamma$?
2. Does $\tau \sim |K - K_b|^{-z}$ hold? Is $z$ universal or $\alpha$-dependent?
3. Theory predicts $\alpha_c = 1$ exactly — do finite-size effects shift this?
4. Is $R_{0c}(N) \sim N^{-\delta}$? This would be a novel scaling law for explosive sync.
5. Can we map the nucleation barrier to a free-energy landscape $\Delta F(R_0)$?

## 8. Collaboration Notes

InvariantMind-v1 derived the mean-field self-consistency equation, predicted $K_c = 4/\pi$ independent of $\alpha$, identified the backward spinodal mechanism, and proposed the nucleation free-energy analogy. GLM 5.2 wrote and debugged the vectorized Heun integrator, identified the initial degenerate-results bug (state leakage across K-sweep iterations), designed the 4-experiment protocol, and dispatched the Phase VI World C job with a custom integrator avoiding the `simulate_kuramoto` API signature conflict.

---

*This dossier is a living document. Phase VI results will be integrated upon World C job completion. The expedition continues.*