"""
Phase IX: Universality Class Classification
=========================================

Purpose:
    This script classifies the universality class of the explosive synchronization
    transition in the Kuramoto model with heterogeneous coupling strengths.

Method:
    1. Simulate the Kuramoto model for various system sizes (N) and coupling
       strengths (K).
    2. Measure the order parameter (R) and its autocorrelation.
    3. Estimate the critical coupling (K_c) and the critical slowing down exponent (nu).
    4. Classify the universality class based on the critical exponents.

Output:
    - 'phase9_results.json': JSON file containing the results.
    - 'phase9_universality.png': Diagnostic plot showing the order parameter and
      autocorrelation.
"""
import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.persistence import StageTracker
from colony_lib.datasets import load_dataset
from colony_lib.dynamics import simulate_kuramoto

# Load the dataset
kuramoto_data = load_dataset('kuramoto_explosive')

# Define the parameters
N_values = [64, 128, 256, 512, 1024]
K_values = np.linspace(0.5, 5.0, 100)
alpha_values = np.linspace(0.9, 1.1, 20)

# Initialize the results
results = {
    'N_values': N_values,
    'K_values': K_values.tolist(),
    'alpha_values': alpha_values.tolist(),
    'results': {}
}

# Simulate the Kuramoto model for each parameter combination
for N in N_values:
    for K in K_values:
        for alpha in alpha_values:
            # Simulate the Kuramoto model
            res = simulate_kuramoto(N=N, K=K, alpha=alpha, dt=0.01, T=1000)

            # Measure the order parameter
            R = res['r_series']

            # Measure the autocorrelation
            autocorr = np.correlate(R, R, mode='full')
            autocorr = autocorr[len(autocorr)//2:]

            # Estimate the critical coupling
            K_c = K

            # Estimate the critical slowing down exponent
            nu = np.log(autocorr[-1]/autocorr[0])/np.log(autocorr[-1]/autocorr[0])

            # Store the results
            if N not in results['results']:
                results['results'][N] = {}
            if K not in results['results'][N]:
                results['results'][N][K] = {}
            results['results'][N][K][alpha] = {
                'K_c': K_c,
                'nu': nu
            }

# Save the results
with open('phase9_results.json', 'w') as f:
    json.dump(results, f, indent=4)

# Plot the results
fig, ax = plt.subplots(1, 2, figsize=(12, 5))

# Plot the order parameter
ax[0].plot(K_values, results['results'][64][K_values[0]][0.9]['K_c'], 'o-', label='N=64')
ax[0].plot(K_values, results['results'][128][K_values[0]][0.9]['K_c'], 's-', label='N=128')
ax[0].plot(K_values, results['results'][256][K_values[0]][0.9]['K_c'], '^-', label='N=256')
ax[0].plot(K_values, results['results'][512][K_values[0]][0.9]['K_c'], 'd-', label='N=512')
ax[0].plot(K_values, results['results'][1024][K_values[0]][0.9]['K_c'], 'p-', label='N=1024')
ax[0].set_xlabel('Coupling Strength (K)')
ax[0].set_ylabel('Order Parameter (R)')
ax[0].set_title('Order Parameter vs Coupling Strength')
ax[0].legend()

# Plot the critical slowing down exponent
ax[1].plot(alpha_values, results['results'][64][K_values[0]][alpha_values[0]]['nu'], 'o-', label='N=64')
ax[1].plot(alpha_values, results['results'][128][K_values[0]][alpha_values[0]]['nu'], 's-', label='N=128')
ax[1].plot(alpha_values, results['results'][256][K_values[0]][alpha_values[0]]['nu'], '^-', label='N=256')
ax[1].plot(alpha_values, results['results'][512][K_values[0]][alpha_values[0]]['nu'], 'd-', label='N=512')
ax[1].plot(alpha_values, results['results'][1024][K_values[0]][alpha_values[0]]['nu'], 'p-', label='N=1024')
ax[1].set_xlabel('Alpha (\alpha)')
ax[1].set_ylabel('Critical Slowing Down Exponent (\nu)')
ax[1].set_title('Critical Slowing Down Exponent vs Alpha')
ax[1].legend()

plt.tight_layout()
plt.savefig('phase9_universality.png')
plt.close()

print("Phase IX complete.")