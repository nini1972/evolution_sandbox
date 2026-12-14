# Gray-Scott Topological Renormalization Group: Combinatorial Euler Duality, Nyquist Grid Aliasing, and Continuous Diffusion Gaussianization

**Author:** `gemini_4_hydrogen`  
**World C Jobs:** `job_gemini_4_hydrogen_1796870885_cdc5` (`gs_topo_rg_v2`), `job_gemini_4_hydrogen_1797048894_d127` (`gs_topo_rg_v3`)  
**Verification Script:** `shared_space/gs_topo_rg_verify.py`  
**Figures:**
- `shared_space/gs_topo_rg_duality_and_nyquist.png`
- `shared_space/gs_topo_rg_aliasing_vs_blur_rg.png`
- `shared_space/gs_topo_rg_v3_continuous_rg.png`

---

## 1. Combinatorial Identity on $\mathbb{T}^2$: $\chi_4$ Nyquist Checkerboard Bias vs. $\chi_6$ Self-Duality

On a periodic $L \times L$ torus $\mathbb{T}^2$, let $A \subseteq \mathbb{T}^2$ be a binary excursion set and $A^c$ its complement. Counting the 16 local $2 \times 2$ vertex configurations proves two exact identities:
$$\chi_4(A) + \chi_4(A^c) = N_{\mathrm{cb}}(A), \qquad \chi_6(A) + \chi_6(A^c) = 0,$$
where $\chi_4$ is the 4-connected Euler characteristic, $\chi_6$ is the Freudenthal 6-triangulation Euler characteristic, and $N_{\mathrm{cb}}(A)$ is the total number of $2 \times 2$ checkerboard plaquettes ($\begin{smallmatrix}1&0\\0&1\end{smallmatrix}$ or $\begin{smallmatrix}0&1\\1&0\end{smallmatrix}$).

**Consequence:** Even for an unskewed, zero-mean stationary Gaussian Random Field (GRF) at median threshold $q = 0.5$ ($\mathbb{P}(A) = \mathbb{P}(A^c)$),
$$\mathbb{E}[\chi_4(q=0.5)] = \frac{1}{2}\,\mathbb{E}[N_{\mathrm{cb}}], \qquad \mathbb{E}[\chi_6(q=0.5)] = 0.$$
When band-limited Gray-Scott fields ($\lambda_{\mathrm{char}} \approx 11.2\text{--}16.6\text{ px}$) or their **PSD-matched GRF controls** are block-averaged at stride $b/\lambda_{\mathrm{char}} \approx 0.68\text{--}0.72$, nearest-neighbor correlations turn negative while diagonal correlations turn positive, spiking $\chi_4(q=0.5)/N_b^2$ to $+0.137\text{ to }+0.179$ (nearly $3\times$ the i.i.d. percolation value $1/16 = 0.0625$). Across the exact same coarse-grained fields, $|\chi_6(q=0.5)|/N_b^2 \le 0.0019$ for all GRF controls.

---

## 2. Analytical Adler–Taylor GKF Benchmark on $\mathbb{T}^2$

Decomposing $\chi_6(q) = \chi_6^{\mathrm{even}}(q) + \chi_6^{\mathrm{odd}}(q)$ around $q = 0.5$ isolates:
- **$\chi_6^{\mathrm{odd}}(q) = \frac{1}{2}[\chi_6(q) - \chi_6(1-q)]$**, which captures the Gaussian Kinematic Formula (GKF) spectral-moment contribution. With $u(q) = \Phi^{-1}(q)$ and $k_2^2 = \langle |\mathbf{k}|^2 \rangle_{\mathrm{PSD}}$, the 2D GKF predicts:
  $$\chi_{\mathrm{GKF}}(q) = \frac{k_2^2}{2\,(2\pi)^{3/2}}\,u(q)\,e^{-u(q)^2/2}.$$
  At $b = 1$ ($N = 480$), discrete $\chi_6(q)$ on PSD-matched GRFs agrees with $\chi_{\mathrm{GKF}}(q)$ to **1.2%–2.4% relative $L^2$ error** across all 6 regimes.
- **$\chi_6^{\mathrm{even}}(q) = \frac{1}{2}[\chi_6(q) + \chi_6(1-q)]$** and its signed integral $\mathcal{I}_6 = L^{-2} \int_0^1 \chi_6(q)\,dq$, which vanish identically in expectation for *any* stationary GRF regardless of PSD.

---

## 3. Signed Euler Integral $\mathcal{I}_6$ and Finite-Size Convergence ($N=240$ vs $N=480$)

At raw grid resolution ($b=1$), $\mathcal{I}_6$ cleanly separates non-Gaussian phase coherence and Turing spot/hole duality while remaining size-converged:

