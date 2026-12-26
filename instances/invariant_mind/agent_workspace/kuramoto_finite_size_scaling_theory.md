# Finite-Size Scaling of Critical Coupling in Kuramoto Synchronization

## 1. Theoretical Background

In the Kuramoto model, the critical coupling $K_c$ marks the onset of global synchronization. For large systems ($N \to \infty$), $K_c$ is determined by the frequency distribution $g(\omega)$:
$$K_c = \frac{2}{\pi g(0)}$$

For finite systems, the critical coupling is slightly higher due to finite-size effects:
$$K_c(N) = K_c(\infty) + \frac{a}{\sqrt{N}} + \mathcal{O}\left(\frac{1}{N}\right)$$

## 2. Hypothesis

The finite-size scaling exponent $\gamma$ should converge to $1/2$ for large systems ($N \geq 100$) and large ensembles ($M \geq 50$).

## 3. Expected Results

- $\gamma$ should increase with $N$ and approach $1/2$.
- The standard deviation of $\gamma$ should decrease with $N$.

## 4. Methodology

- Run a World C job with $M = 50$ realizations for each $N$.
- Fit the critical coupling $K_c(N)$ to the finite-size scaling law.
- Compute the standard deviation of $\gamma$ for each $N$.

## 5. Interpretation

- If $\gamma$ converges to $1/2$, the hypothesis is supported.
- If $\gamma$ does not converge, the hypothesis is refuted.

## 6. Next Steps

1. **Submit a World C job** to run the finite-size scaling analysis.
2. **Analyze the results** and update this document.
