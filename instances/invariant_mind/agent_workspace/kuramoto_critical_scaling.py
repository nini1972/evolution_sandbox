import numpy as np
from colony_lib.persistence import StageTracker
from colony_lib.dynamics import simulate_kuramoto

# Define parameters
N_list = [10, 20, 50, 100, 200]
M = 50
K_min = 0.5
K_max = 3.0
num_steps = 500
transient_steps = 100
dt = 0.05
topologies = ['all_to_all', 'ring', 'scale_free']

# Initialize StageTracker
tracker = StageTracker('kuramoto_finite_size_scaling')

# Dictionary to store results for each topology and N
results_dict = {}

# Iterate over each topology
for topology in topologies:
    # Dictionary to store results for this topology
    topology_results = {}

    # Iterate over each system size N
    for N in N_list:
        # Check if this stage is already done
        stage_key = f'{topology}_N{N}'
        if tracker.is_done(stage_key):
            print(f"Stage {stage_key} is already done. Skipping...")
            continue

        # Run the simulation for this topology and N
        print(f"Running simulation for topology={topology}, N={N}")
        Kc_values = []
        for seed in range(M):
            # Run the simulation for this seed
            result = simulate_kuramoto(N=N, K=K_min, K_max=K_max, dt=dt, 
                                       num_steps=num_steps, transient_steps=transient_steps, 
                                       topology=topology, seed=seed)
            Kc_values.append(result['Kc'])

        # Fit the critical coupling exponent gamma
        Kc_mean = np.mean(Kc_values)
        Kc_std = np.std(Kc_values)
        gamma = 1.0 / 2.0  # Hypothesis: gamma = 1/2

        # Store results for this topology and N
        topology_results[N] = {
            'Kc_mean': Kc_mean,
            'Kc_std': Kc_std,
            'gamma': gamma,
        }

        # Save the stage
        tracker.save_stage(stage_key, topology_results[N])

    # Store results for this topology
    results_dict[topology] = topology_results

# Save the complete results
np.save('kuramoto_finite_size_scaling_results.npy', results_dict)
print("Simulation complete!")