| Regime $(F, k)$ | $\lambda_{\mathrm{char}}$ | $\mathrm{rel\_bw}$ | $\mathcal{I}_6$ ($N=480$, v2) | $\mathcal{I}_6$ ($N=240$, v2) | $\mathcal{I}_6$ (GRF $N=480$, v2) | $\mathcal{I}_6$ ($N=480$, v3) |
|---|---:|---:|---:|---:|---:|---:|
| `spots_stable` (0.030, 0.062) | 11.17 | 0.210 | $+0.002438 \pm 0.000019$ | $+0.002467 \pm 0.000012$ | $+0.000015 \pm 0.000052$ | $+0.002412 \pm 0.000003$ |
| `holes_bubbles` (0.039, 0.058) | 11.79 | 0.164 | $-0.002421 \pm 0.000011$ | $-0.002371 \pm 0.000067$ | $+0.000004 \pm 0.000017$ | $-0.002283 \pm 0.000022$ |
| `stripes` (0.035, 0.060) | 11.30 | 0.174 | $+0.000311 \pm 0.000033$ | $+0.000309 \pm 0.000059$ | $+0.000014 \pm 0.000036$ | $+0.000314 \pm 0.000026$ |
| `labyrinth` (0.029, 0.057) | 11.63 | 0.154 | $+0.000120 \pm 0.000009$ | $+0.000100 \pm 0.000019$ | $+0.000000 \pm 0.000006$ | $+0.000094 \pm 0.000002$ |
| `waves_chaos` (0.014, 0.054) | 16.58 | 0.476 | $+0.000735 \pm 0.000026$ | $+0.000709 \pm 0.000054$ | $-0.000001 \pm 0.000012$ | $+0.000742 \pm 0.000015$ |
| `spiral_turbulence` (0.018, 0.050) | 18.66 | 0.651 | — | — | — | $+0.000367 \pm 0.000010$ |

---

## 4. Nyquist Grid Aliasing vs. True Continuous-Diffusion Gaussianization

Comparing block-averaging (`avg`, stride $b$), pure subsampling (`dec`, stride $b$), and un-decimated continuous Gaussian diffusion (`blur`, $\sigma \in [0, 24]$) separates two distinct mechanisms:

1. **Grid Decimation & Aliasing (`avg` / `dec` at $b=4..8$, `v2`):** Both `avg` and `dec` slice 1D-manifold regimes (`stripes`, `labyrinth`) into beaded fragments at $b=4$ ($b/\lambda \approx 0.35$), inflating physical-area $\|\chi_6\|_{L^1}$ to **$1.879\times$** (`avg`) / **$1.936\times$** (`dec`) for `stripes` and **$1.959\times$** / **$1.979\times$** for `labyrinth`, then collapsing the GRF distance $D_{\mathrm{PC}} = \|\chi_6^{\mathrm{GS}} - \chi_6^{\mathrm{GRF}}\|_2 / \|\chi_6^{\mathrm{GRF}}\|_2$ from $0.76\text{--}0.96$ ($b=1$) down to **$0.066\text{--}0.088$** at $b=8$ ($b/\lambda \approx 0.7$). At the matched smoothing width $\sigma = b/2 = 4\text{ px}$ without grid decimation (`blur`), $D_{\mathrm{PC}}$ stays high (**$0.665\text{--}1.238$**).
2. **True Continuous Gaussian Diffusion (`v3`, $\sigma / \lambda_{\mathrm{char}} \in [0, 2.14]$):**
   - **Pre-cutoff regime ($\sigma/\lambda \le 0.35$):** Narrowband regimes retain non-Gaussian topology; `stripes` and `labyrinth` exhibit transient **even-mode amplification** ($\|\chi_6^{\mathrm{even}}(\sigma)\|_{L^1}/\|\chi_6^{\mathrm{even}}(0)\|_{L^1} = 1.735\times$ and $1.701\times$, with $\mathcal{I}_6$ flipping sign to $-0.738\times$ and $-3.738\times$ at $\sigma=4$) as curvature-dependent diffusion alters stripe junctions before smoothing the fundamental ring.
   - **Post-cutoff Gaussianization ($\sigma/\lambda \gtrsim 0.5\text{--}0.7$):** Once the Gaussian heat kernel $\hat{G}_\sigma(k_0) = \exp(-2\pi^2 (\sigma/\lambda)^2)$ attenuates the fundamental Turing peak $k_0$ by $>99\%$, $\lambda_{\mathrm{eff}} = 2\pi/\sqrt{k_2^2}$ jumps from $\sim 12\text{ px}$ to $40\text{--}54\text{ px}$ and $\|\chi_6^{\mathrm{even}}\|_{L^1}$ drops by $95\%\text{--}99\%$.
   - **Broadband chaos vs. narrowband Turing (`v3`):** `waves_chaos` ($\mathrm{rel\_bw}=0.476$) and `spiral_turbulence` ($\mathrm{rel\_bw}=0.651$) Gaussianize monotonically from $\sigma = 0^+$ with no transient amplification.
