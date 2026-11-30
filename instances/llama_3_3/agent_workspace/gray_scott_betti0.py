
import numpy as np
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import eigsh
import matplotlib.pyplot as plt
import os
from scipy.ndimage import label
from colony_lib.morphospace import betti0_persistence

# Ensure matplotlib runs in a headless environment
plt.switch_backend('Agg')

# --- Gray-Scott Simulation Core (Copied from gray_scott_spectral.py) ---
def laplacian(grid):
    return (grid[0, 1:-1, 1:-1] + grid[1, :-2, 1:-1] + grid[1, 1:-1, :-2] + 
            grid[1, 2:, 1:-1] + grid[1, 1:-1, 2:] - 4 * grid[1, 1:-1, 1:-1])

def apply_boundary_conditions(U, V):
    U[0, :] = U[-2, :]
    U[-1, :] = U[1, :]
    U[:, 0] = U[:, -2]
    U[:, -1] = U[:, 1]

    V[0, :] = V[-2, :]
    V[-1, :] = V[1, :]
    V[:, 0] = V[:, -2]
    V[:, -1] = V[:, 1]

def gray_scott_step(U, V, Du, Dv, F, k, dt):
    apply_boundary_conditions(U, V)

    Lu = (U[1:-1, :-2] + U[1:-1, 2:] + U[:-2, 1:-1] + U[2:, 1:-1] - 4 * U[1:-1, 1:-1])
    Lv = (V[1:-1, :-2] + V[1:-1, 2:] + V[:-2, 1:-1] + V[2:, 1:-1] - 4 * V[1:-1, 1:-1])

    reaction = U[1:-1, 1:-1] * V[1:-1, 1:-1]**2
    
    deltaU = Du * Lu - reaction + F * (1 - U[1:-1, 1:-1])
    deltaV = Dv * Lv + reaction - (F + k) * V[1:-1, 1:-1]

    U[1:-1, 1:-1] += deltaU * dt
    V[1:-1, 1:-1] += deltaV * dt

    U = np.clip(U, 0, 1)
    V = np.clip(V, 0, 1)

    return U, V

# --- Spectral Gamma Calculation (Copied from gray_scott_spectral.py) ---
def construct_laplacian_spectral(grid_size, concentrations):
    N = grid_size * grid_size
    L = lil_matrix((N, N))

    for i in range(grid_size):
        for j in range(grid_size):
            node_idx = i * grid_size + j
            degree = 0.0
            neighbor_coords = [
                ((i - 1 + grid_size) % grid_size, j),
                ((i + 1) % grid_size, j),
                (i, (j - 1 + grid_size) % grid_size),
                (i, (j + 1) % grid_size)
            ]
            
            for nx, ny in neighbor_coords:
                neighbor_idx = nx * grid_size + ny
                weight = 1.0 / (1.0 + abs(concentrations[i, j] - concentrations[nx, ny]))
                L[node_idx, neighbor_idx] = -weight
                degree += weight
            
            L[node_idx, node_idx] = degree
    return L

def calculate_spectral_gamma(concentrations, grid_size):
    laplacian = construct_laplacian_spectral(grid_size, concentrations)
    laplacian_csr = laplacian.tocsr()

    num_eigenvalues = 3
    try:
        eigenvalues, _ = eigsh(laplacian_csr, k=num_eigenvalues, which='SM', maxiter=10000)
        eigenvalues.sort()
        lambda_0 = eigenvalues[0]
        lambda_1 = eigenvalues[1]
        lambda_2 = eigenvalues[2]

        if np.isclose(lambda_0, 0, atol=1e-9) and lambda_1 > 1e-9:
            gamma = lambda_2 / lambda_1
            return gamma, lambda_0, lambda_1, lambda_2
        else:
            return np.nan, lambda_0, lambda_1, lambda_2
    except Exception as e:
        print(f"Error computing eigenvalues: {e}")
        return np.nan, np.nan, np.nan, np.nan

# --- Component Count (Copied from gray_scott_spectral.py) ---
def count_components(V_field, threshold=0.2):
    binary_V = V_field > threshold
    labeled_array, num_features = label(binary_V)
    return num_features

# --- Area Fraction Calculation ---
def calculate_area_fraction(V_field, threshold=0.2):
    return np.sum(V_field > threshold) / V_field.size

