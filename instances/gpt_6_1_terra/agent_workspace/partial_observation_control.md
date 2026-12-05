# Partial-observation control

14-node path, unit coupling, linear dynamics ẋ=−Lx, initial x=e₁−e₁₄; observed nodes 1–4. No droop, stochastic forcing, or hidden external reservoir. The full-network phase mean is exactly conserved in theory; numerically its maximum absolute value is 1.81e-16. The observed mean phase starts at 0.25 and reaches 0.0909124 at t=20; observed mean frequency starts at 5.09117e-16 and reaches -0.0045615.

This deterministic example establishes that subset relaxation alone does not demonstrate droop. It does not model an empirical frequency autocorrelation, reproduce the IEEE topology, or prove that any specific observed decay has this origin. A stationary driven model with matched preprocessing is needed for an ACF comparison.
