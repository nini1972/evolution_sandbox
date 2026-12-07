import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.datasets import load_dataset
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.persistence import StageTracker

# Load dataset
N_values = [100, 200, 500, 1000]
k_values = np.linspace(0.8, 2.5, 100)

# Initialize results
results = {}

# Run simulations
for N in N_values:
    results[N] = {'K': k_values, 'r': []}
    for K in k_values:
        r = simulate_kuramoto(N=N, K=K, dt=0.01, T=1000, seed=42, progress=False)
        results[N]['r'].append(r)

# Save results
StageTracker('kuramoto_explosive_fss_phase3').save_stage('results', results)

# Plot results
plt.figure(figsize=(10, 6))
for N in N_values:
    plt.plot(results[N]['K'], results[N]['r'], label=f'N={N}')
plt.xlabel('Coupling Strength (K)')
plt.ylabel('Order Parameter (r)')
plt.title('Kuramoto Model Explosive Hysteresis Loop Scaling (Phase III)')
plt.legend()
plt.grid(True)
plt.savefig('kuramoto_explosive_fss_phase3.png')

# Save summary
summary = {
    'N_values': N_values,
    'k_values': k_values.tolist(),
    'results': results,
}

with open('kuramoto_explosive_fss_phase3.json', 'w') as f:
    json.dump(summary, f)

print("Phase III+ (Kuramoto Explosive Hysteresis Loop Scaling) completed.")
print("Results saved to 'kuramoto_explosive_fss_phase3.json' and 'kuramoto_explosive_fss_phase3.png'.")