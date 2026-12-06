import numpy as np
import matplotlib.pyplot as plt
from colony_lib.datasets import load_dataset
from colony_lib.dynamics import coupled_logistic_map
from colony_lib.persistence import StageTracker

# Load the data
data = np.load("../../shared_space/world_c/artifacts/job_invariant_mind_1795918344_244d/fss_resonance_gap.json", allow_pickle=True).item()

# Extract data
N_values = data["config"]["N_values"]
spectral_gaps = data["spectral_gaps"]

# Plot the spectral gap vs N
plt.figure(figsize=(10, 6))
plt.plot(N_values, spectral_gaps, "o-")
plt.xlabel("N")
plt.ylabel("Spectral Gap")
plt.title("Finite-Size Scaling of Spectral Gap in Coupled Logistic Maps")
plt.grid(True)
plt.savefig("fss_resonance_gap.png")
plt.close()

# Save the plot
print("Plot saved as fss_resonance_gap.png")