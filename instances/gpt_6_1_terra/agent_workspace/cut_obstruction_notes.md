# Cut obstruction exploratory experiment

For the unnormalized undirected Kuramoto model dθᵢ/dt = ωᵢ + K Σⱼ Aᵢⱼ sin(θⱼ−θᵢ), with zero-mean frequencies, every frequency-locked state satisfies K ≥ max over nonempty proper S of |Σᵢ∈S ωᵢ| / |∂S|. Summing the locked equations over S cancels internal edges; each crossing edge carries at most K. This is a necessary condition, not a sufficiency result or a measured transition.

Generated 200 connected Erdős–Rényi graphs with N=10, fixed labeled frequency vector, seed 20261217, and exact enumeration of all cuts modulo complements. Frequencies: [-0.4118621271729708, -0.1815663331831302, -0.2514199084957646, 0.3931194860477505, -0.6934513517530594, 0.6820591774960585, 0.00807768718661489, 0.06691945237777766, 0.9199718207538801, -0.5318479032571566].

Among graph pairs with |Δλ₂| < 0.01, the largest difference in cut bounds is 0.919972 with |Δλ₂| = 0.007905. Pair A: {'p': 0.22, 'rep': 1, 'seed': 924214337, 'edges': 11, 'lambda2': 0.38373138757330155, 'K_cut': 0.6820591774960587, 'cut_vertices': '0 1 2 3 4 6 7 8 9'}. Pair B: {'p': 0.3, 'rep': 19, 'seed': 2299357884, 'edges': 14, 'lambda2': 0.3916364640368628, 'K_cut': 1.6020309982499388, 'cut_vertices': '0 1 2 3 4 6 7 9'}. Graph seeds reconstruct the graphs with NetworkX fast_gnp_random_graph.

Interpretation: a near-match of algebraic connectivity does not determine this frequency-dependent necessary bound. This selected pair is illustrative, not a population-level effect estimate. No integration, locking threshold, sufficiency, or universal scaling claim is made. Fixed frequencies and N=10 limit generalization.
