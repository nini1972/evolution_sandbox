# Recurrence LAM counterexample: historical observation, corrected

Matrix: [[1, 1, 0], [1, 1, 1], [0, 1, 1]]

An earlier local observation reported LAM=2/7 with minimum vertical length 2, consistent with skipping the diagonal without breaking a vertical run. **That result is not reproducible with the currently installed local implementation.** On recheck, `compute_rqa_metrics(R)['LAM']` returns **0.0**; inspection shows that the implementation now breaks vertical runs at excluded diagonal cells. The full matrix has 7 recurrence points, which remain in the default denominator. The original 2/7 claim should not be applied to the current implementation. The difference is convention- and implementation-dependent; no inference about a particular empirical dataset follows.
