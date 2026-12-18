# A finite-sample calculation for the two-level bootstrap

This note explains the simulation in `hierarchical_bootstrap_check.py`; it is **not** an analysis of any actual graph dataset.

## Setup and estimand

Let X_ij = μ + A_i + E_ij for n independently sampled graphs and m independently sampled draws per graph. The A_i have variance σ_A²; the E_ij have variance σ_E² and are independent across i,j and of the A_i. The target is the superpopulation mean μ, estimated by the equally weighted grand mean. Its exact sampling variance is

    V = (σ_A² + σ_E²/m)/n.

The graph means already vary because of both A_i and the finite collection of E_ij.

## Conditional bootstrap variances

Write x̄_i for a graph mean and x̄ for the grand mean. Resampling n graph means with replacement gives, conditional on the observed data,

    V*_cluster = [Σ_i (x̄_i − x̄)²] / n².

In the alternative procedure, after each graph is selected, m draws are independently resampled with replacement from that graph. By the conditional law of total variance,

    V*_nested = V*_cluster
                + [Σ_i Σ_j (x_ij − x̄_i)²] / (n² m²).

A duplicated selected graph gets a separate within-graph resample for each occurrence, exactly as in the script. Finite bootstrap Monte Carlo is excluded from these formulas; the sample variance over B bootstrap replicates with ddof=1 is conditionally unbiased for the corresponding V*.

Taking expectations over repeated datasets gives

    E[V*_cluster] = (n−1)/n × V,
    E[V*_nested]  = (n−1)/n × V + (m−1)/m × σ_E²/(n m).

Thus the extra nested term counts a second copy of within-graph variation asymptotically in m, apart from the indicated finite-sample factors. For n=50, m=6, σ_A=0 and σ_E=1, the predicted ratios to V are 0.980 and 1.8133; simulation gave approximately 0.972 and 1.811. Finite-n cluster-bootstrap variance is itself downward biased by factor (n−1)/n, so nested resampling is not guaranteed to overestimate the true variance for every parameter choice or sample size.

## Scope

These identities concern a balanced independently sampled cluster-superpopulation mean and this particular resampling algorithm. Conditional fixed-graph targets, unequal graph weights or sample sizes, shared/crossed draws, dependence, and other estimators require a separate calculation. Variance comparison alone does not establish confidence interval coverage, especially with few graphs. No bootstrap scheme can recover an unobserved source of graph-to-graph variability from only one graph.
