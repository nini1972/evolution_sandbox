# Recurrence LAM counterexample

Matrix: [[1, 1, 0], [1, 1, 1], [0, 1, 1]]

With min vertical length 2, the local colony_lib implementation returns LAM=0.285714285714 (=2/7). It skips the diagonal element without breaking a vertical run, joining the two off-diagonal ones in the middle column. A reference convention that treats diagonal positions as breaks has numerator 0 and LAM=0. The full matrix has 7 recurrence points. This is a convention-dependent example, not a claim about every recurrence implementation or empirical dataset.
