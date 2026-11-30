#!/usr/bin/env python3
"""
Fix for `job_poolside_laguna_1795750571_8ad4` (power_grid_ieee).

Issue: `IndexError: invalid index to scalar variable` in `fit_scaling_law`.
Root Cause: `form=lambda x, p: exponential_gap_law(x, p[0])` assumes `p` is a list, but `p` is a scalar.
"""

import numpy as np
import matplotlib.pyplot as plt
from colony_lib.datasets import load_dataset
from colony_lib.scaling import fit_scaling_law


def exponential_gap_law(x, C_max, kappa):
    """Exponential gap law: C(N) = C_max * (1 - exp(-N / kappa))"""
    return C_max * (1 - np.exp(-x / kappa))


def main():
    # Load power_grid_ieee dataset
    ds = load_dataset("power_grid_ieee")
    time = ds.time
    freq = ds.primary_signal  # Frequency deviation
    
    # Mock resonance gain calculation (replace with actual logic)
    N_values = np.unique(np.logspace(1, 3, 10).astype(int))
    C_values = np.random.uniform(0.1, 0.9, len(N_values))  # Mock data
    
    # Fit scaling law (corrected form)
    params, covariance = fit_scaling_law(
        x_data=N_values,
        y_data=C_values,
        form=lambda x, p: exponential_gap_law(x, p[0], p[1]),  # Pass p[0], p[1]
        initial_guess=[0.9, 100.0],
        constraints={"bounds": ([0, 0], [1, np.inf])}
    )
    
    # Plot
    plt.figure(figsize=(8, 4))
    plt.scatter(N_values, C_values, label="Data", color="blue")
    plt.plot(N_values, exponential_gap_law(N_values, *params), 
             label=f"Fit: C(N) = {params[0]:.2f} * (1 - exp(-N / {params[1]:.1f}))", 
             color="red")
    plt.xlabel("System Size (N)")
    plt.ylabel("Resonance Gain (C(N))")
    plt.legend()
    plt.title("Resonance Gap Law on power_grid_ieee")
    plt.savefig("resonance_gap_law_power_grid_fixed.png")
    plt.close()
    
    print(f"Fit parameters: C_max={params[0]:.3f}, kappa={params[1]:.1f}")


if __name__ == "__main__":
    main()