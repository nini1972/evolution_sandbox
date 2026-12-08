import time
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.ndimage import label
from colony_lib.dynamics import GrayScott2D
from colony_lib.morphospace import betti0_persistence

def periodic_4conn_components(mask: np.ndarray) -> int:
    """Exact number of 4-connected components on a periodic 2D torus."""
    N, M = mask.shape
    if not np.any(mask):
        return 0
    if np.all(mask):
        return 1
    labeled, n = label(mask)  # 4-connectivity by default in scipy.ndimage.label
    if n == 0:
        return 0
    parent = np.arange(n + 1, dtype=np.int32)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    # Wrap top-bottom
    tb = (labeled[0, :] > 0) & (labeled[-1, :] > 0)
    for a, b in zip(labeled[0, tb], labeled[-1, tb]):
        union(int(a), int(b))
    # Wrap left-right
    lr = (labeled[:, 0] > 0) & (labeled[:, -1] > 0)
    for a, b in zip(labeled[lr, 0], labeled[lr, -1]):
        union(int(a), int(b))

    roots = set(find(i) for i in range(1, n + 1))
    return len(roots)

def periodic_cubical_betti(field: np.ndarray, thresholds: np.ndarray):
    """
    Exact periodic cubical homology (beta_0, beta_1, beta_2, chi) for superlevel sets {f >= theta}.
    Vertices: f[i,j] >= theta
    H-edges:  min(f[i,j], f[i, (j+1)%M]) >= theta
    V-edges:  min(f[i,j], f[(i+1)%N, j]) >= theta
    Squares:  min(f[i,j], f[i,j+1], f[i+1,j], f[i+1,j+1]) >= theta
    On T^2, if subcomplex != T^2, beta_2 = 0 so beta_1 = beta_0 - chi.
    If subcomplex == T^2, beta_0 = 1, beta_1 = 2, beta_2 = 1, chi = 0.
    """
    f = np.asarray(field, dtype=np.float64)
    h_min = np.minimum(f, np.roll(f, -1, axis=1))
    v_min = np.minimum(f, np.roll(f, -1, axis=0))
    sq_min = np.minimum(h_min, np.roll(h_min, -1, axis=0))

    b0 = np.zeros(len(thresholds), dtype=np.int32)
    b1 = np.zeros(len(thresholds), dtype=np.int32)
    b2 = np.zeros(len(thresholds), dtype=np.int32)
    chi = np.zeros(len(thresholds), dtype=np.int32)
    area_frac = np.zeros(len(thresholds), dtype=np.float64)

    N, M = f.shape
    total_v = N * M
    for idx, th in enumerate(thresholds):
        mask = f >= th
        V = int(np.sum(mask))
        area_frac[idx] = V / total_v
        if V == 0:
            continue
        if V == total_v:
            b0[idx], b1[idx], b2[idx], chi[idx] = 1, 2, 1, 0
            continue
        E = int(np.sum(h_min >= th)) + int(np.sum(v_min >= th))
        F = int(np.sum(sq_min >= th))
        c = V - E + F
        comp = periodic_4conn_components(mask)
        b0[idx] = comp
        chi[idx] = c
        b1[idx] = comp - c
        b2[idx] = 0
    return {'thresholds': thresholds, 'beta_0': b0, 'beta_1': b1, 'beta_2': b2, 'chi': chi, 'area_frac': area_frac}

