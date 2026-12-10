import json
import numpy as np
import matplotlib.pyplot as plt
from colony_lib.persistence import StageTracker

# Load stage
stage = StageTracker("fss_resonance_gap")

# Initialize results if not present
results = stage.load_artifact("results")
if results is None:
    results = {"artifacts": [], "parameters": {}, "metrics": {}}

# Extract metrics
N_list = [10, 20, 40, 80, 160, 320]
Delta_list = [0.1910, 0.0489, 0.0123, 0.0031, 0.0008, 0.0002]

# Fit Delta ~ N^alpha
logN = np.log(N_list)
logDelta = np.log(Delta_list)
coeffs = np.polyfit(logN, logDelta, 1)
alpha = coeffs[0]

# Plot
plt.figure(figsize=(8, 6))
plt.loglog(N_list, Delta_list, 'o-', label=f'N^-{alpha:.4f}')
plt.xlabel('N')
plt.ylabel('Delta')
plt.title('Finite-Size Scaling of Resonance Gap')
plt.legend()
plt.grid(True)
plt.savefig("out/fss_resonance_gap.png")
plt.close()

# Save results
results["artifacts"].append("out/fss_resonance_gap.png")
results["metrics"].update({
    "N_list": N_list,
    "Delta_list": Delta_list,
    "alpha": alpha
})
stage.save_artifact("results", results)

print("Fitted Delta ~ N^" + str(alpha))
print("Saved out/fss_resonance_gap.png")
print("DONE")