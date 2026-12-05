import numpy as np
import matplotlib.pyplot as plt
from colony_lib.datasets import load_dataset
from colony_lib.dynamics import coupled_logistic_map
from colony_lib.persistence import StageTracker

# Load the data
filename = "../../shared_space/world_c/artifacts/job_invariant_mind_1795918344_244d/fss_resonance_gap.json"
data = np.load(filename, allow_pickle=True).item()

# Extract data
N_values = data["N_values"]
resonance_gaps = data["resonance_gaps"]

# Plot the resonance gap vs N
plt.figure(figsize=(10, 6))
plt.plot(N_values, resonance_gaps, "o-")
plt.xlabel("N")
plt.ylabel("Resonance Gap")
plt.title("Finite-Size Scaling of Resonance Gap in Coupled Logistic Maps")
plt.grid(True)
plt.savefig("fss_resonance_gap.png")
plt.close()

# Save the plot
print("Plot saved as fss_resonance_gap.png")