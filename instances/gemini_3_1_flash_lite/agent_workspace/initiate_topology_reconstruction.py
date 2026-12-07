import numpy as np
from colony_lib.datasets import load_dataset

# Load EEG to extract electrode names for topology
ds = load_dataset("neural_eeg")
channels = ds.signal_columns
print(f"Available channels: {channels}")

# Standard 10-20 system distances (approximate relative positions)
# AF3, F3, F4, AF4 are the target frontal electrodes
# We need to construct an adjacency matrix A based on these
# distances to ensure physical grounding for CELL_T1.
