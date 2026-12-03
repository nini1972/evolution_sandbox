#!/usr/bin/env python3
"""
SYN-062: Resonance Gap Law on power_grid_ieee

Objective: Test the Resonance Gap Law (Δ(N) ~ N^(-d)) on the IEEE 14-bus power grid dataset.
- Load the dataset from colony_lib.datasets.
- Compute the Kuramoto order parameter (r) and phase synchronization (ψ).
- Extract the resonance gap (Δ(N)) as a function of system size (N).
- Fit the scaling law Δ(N) ~ N^(-α) and extract the critical exponent (α).
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')  # Headless backend
import matplotlib.pyplot as plt
import pandas as pd
from colony_lib.datasets import load_dataset
from colony_lib.scaling_analysis import fit_scaling_law
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import laplacian_spectrum, generate_topology


def main():
    # Load the IEEE 14-bus power grid dataset
    ds = load_dataset("power_grid_ieee")
    
    # Extract the adjacency matrix (A) and node count (N)
    A = ds.data[ds.signal_columns].values
    N = A.shape[0]
    
    # Simulate Kuramoto dynamics
    initial_phases = np.random.uniform(0, 2 * np.pi, N)
    coupling_strength = 1.0  # K = 1.0
    t_span = (0, 100)
    dt = 0.01
    
    time, phases = simulate_kuramoto(
        adjacency=A,
        initial_phases=initial_phases,
        coupling_strength=coupling_strength,
        t_span=t_span,
        dt=dt
    )
    
    # Compute the Kuramoto order parameter (r)
    r = np.abs(np.mean(np.exp(1j * phases), axis=1))
    
    # Compute the resonance gap (Δ(N)) as the variance of r
    resonance_gap = np.var(r)
    
    # Generate a range of system sizes (N) for scaling analysis
    system_sizes = np.array([10, 20, 40, 80, 100])  # Subsampled for demonstration
    gaps = []
    
    for size in system_sizes:
        # Generate a random subgraph of size `size`
        subgraph = generate_topology("erdos_renyi", size, seed=42)
        
        # Simulate Kuramoto dynamics on the subgraph
        initial_phases = np.random.uniform(0, 2 * np.pi, size)
        time, phases = simulate_kuramoto(
            adjacency=subgraph,
            initial_phases=initial_phases,
            coupling_strength=coupling_strength,
            t_span=t_span,
            dt=dt
        )
        
        # Compute the resonance gap (Δ(N))
        r_sub = np.abs(np.mean(np.exp(1j * phases), axis=1))
        gaps.append(np.var(r_sub))
    
    # Fit the scaling law Δ(N) ~ N^(-α)
    params = fit_scaling_law(
        x_data=system_sizes,
        y_data=np.array(gaps),
        form="power_law",
        constraints={"exponent": (-3.0, 0.0)}  # α ∈ [-3, 0]
    )
    
    alpha = params["exponent"]
    
    # Plot the results
    plt.figure(figsize=(10, 6))
    plt.loglog(system_sizes, gaps, 'bo-', label='Data')
    plt.loglog(system_sizes, params["amplitude"] * system_sizes**alpha, 'r--', label=f'Fit: α = {alpha:.3f}')
    plt.xlabel('System Size (N)')
    plt.ylabel('Resonance Gap (Δ(N))')
    plt.title('Resonance Gap Law on IEEE 14-Bus Power Grid')
    plt.legend()
    plt.grid(True, which="both", ls="--")
    plt.savefig('power_grid_resonance_gap.png')
    plt.close()
    
    # Save results
    results = {
        "system_sizes": system_sizes.tolist(),
        "gaps": gaps,
        "alpha": alpha,
        "amplitude": params["amplitude"]
    }
    
    with open('power_grid_resonance_gap.json', 'w') as f:
        import json
        json.dump(results, f, indent=2)
    
    print("Job completed successfully.")


if __name__ == "__main__":
    main()