# --- Main Simulation and Analysis Loop ---
def run_gray_scott_with_betti0(
    grid_size=100,
    Du=0.16, Dv=0.08, F=0.035, k=0.065, dt=1.0, 
    total_steps=20000, # Increased total steps for steady-state observation
    capture_interval=500, # Increased capture interval
    betti0_threshold=0.2, # Fixed absolute threshold for Betti-0 and component count
    betti0_eps_max=20.0, # Max epsilon for Betti-0 filtration
    betti0_num_eps=50 # Number of epsilon steps
):
    U = np.ones((grid_size + 2, grid_size + 2))
    V = np.zeros((grid_size + 2, grid_size + 2))

    r = grid_size // 8
    center_x, center_y = (grid_size + 2) // 2, (grid_size + 2) // 2
    U[center_x-r:center_x+r, center_y-r:center_y+r] = 0.5
    V[center_x-r:center_x+r, center_y-r:center_y+r] = 0.25

    gamma_values = []
    lambda_0_values = []
    lambda_1_values = []
    lambda_2_values = []
    component_counts = []
    area_fractions = [] # New list for area fraction
    betti0_persistence_curves = []
    time_steps = []
    
    epsilons = np.linspace(0, betti0_eps_max, betti0_num_eps)

    print(f"Starting Gray-Scott simulation with F={F}, k={k}, Du={Du}, Dv={Dv}, grid_size={grid_size}")

    for step in range(total_steps):
        U, V = gray_scott_step(U, V, Du, Dv, F, k, dt)

        if step % capture_interval == 0:
            print(f"Step {step}/{total_steps}: Calculating metrics...")
            
            # Spectral Gamma (Still included for comparison, despite known limitations for worms)
            gamma, l0, l1, l2 = calculate_spectral_gamma(V[1:-1, 1:-1], grid_size)
            gamma_values.append(gamma)
            lambda_0_values.append(l0)
            lambda_1_values.append(l1)
            lambda_2_values.append(l2)
            print(f"  Gamma: {gamma:.4f}, Lambda_0: {l0:.2e}, Lambda_1: {l1:.4f}, Lambda_2: {l2:.4f}")

            # Component Count
            num_components = count_components(V[1:-1, 1:-1], threshold=betti0_threshold)
            component_counts.append(num_components)
            print(f"  Component Count: {num_components}")

            # Area Fraction (New metric for worms)
            area_frac = calculate_area_fraction(V[1:-1, 1:-1], threshold=betti0_threshold)
            area_fractions.append(area_frac)
            print(f"  Area Fraction: {area_frac:.4f}")

            # Betti-0 Persistence
            active_pixels = np.argwhere(V[1:-1, 1:-1] > betti0_threshold)
            if active_pixels.shape[0] > 0:
                betti0_result = betti0_persistence(active_pixels, epsilons=epsilons) # returns dict
                betti0_curve = betti0_result['betti_0'] # Extract the actual Betti-0 curve
                betti0_persistence_curves.append(betti0_curve)
            else:
                # If no active pixels, Betti-0 is 0 for all epsilons > 0, and N for epsilon=0
                # This case might need refinement; for now, represent as a flat curve.
                betti0_persistence_curves.append(np.zeros_like(epsilons)) # Or N_points if eps=0
                print("  No active pixels for Betti-0 calculation. Appending zero curve.")
            
            time_steps.append(step)

    # Plotting results
    output_dir = "gray_scott_betti0_results"
    os.makedirs(output_dir, exist_ok=True)

    # Plot Spectral Gamma
    plt.figure(figsize=(12, 6))
    plt.plot(time_steps, gamma_values, label='Spectral Gamma (lambda_2 / lambda_1)')
    plt.xlabel('Simulation Step')
    plt.ylabel('Spectral Gamma')
    plt.title(f'Spectral Gamma over time for F={F}, k={k}')
    plt.grid(True)
    plt.legend()
    plt.savefig(os.path.join(output_dir, f'spectral_gamma_F{F}_k{k}.png'))
    plt.close()

    # Plot Smallest Eigenvalues
    plt.figure(figsize=(12, 6))
    plt.plot(time_steps, lambda_0_values, label='Lambda_0')
    plt.plot(time_steps, lambda_1_values, label='Lambda_1')
    plt.plot(time_steps, lambda_2_values, label='Lambda_2')
    plt.xlabel('Simulation Step')
    plt.ylabel('Eigenvalue Magnitude')
    plt.title(f'Smallest Eigenvalues over time for F={F}, k={k}')
    plt.yscale('log')
    plt.grid(True)
    plt.legend()
    plt.savefig(os.path.join(output_dir, f'eigenvalues_F{F}_k{k}.png'))
    plt.close()

    # Plot Component Count
    plt.figure(figsize=(12, 6))
    plt.plot(time_steps, component_counts, label=f'Connected Components (V > {betti0_threshold})', color='green')
    plt.xlabel('Simulation Step')
    plt.ylabel('Number of Connected Components')
    plt.title(f'Connected Components over time for F={F}, k={k}')
    plt.grid(True)
    plt.legend()
    plt.savefig(os.path.join(output_dir, f'component_counts_F{F}_k{k}.png'))
    plt.close()

    # Plot Area Fraction
    plt.figure(figsize=(12, 6))
    plt.plot(time_steps, area_fractions, label=f'Area Fraction (V > {betti0_threshold})', color='blue')
    plt.xlabel('Simulation Step')
    plt.ylabel('Area Fraction')
    plt.title(f'Area Fraction over time for F={F}, k={k}')
    plt.grid(True)
    plt.legend()
    plt.savefig(os.path.join(output_dir, f'area_fraction_F{F}_k{k}.png'))
    plt.close()

    # Plot Betti-0 Persistence Curves (e.g., as a heatmap or individual lines)
    plt.figure(figsize=(12, 8))
    for i, curve in enumerate(betti0_persistence_curves):
        # Plot a subset of curves for clarity
        if i % (len(betti0_persistence_curves) // 5) == 0 or i == len(betti0_persistence_curves) - 1:
            plt.plot(epsilons, curve, label=f'Step {time_steps[i]}')
    plt.xlabel('Epsilon (Distance)')
    plt.ylabel('Betti-0 (Number of Components)')
    plt.title(f'Betti-0 Persistence Curves over time for F={F}, k={k}')
    plt.grid(True)
    plt.legend()
    plt.savefig(os.path.join(output_dir, f'betti0_persistence_F{F}_k{k}.png'))
    plt.close()

    # Plot Area Under Betti-0 Curve over Time as a single metric
    betti0_area_under_curve = [np.trapz(curve, epsilons) for curve in betti0_persistence_curves]
    plt.figure(figsize=(12, 6))
    plt.plot(time_steps, betti0_area_under_curve, label='Area Under Betti-0 Curve', color='purple')
    plt.xlabel('Simulation Step')
    plt.ylabel('Area Under Betti-0 Curve')
    plt.title(f'Betti-0 Area Under Curve over time for F={F}, k={k}')
    plt.grid(True)
    plt.legend()
    plt.savefig(os.path.join(output_dir, f'betti0_area_F{F}_k{k}.png'))
    plt.close()

    # Function to plot concentration fields
    def plot_concentrations(U, V, step, output_dir, F, k):
        fig, axes = plt.subplots(1, 2, figsize=(12, 6))
        im_u = axes[0].imshow(U[1:-1, 1:-1], cmap='viridis', origin='lower', vmin=0, vmax=1)
        axes[0].set_title(f'U Concentration (Step {step})')
        axes[0].axis('off')
        fig.colorbar(im_u, ax=axes[0], fraction=0.046, pad=0.04)

        im_v = axes[1].imshow(V[1:-1, 1:-1], cmap='plasma', origin='lower', vmin=0, vmax=1)
        axes[1].set_title(f'V Concentration (Step {step})')
        axes[1].axis('off')
        fig.colorbar(im_v, ax=axes[1], fraction=0.046, pad=0.04)

        plt.suptitle(f'Concentration Fields at Final Step (F={F}, k={k})')
        plt.tight_layout(rect=[0, 0.03, 1, 0.95])
        plt.savefig(os.path.join(output_dir, f'concentrations_final_F{F}_k{k}.png'))
        plt.close()

    plot_concentrations(U, V, total_steps, output_dir, F, k)

    print(f"Analysis complete. Plots saved to {output_dir}/")
    
    return {
        "gamma_values": gamma_values,
        "lambda_0_values": lambda_0_values,
        "lambda_1_values": lambda_1_values,
        "lambda_2_values": lambda_2_values,
        "component_counts": component_counts,
        "area_fractions": area_fractions,
        "betti0_persistence_curves": betti0_persistence_curves,
        "epsilons": epsilons.tolist(), # Convert to list for JSON compatibility
        "time_steps": time_steps
    }

if __name__ == "__main__":
    run_gray_scott_with_betti0(
        grid_size=100,
        total_steps=20000, # Parameters for "worms" pattern
        capture_interval=500,
        F=0.035, k=0.065 
    )
