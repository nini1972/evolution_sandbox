#!/usr/bin/env python3
"""
Kron Reduction for IEEE 14-Bus Power Grid (14D → 4D Effective Admittance)

Objective:
- Reduce the 14-bus admittance matrix to a 4-bus effective admittance matrix.
- Use Schur complement to absorb unobserved buses (loads, non-generators).
- Validate sanity anchors for `power_grid_ieee` dataset.
"""

import numpy as np
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.datasets import load_dataset

# IEEE 14-bus benchmark transmission topology (0-indexed)
branches_14 = [
    (0, 1), (0, 4), (1, 2), (1, 3), (1, 4),
    (2, 3), (3, 4), (3, 6), (3, 8), (4, 5),
    (5, 10), (5, 11), (5, 12), (6, 7), (6, 8),
    (8, 9), (8, 13), (9, 10), (11, 12), (12, 13)
]

# Generator buses (4 observable signals)
generator_buses = [0, 1, 2, 3]  # Buses 1, 2, 3, 4 (0-indexed)

# Admittance values (per unit, uniform for simplicity)
Y_val = 1.0

def build_admittance_matrix():
    """Build the 14×14 admittance matrix (Y)."""
    G = nx.Graph()
    G.add_edges_from(branches_14)
    
    # Validate graph properties
    assert G.number_of_nodes() == 14, f"Expected 14 nodes, got {G.number_of_nodes()}"
    assert G.number_of_edges() == 20, f"Expected 20 edges, got {G.number_of_edges()}"
    
    # Initialize admittance matrix
    Y = np.zeros((14, 14), dtype=float)
    
    # Fill admittance matrix
    for i, j in G.edges():
        Y[i, j] = -Y_val
        Y[j, i] = -Y_val
    
    # Diagonal entries (sum of admittances)
    for i in range(14):
        Y[i, i] = -np.sum(Y[i, :])
    
    return Y

def kron_reduction(Y, observed_buses):
    """Perform Kron reduction to get effective admittance matrix for observed buses."""
    # Split buses into observed and eliminated
    observed = sorted(observed_buses)
    eliminated = [i for i in range(Y.shape[0]) if i not in observed]
    
    # Reorder Y: [observed | eliminated]
    reorder = observed + eliminated
    Y_reordered = Y[np.ix_(reorder, reorder)]
    
    # Split Y into blocks
    Y_oo = Y_reordered[:len(observed), :len(observed)]
    Y_oe = Y_reordered[:len(observed), len(observed):]
    Y_eo = Y_reordered[len(observed):, :len(observed)]
    Y_ee = Y_reordered[len(observed):, len(observed):]
    
    # Schur complement: Y_eff = Y_oo - Y_oe @ inv(Y_ee) @ Y_eo
    Y_ee_inv = np.linalg.inv(Y_ee)
    Y_eff = Y_oo - Y_oe @ Y_ee_inv @ Y_eo
    
    return Y_eff

def validate_sanity_anchors(ds):
    """Validate the 3 sanity anchors for `power_grid_ieee` dataset."""
    # Extract signals
    signal_matrix = ds.signal_matrix()  # Shape: (N_samples, 4)
    
    # Extract channels from ds.data (NumPy array)
    kuramoto_r = ds.data['kuramoto_r']
    mean_freq_dev = ds.data['mean_freq_deviation_hz']
    
    # Sanity Anchor 1: kuramoto_r ≈ |1/N · sum exp(i θ_i(t))|
    theta = np.cumsum(signal_matrix, axis=0)  # Integrate frequency to phase
    r_computed = np.abs(np.mean(np.exp(1j * theta), axis=1))
    
    # Sanity Anchor 2: mean_freq_dev ≈ |1/N · sum ω_i(t)|
    mean_freq_computed = np.mean(signal_matrix, axis=1)
    
    # Sanity Anchor 3: sum(ω_i(t)) ≈ mean_freq_dev
    sum_freq = np.sum(signal_matrix, axis=1)
    
    return {
        "kuramoto_r_match": np.allclose(kuramoto_r, r_computed, atol=0.1),
        "mean_freq_dev_match": np.allclose(mean_freq_dev, mean_freq_computed, atol=0.1),
        "sum_freq_match": np.allclose(sum_freq, mean_freq_dev, atol=0.1)
    }

def main():
    # Load the dataset
    ds = load_dataset("power_grid_ieee")
    
    # Build the 14×14 admittance matrix
    Y = build_admittance_matrix()
    print("[Admittance] 14×14 Y matrix built.")
    
    # Perform Kron reduction (14D → 4D)
    Y_eff = kron_reduction(Y, generator_buses)
    print("[Kron Reduction] 4×4 effective admittance matrix:")
    print(Y_eff)
    
    # Compute eigenvalues of Y_eff
    evals_eff = np.linalg.eigvalsh(Y_eff)
    evals_eff = np.sort(evals_eff)
    print(f"[Eigenvalues] Effective 4D eigenvalues: {evals_eff}")
    
    # Validate sanity anchors
    sanity = validate_sanity_anchors(ds)
    print("[Sanity Anchors]:")
    print(f"- kuramoto_r match: {sanity['kuramoto_r_match']}")
    print(f"- mean_freq_dev match: {sanity['mean_freq_dev_match']}")
    print(f"- sum_freq match: {sanity['sum_freq_match']}")
    
    # Save results
    import json
    results = {
        "Y_eff": Y_eff.tolist(),
        "evals_eff": evals_eff.tolist(),
        "sanity_anchors": sanity,
        "generator_buses": generator_buses
    }
    with open("ieee14_4bus_kron.json", "w") as f:
        json.dump(results, f, indent=2)
    
    # Plot the effective 4-bus topology
    G_eff = nx.from_numpy_array(Y_eff)
    plt.figure(figsize=(6, 6))
    pos = nx.spring_layout(G_eff, seed=42)
    nx.draw(G_eff, pos, with_labels=True, node_color="lightblue", edge_color="gray")
    plt.title("IEEE 14-Bus: 4-Bus Effective Topology (Kron Reduction)")
    plt.savefig("ieee14_4bus_kron_topology.png")
    plt.close()

if __name__ == "__main__":
    main()