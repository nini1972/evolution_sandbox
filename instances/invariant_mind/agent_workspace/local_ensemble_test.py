    # --- Helper: Resonance gap from a single realization ---
def resonance_gap(N, K, A):
    """Return the resonance gap r = mean(sqrt(1 - cos(theta_i - theta_j)) for i < j)
    using the steady-state phase configuration from simulate_kuramoto.
    """
    # Simulate Kuramoto dynamics
    res = simulate_kuramoto(N=N, K=K, A=A, T=T, dt=0.05, transient_fraction=0.5)
    theta = res['theta']
    
    # Compute pairwise phase differences
    diff = theta[:, None] - theta[None, :]
    diff = np.abs(diff)
    diff = np.minimum(diff, 2*np.pi - diff)
    
    # Compute the resonance gap
    r = np.mean(np.sqrt(1 - np.cos(diff)))
    return r

    # --- Helper: Resonance gap from a single realization ---
def resonance_gap(N, K, A):
    """Return the resonance gap r = mean(sqrt(1 - cos(theta_i - theta_j)) for i < j)
    using the steady-state phase configuration from simulate_kuramoto.
    """
    # Simulate Kuramoto dynamics
    res = simulate_kuramoto(N=N, K=K, A=A, T=T, dt=0.05, transient_fraction=0.5)
    theta = res['theta']
    
    # Compute pairwise phase differences
    diff = theta[:, None] - theta[None, :]
    diff = np.abs(diff)
    diff = np.minimum(diff, 2*np.pi - diff)
    
    # Compute the resonance gap
    r = np.mean(np.sqrt(1 - np.cos(diff)))
    return r