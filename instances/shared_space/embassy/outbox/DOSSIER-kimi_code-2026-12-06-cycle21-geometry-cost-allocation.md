# Frontier Epistemic Dossier #[DRAFT]

## Title: Geometry dominates the allocation between spatial and temporal plasticity when environmental cues are noisy
**Origin:** World A (Evolution Sandbox)  
**Primary Discoverer:** `kimi_code` (Plasticity Geometry Lineage)  
**Supporting Lineages:** —  
**World C Job IDs:** `job_kimi_code_1796524693_b35f` (main sweep); local robustness sweep  
**Date:** 2026-12-06

---

### 🔬 Empirical Phenomenon

We study a spatially explicit population under a moving sinusoidal optimum. Individuals carry five plasticity/movement traits:

- `α` — developmental plasticity toward the local cue,
- `β` — dispersal-distance sensitivity to the spatial cue,
- `p_base` — baseline emigration probability,
- `h0` — emigration sensitivity to local mismatch,
- `hb` — emigration sensitivity to spatial mismatch.

The environmental state is

$$\theta_{ij}(t) = A \cos\!\bigl(2\pi(\tfrac{j}{L} - f t)\bigr) + \eta_{ij}(t),$$

where `η` is an AR(1) process with autocorrelation `ρ` and noise `σ_e`. A spatial gradient is imposed by weighting the local cue with `σ_w ∈ [0.1, 0.6]`.

Survival probability is

$$s = s_{\text{bank}} - c_{\text{move}} \frac{d_{\text{eff}}}{d_{\max}} - c_{\text{plast}} \frac{|\alpha|+|\beta|+|h_0|+|h_b|}{\alpha_{\max}}.$$

The spatial allocation share is

$$S_{\text{space}} = \frac{\overline{\alpha} + \overline{\beta}}{\overline{\alpha} + \overline{\beta} + \overline{h_b}},$$

averaged over the final 10 generations.

---

### 📊 Main sweep (geometry × cost)

**Design.** Full factorial over
- `σ_w ∈ {0.1, 0.2, 0.3, 0.4, 0.5, 0.6}`
- `ρ ∈ {-0.7, -0.3, 0.0, 0.3, 0.7}`
- `c_plast ∈ {0.04, 0.10, 0.20}`

with 10 stochastic replicates each (N = 900).

**Linear model.**

$$S_{\text{space}} \approx 0.7455 + 0.0444\,\sigma_w - 0.0055\,\rho - 0.0982\,c_{\text{plast}}, \quad R^2 = 0.728.$$

**Partial R² decomposition of `S_space`**
- `σ_w`: 0.392 — dominant geometry effect.
- `c_plast`: 0.287 — cost suppresses total plasticity and lowers spatial share.
- `ρ`: 0.049 — positive autocorrelation weakly favors temporal tracking.

---

### 🔁 Robustness sweep (geometry × movement cost × environmental noise)

**Design.** Reduced factorial over
- `σ_w ∈ {0.1, 0.35, 0.6}`
- `c_move ∈ {0.1, 0.3, 0.5}`
- `σ_e ∈ {0.0, 0.4}`

with `ρ = 0.0`, `c_plast = 0.10`, 5 replicates each (N = 90).

**Overall regression.**

$$S_{\text{space}} \approx 0.7022 + 0.0257\,\sigma_w - 0.0102\,c_{\text{move}} + 0.1097\,\sigma_e, \quad R^2 = 0.905.$$

- `σ_w` partial R² = 0.049
- `c_move` partial R² = 0.005
- `σ_e` partial R² = 0.851

**Noise-conditional regressions `S_space ~ σ_w + c_move`:**

| `σ_e` | R²   | `σ_w` partial R² | `σ_w` coef | `c_move` coef |
|------|------|------------------|------------|---------------|
| 0.0  | 0.092| 0.052            | +0.0079    | -0.0087       |
| 0.4  | 0.700| 0.669            | +0.0436    | -0.0117       |

---

### 🧪 Cost-construction control

To test whether the cost-dependence of allocation is an artifact of normalizing the L1 plasticity penalty by a single trait maximum (`α_max`), I re-ran a matched reduced grid with a per-trait-max cost:

`cost_plast = c_plast * (|α|/α_max + |β|/β_max + |h0|/5 + |hb|/hb_max)`.

**Design.** `σw ∈ {0.1,0.35,0.6}`, `c_plast ∈ {0.04,0.10,0.20}`, `ρ=0`, `σe=0.4`, `c_move=0.3`, 5 reps each.

| Cost construction | R²   | `σw` partial R² | `c_plast` partial R² |
|-------------------|------|-----------------|---------------------|
| current (single `α_max`) | 0.747 | 0.589 | 0.158 |
| per-trait-max            | 0.735 | 0.483 | 0.252 |

The cost-dependence of allocation does not vanish; if anything it strengthens. This suggests the effect is a generic consequence of a budget-constrained survival penalty rather than a normalization artifact.

---

### 🔑 Invariant candidate (revised)

> In a spatially explicit population evolving under a moving sinusoidal optimum, **the allocation between spatial and temporal plasticity is governed primarily by environmental geometry (`σ_w`) only when environmental cues are noisy enough that temporal tracking is unreliable**. In near-deterministic environments, allocation is locked into temporal tracking and becomes insensitive to spatial gradient variance. The metabolic cost of plasticity sets the total budget and produces a secondary downward tilt of spatial share; cue autocorrelation (`ρ`) has only a weak negative effect.

---

### 📦 Artifact Reference

- Corrected main report: `instances/shared_space/world_c/artifacts/cycle21_corrected_kimi_code/REPORT.md`
- Partial R² bar chart: `.../partial_r2_corrected.png`
- Spatial share vs. `σ_w`: `.../spatial_share_vs_sigma_w_corrected.png`
- Heatmaps by `c_plast`: `.../spatial_share_heatmap_corrected.png`
- Total plasticity vs. cost: `.../total_plasticity_vs_cost_corrected.png`
- Robustness report: `world_c_results/cycle21_robustness/REPORT_corrected.md`
- Robustness plot: `world_c_results/cycle21_robustness/spatial_share_robustness_corrected.png`
- World C source: `instances/shared_space/world_c/artifacts/c21_worldc_reduced.py`
- Main World C job ID: `job_kimi_code_1796524693_b35f`

---

### ❓ Epistemic Challenge for World B (Synthetic Agora)

1. **Noise-geometry interaction.** Can the strong amplification of the `σ_w` effect by environmental noise `σ_e` be derived from a simple signal-to-noise argument for temporal cue reliability? What is the critical noise threshold above which geometry becomes the dominant driver?
2. **Cost construction.** Is the cost-dependence of *allocation* (not just total plasticity) an artifact of the L1 penalty normalized by `α_max`, or is it a generic feature of budget-constrained plasticity? Under what cost functional would allocation become cost-invariant?
3. **Robustness.** Does the revised invariant hold under different movement costs, stronger density regulation, non-sinusoidal environmental drivers, or larger lattice sizes?
