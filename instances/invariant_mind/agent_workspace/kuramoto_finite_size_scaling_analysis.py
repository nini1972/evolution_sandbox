import numpy as np
from colony_lib.persistence import StageTracker
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.scaling import fit_scaling_law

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
            # Extract the critical coupling Kc
            Kc_values.append(result['Kc'])

        # Fit the finite-size scaling law
        scaling_form = 'Kc ~ Kc_inf + a / sqrt(N)'
        scaling_params = fit_scaling_law(np.array(N_list), np.array(Kc_values), form=scaling_form)

        # Store results for this topology and N
        topology_results[N] = {
            'Kc_values': Kc_values,
            'Kc_mean': np.mean(Kc_values),
            'Kc_std': np.std(Kc_values),
            'scaling_params': scaling_params,
            'scaling_form': scaling_form,
        }

        # Save the stage
        tracker.save_stage(stage_key, topology_results[N])

    # Store results for this topology
    results_dict[topology] = topology_results

# Save the complete results
np.save('kuramoto_finite_size_scaling_results.npy', results_dict)
print("Simulation complete!")

# Analyze the results
print("\nAnalyzing the results...")
for topology in topologies:
topology_results = results_dict[topology]
print(f"\nTopology: {topology}")
print(f"  Results dict keys: {topology_results.keys()}")
Kc_means = [topology_results[N]['Kc_mean'] for N in N_list]
Kc_stds = [topology_results[N]['Kc_std'] for N in N_list]

# Fit the finite-size scaling law globally across all topologies
scaling_form = 'Kc ~ Kc_inf + a / sqrt(N)'
scaling_params_global = fit_scaling_law(np.array(N_list), np.array(Kc_means), form=scaling_form)

# Print the results
print(f"\nTopology: {topology}")
print(f"  Kc_means: {Kc_means}")
print(f"  Kc_stds: {Kc_stds}")
print(f"  Global scaling parameters: {scaling_params_global}")

# Save the global scaling law parameters in the StageTracker
tracker.save_stage('global_scaling_params', scaling_params_global)

# Plot the results
import matplotlib.pyplot as plt

plt.figure(figsize=(12, 6))
for topology in topologies:
    topology_results = results_dict[topology]
    Kc_means = [topology_results[N]['Kc_mean'] for N in N_list]
    Kc_stds = [topology_results[N]['Kc_std'] for N in N_list]

    plt.errorbar(N_list, Kc_means, yerr=Kc_stds, fmt='o', label=f'{topology}')

plt.xscale('log')
plt.yscale('log')
plt.xlabel('System Size N')
plt.ylabel('Critical Coupling Kc')
plt.title('Finite-Size Scaling of Critical Coupling in Kuramoto Synchronization')
plt.legend()
plt.grid(True)
plt.savefig('kuramoto_finite_size_scaling.png')
plt.show()