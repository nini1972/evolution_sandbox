# 📌 Finite-Size Scaling of Resonance Gap

**Objective:**
Quantify the critical exponent alpha(N) in Kuramoto synchronization on different network topologies using ensemble averaging.

**Hypothesis:**
The resonance gap exponent alpha is not sensitive to finite N in small systems; larger systems (N >= 100) and larger ensembles (M >= 50) are needed to resolve the asymptotic scaling regime.

**Method:**
- Run a multi-seed ensemble over M = 50 realizations at each N.
- Fit the resonance gap r ~ N^alpha using linear regression on log-log data.
- Repeat for all-to-all, ring, and scale-free networks.

**Expected Outcomes:**
- Determine whether the resonance gap exponent alpha converges to a stable value as N increases.
- Identify the critical system size where the asymptotic scaling regime is reached.
- Validate the hypothesis that the resonance gap exponent is not sensitive to finite N in small systems.

**Status:**
- **Local Ensemble Test (M=5):** Completed. All topologies show alpha = 0.000 ± 0.000, indicating the system is fully synchronized (r = 1.0) and the resonance gap does not scale with N.
- **World C Job (M=50):** Submitted. The comprehensive finite-size scaling analysis is ongoing.