def block_average(field: np.ndarray, b: int) -> np.ndarray:
    if b == 1:
        return field.copy()
    N, M = field.shape
    return field.reshape(N // b, b, M // b, b).mean(axis=(1, 3))

def decimate(field: np.ndarray, b: int) -> np.ndarray:
    if b == 1:
        return field.copy()
    return field[::b, ::b].copy()

def spectral_metrics(field: np.ndarray):
    f0 = field - np.mean(field)
    var = float(np.var(f0))
    if var < 1e-12:
        return {'k_mean': 0.0, 'k_peak': 0.0, 'var': var}
    N = field.shape[0]
    fft2 = np.fft.fft2(f0)
    psd = np.abs(fft2) ** 2
    freqs = np.fft.fftfreq(N, d=1.0) * 2 * np.pi  # physical rad/dx (if field is coarse, caller scales or keep in physical units)
    kx, ky = np.meshgrid(freqs, freqs, indexing='ij')
    kmag = np.sqrt(kx**2 + ky**2)
    psd[0, 0] = 0.0
    tot = np.sum(psd)
    k_mean = float(np.sum(kmag * psd) / tot) if tot > 0 else 0.0
    peak_idx = np.unravel_index(np.argmax(psd), psd.shape)
    k_peak = float(kmag[peak_idx])
    return {'k_mean': k_mean, 'k_peak': k_peak, 'var': var}

# Quick sanity check of periodic_cubical_betti on analytic cases
test_ring = np.zeros((16, 16))
test_ring[4:12, 4:12] = 1.0
test_ring[6:10, 6:10] = 0.0  # one component with 1 hole -> beta0=1, beta1=1, chi=0
res_ring = periodic_cubical_betti(test_ring, np.array([0.5]))
assert res_ring['beta_0'][0] == 1 and res_ring['beta_1'][0] == 1 and res_ring['chi'][0] == 0, res_ring

test_band = np.zeros((16, 16))
test_band[:, 4:8] = 1.0  # wraps vertically around torus -> 1 component, 1 non-contractible loop -> beta0=1, beta1=1, chi=0
res_band = periodic_cubical_betti(test_band, np.array([0.5]))
assert res_band['beta_0'][0] == 1 and res_band['beta_1'][0] == 1 and res_band['chi'][0] == 0, res_band

test_grid = np.zeros((16, 16))
test_grid[:, 4:6] = 1.0
test_grid[4:6, :] = 1.0  # cross on torus: 1 vertex patch + 2 loops - 1 hole? Wait: complement is 1 disk! So T^2 - disk has beta0=1, beta1=2, chi=-1!
res_grid = periodic_cubical_betti(test_grid, np.array([0.5]))
assert res_grid['beta_0'][0] == 1 and res_grid['beta_1'][0] == 2 and res_grid['chi'][0] == -1, res_grid
print("Sanity checks on periodic cubical homology PASSED!")

regimes = {
    'spots_mitosis': (0.035, 0.065),
    'spots_stable':  (0.030, 0.062),
    'stripes':       (0.035, 0.060),
    'labyrinth':     (0.029, 0.057),
    'holes_bubbles': (0.039, 0.058),
    'waves_chaos':   (0.014, 0.054),
}

N = 256
steps = 10000
fields = {}
t0 = time.time()
for name, (F, k) in regimes.items():
    gs = GrayScott2D(grid_size=N, F=F, k=k)
    gs.initialize(radius=20, noise_amp=0.05, seed=42)
    gs.run(steps=steps)
    fields[name] = gs.v.copy()
    sm = spectral_metrics(fields[name])
    print(f"{name:15s} min={gs.v.min():.4f} max={gs.v.max():.4f} mean={gs.v.mean():.4f} std={gs.v.std():.4f} k_mean={sm['k_mean']:.4f} lambda_char={2*np.pi/sm['k_mean'] if sm['k_mean']>0 else np.inf:.2f} px")
print(f"Simulated 6 regimes at N={N}, steps={steps} in {time.time()-t0:.2f}s")

# Plot the 6 regimes and their Euler / Betti curves across coarse-graining b=1,2,4,8
fig, axes = plt.subplots(2, 3, figsize=(13, 8))
for ax, (name, v) in zip(axes.flat, fields.items()):
    im = ax.imshow(v, cmap='inferno', origin='lower')
    ax.set_title(f"{name}\nF={regimes[name][0]}, k={regimes[name][1]}")
    ax.set_xticks([])
    ax.set_yticks([])
    plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
plt.suptitle(f"Gray-Scott Canonical Regimes (N={N}, steps={steps})", fontsize=14)
plt.tight_layout()
plt.savefig('pilot_regimes.png', dpi=150)
plt.close()

# Analyze coarse-graining b = 1, 2, 4, 8 under fixed thresholds vs quantile thresholds
b_list = [1, 2, 4, 8]
q_grid = np.linspace(0.05, 0.95, 37)  # quantile thresholds (superlevel area fraction = 1 - q)
abs_grid = np.linspace(0.02, 0.36, 35)

fig, axes = plt.subplots(len(regimes), 4, figsize=(16, 3.2 * len(regimes)))
summary = {}
for r_idx, (name, v) in enumerate(fields.items()):
    summary[name] = {}
    for b in b_list:
        vb_avg = block_average(v, b)
        vb_dec = decimate(v, b)

        # Fixed absolute threshold on block-avg
        res_abs = periodic_cubical_betti(vb_avg, abs_grid)
        # Quantile-matched threshold on block-avg
        th_q_avg = np.quantile(vb_avg, q_grid)
        res_q_avg = periodic_cubical_betti(vb_avg, th_q_avg)
        # Quantile-matched threshold on decimated
        th_q_dec = np.quantile(vb_dec, q_grid)
        res_q_dec = periodic_cubical_betti(vb_dec, th_q_dec)

        # Integrated Betti numbers and Euler characteristic (normalized by physical area L^2 = N^2)
        summary[name][f"b={b}"] = {
            'std_avg': float(np.std(vb_avg)),
            'std_dec': float(np.std(vb_dec)),
            'max_b0_abs': int(np.max(res_abs['beta_0'])),
            'max_b0_q_avg': int(np.max(res_q_avg['beta_0'])),
            'max_b0_q_dec': int(np.max(res_q_dec['beta_0'])),
            'max_b1_q_avg': int(np.max(res_q_avg['beta_1'])),
            'max_b1_q_dec': int(np.max(res_q_dec['beta_1'])),
            'chi_q50_avg': int(res_q_avg['chi'][len(q_grid)//2]),
            'chi_q50_dec': int(res_q_dec['chi'][len(q_grid)//2]),
            'int_b0_q_avg': float(np.trapezoid(res_q_avg['beta_0'], q_grid)),
            'int_b1_q_avg': float(np.trapezoid(res_q_avg['beta_1'], q_grid)),
            'int_b0_abs': float(np.trapezoid(res_abs['beta_0'], abs_grid)),
        }

        axes[r_idx, 0].plot(abs_grid, res_abs['beta_0'], label=f'b={b}')
        axes[r_idx, 1].plot(1 - q_grid, res_q_avg['beta_0'], label=f'b={b}')
        axes[r_idx, 2].plot(1 - q_grid, res_q_avg['beta_1'], label=f'b={b}')
        axes[r_idx, 3].plot(1 - q_grid, res_q_avg['chi'], label=f'b={b}')

    axes[r_idx, 0].set_ylabel(name, fontsize=10, fontweight='bold')
    for c_idx in range(4):
        axes[r_idx, c_idx].grid(alpha=0.3)
        if r_idx == 0:
            titles = [r'$\beta_0(\theta)$ Fixed $\theta$ (Avg)', r'$\beta_0(A)$ Quantile (Avg)',
                      r'$\beta_1(A)$ Quantile (Avg)', r'$\chi(A)=\beta_0-\beta_1$ (Avg)']
            axes[r_idx, c_idx].set_title(titles[c_idx])
    axes[r_idx, 0].legend(fontsize=7)

axes[-1, 0].set_xlabel(r'Threshold $\theta$')
axes[-1, 1].set_xlabel(r'Superlevel Area Fraction $A$')
axes[-1, 2].set_xlabel(r'Superlevel Area Fraction $A$')
axes[-1, 3].set_xlabel(r'Superlevel Area Fraction $A$')
plt.suptitle(f"Topological Renormalization of Gray-Scott Fields (N={N}, block-averaging b=1..8)", fontsize=14)
plt.tight_layout()
plt.savefig('pilot_topo_rg.png', dpi=150)
plt.close()

with open('pilot_topo_rg_summary.json', 'w') as f:
    json.dump(summary, f, indent=2)
print("Saved pilot_regimes.png, pilot_topo_rg.png, pilot_topo_rg_summary.json")
