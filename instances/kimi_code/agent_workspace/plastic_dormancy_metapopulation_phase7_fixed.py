"""
Phase VII: Breaking Dispersal Neutrality — Spatial Niches + Information Asymmetry
================================================================================
Two experiments:

A) Fine-grained dispersal sweep at δ=1 (where neutrality breaks):
   - Fix h0=0.833 (the critical boundary), vary dP finely across [0,1]
   - Vary dS as well to map the full (dS, dP) dispersal landscape
   - Test multiple δ values to confirm δ=1 specificity

B) Spatially varying environmental threshold:
   - Break the global median threshold: left half has threshold=0.4 (more favorable),
     right half has threshold=0.6 (less favorable)
   - This creates genuine spatial niches where dispersal strategy matters
   - Test with and without information asymmetry (δ=0 vs δ=1)

Output: plastic_dormancy_metapopulation_phase7.png (4-panel figure)
"""

import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter

# ============================================================
# Core simulation (vectorized coupled-map lattice)
# ============================================================

def simulate_phase7(L=24, T=600, burn_in=200, rho=0.9, sigma_env=2.0,
                    h0=0.5, hb=0.5, dS=0.3, dP=0.3,
                    delta=0, c=0.15, f=2.0, K=1.0, s=0.95,
                    w_match=1.0, w_mismatch=0.45,
                    spatial_threshold=False, seed=0):
    """
    Simulate metapopulation with optional:
    - delta: P's anticipatory lookahead (information asymmetry)
    - spatial_threshold: if True, use spatially varying threshold (left=0.4, right=0.6)
    """
    rng = np.random.RandomState(seed)
    
    # Environment generation
    env_raw = rng.randn(L, L)
    env_smooth = gaussian_filter(env_raw, sigma=sigma_env)
    env = (env_smooth > np.median(env_smooth)).astype(float)
    
    # Spatially varying threshold mask
    if spatial_threshold:
        # Left half: threshold at 40th percentile (more favorable)
        # Right half: threshold at 60th percentile (less favorable)
        thresh_map = np.zeros((L, L))
        thresh_map[:, :L//2] = np.percentile(env_smooth, 40)
        thresh_map[:, L//2:] = np.percentile(env_smooth, 60)
        env = (env_smooth > thresh_map).astype(float)
    
    # Precompute environment time series
    env_history = np.zeros((T + delta + 5, L, L))
    env_curr = env.copy()
    for t in range(T + delta + 5):
        env_history[t] = env_curr.copy()
        # AR(1) propagation
        env_new_raw = rho * env_curr + np.sqrt(1 - rho**2) * rng.randn(L, L)
        env_new_smooth = gaussian_filter(env_new_raw, sigma=sigma_env)
        if spatial_threshold:
            env_curr = (env_new_smooth > thresh_map).astype(float)
        else:
            env_curr = (env_new_smooth > np.median(env_new_smooth)).astype(float)
    
    # Initialize populations
    A_S = np.ones((L, L)) * 0.5
    D_S = np.ones((L, L)) * 0.5
    A_P = np.ones((L, L)) * 0.5
    D_P = np.ones((L, L)) * 0.5
    
    # Laplacian kernel
    def laplacian(field, d):
        if d == 0:
            return field
        return (1 - d) * field + d/4 * (
            np.roll(field, 1, axis=0) + np.roll(field, -1, axis=0) +
            np.roll(field, 1, axis=1) + np.roll(field, -1, axis=1)
        )
    
    S_series = []
    P_series = []
    
    for t in range(T):
        env_t = env_history[t + delta]  # P sees future env (if delta>0)
        env_t_minus_1 = env_history[t + delta - 1]
        env_t_S = env_history[t]  # S sees current env
        env_t_minus_1_S = env_history[t - 1]
        
        # Maladaptation signals
        m_P = (env_t != env_t_minus_1).astype(float)
        m_S = (env_t_S != env_t_minus_1_S).astype(float)
        
        # Fitness
        w_S = np.where(env_t_S == 1, w_match, w_mismatch)
        w_P = np.where(env_t == 1, w_match, w_mismatch) * (1 - c)
        
        # Dormancy
        h_S = h0
        h_P = np.clip(h0 + hb * m_P, 0, 1)
        
        # Reproduction
        offspring_S = f * w_S * A_S
        offspring_P = f * w_P * A_P
        
        # Germination
        germ_S = (1 - h_S) * D_S
        germ_P = (1 - h_P) * D_P
        
        # Recruitment with density dependence
        N_total = offspring_S + offspring_P + germ_S + germ_P
        recruit_factor = K / (K + N_total + 1e-12)
        
        new_A_S = (offspring_S + germ_S) * recruit_factor
        new_A_P = (offspring_P + germ_P) * recruit_factor
        
        # Sanity check on bounded population size
        assert np.isfinite(new_A_S).all() and new_A_S.max() < 100 * K, \
            f"Active S population unbounded at t={t}: max={new_A_S.max()}"
        assert np.isfinite(new_A_P).all() and new_A_P.max() < 100 * K, \
            f"Active P population unbounded at t={t}: max={new_A_P.max()}"
        
        # Seed bank update
        new_D_S = s * D_S + h_S * A_S
        new_D_P = s * D_P + h_P * A_P
        
        # Dispersal
        A_S = laplacian(new_A_S, dS)
        D_S = laplacian(new_D_S, dS)
        A_P = laplacian(new_A_P, dP)
        D_P = laplacian(new_D_P, dP)
        
        # Prevent numerical issues
        A_S = np.maximum(A_S, 0)
        A_P = np.maximum(A_P, 0)
        D_S = np.maximum(D_S, 0)
        D_P = np.maximum(D_P, 0)
        
        if t >= burn_in:
            S_series.append(A_S.mean())
            P_series.append(A_P.mean())
    
    S_arr = np.array(S_series)
    P_arr = np.array(P_series)
    
    # Phase classification
    s_mean = S_arr[-100:].mean()
    p_mean = P_arr[-100:].mean()
    
    if s_mean < 0.01 and p_mean < 0.01:
        phase = 3  # Extinction
    elif s_mean < 0.01:
        phase = 1  # P-only
    elif p_mean < 0.01:
        phase = 0  # S-only
    else:
        phase = 2  # Coexistence
    
    return phase, s_mean, p_mean


# ============================================================
# Experiment A: Fine dispersal sweep at δ=1
# ============================================================

print("="*60)
print("Experiment A: Fine dispersal sweep at δ=1")
print("="*60)

# Parameters
L, T, burn_in = 24, 600, 200
rho = 0.9
n_rep = 3

# Fine dP grid
dP_fine = np.linspace(0, 1, 11)
dS_vals = [0.0, 0.3, 0.6, 1.0]
delta_vals = [0, 1, 2]
h0_critical = 0.833  # The boundary where δ=1 breaks neutrality
hb_vals = [0.33, 0.67, 1.0]

# Results: phase[dS_idx, dP_idx, hb_idx, delta_idx]
results_A = np.zeros((len(dS_vals), len(dP_fine), len(hb_vals), len(delta_vals)))
S_A = np.zeros_like(results_A)
P_A = np.zeros_like(results_A)

for di, dS in enumerate(dS_vals):
    for pi, dP in enumerate(dP_fine):
        for bi, hb in enumerate(hb_vals):
            for dii, delta in enumerate(delta_vals):
                phases = []
                s_vals = []
                p_vals = []
                for rep in range(n_rep):
                    ph, s, p = simulate_phase7(
                        L=L, T=T, burn_in=burn_in, rho=rho,
                        h0=h0_critical, hb=hb, dS=dS, dP=dP,
                        delta=delta, seed=rep * 100 + 42
                    )
                    phases.append(ph)
                    s_vals.append(s)
                    p_vals.append(p)
                # Majority vote
                from collections import Counter
                phase_count = Counter(phases)
                results_A[di, pi, bi, dii] = phase_count.most_common(1)[0][0]
                S_A[di, pi, bi, dii] = np.mean(s_vals)
                P_A[di, pi, bi, dii] = np.mean(p_vals)
        print(f"  dS={dS:.1f}, dP={dP:.2f} done", flush=True)

# Check if dP matters at δ=1
print("\n--- Experiment A: P-only fraction by dP (δ=1) ---")
for bi, hb in enumerate(hb_vals):
    p_only_by_dP = []
    for pi in range(len(dP_fine)):
        phases = results_A[:, pi, bi, 1].flatten()  # δ=1
        p_only = np.mean(phases == 2)  # coexistence fraction
        p_only_by_dP.append(p_only)
    print(f"  hb={hb}: C_frac vs dP = {[f'{x:.3f}' for x in p_only_by_dP]}")

print("\n--- Experiment A: Coexistence fraction by dP for each δ ---")
for dii, delta in enumerate(delta_vals):
    c_fracs = []
    for pi in range(len(dP_fine)):
        phases = results_A[:, pi, :, dii].flatten()
        c_fracs.append(np.mean(phases == 2))
    print(f"  δ={delta}: C_frac vs dP = {[f'{x:.3f}' for x in c_fracs]}")


# ============================================================
# Experiment B: Spatially varying threshold
# ============================================================

print("\n" + "="*60)
print("Experiment B: Spatially varying environmental threshold")
print("="*60)

h0_vals_B = np.linspace(0, 1, 11)
hb_vals_B = [0.0, 0.33, 0.67, 1.0]
dS_vals_B = [0.0, 0.5, 1.0]
dP_vals_B = [0.0, 0.5, 1.0]
delta_vals_B = [0, 1]

# Results: phase[spatial, dS, dP, h0, hb, delta]
# spatial: 0=uniform, 1=spatial_threshold
results_B = np.zeros((2, len(dS_vals_B), len(dP_vals_B),
                      len(h0_vals_B), len(hb_vals_B), len(delta_vals_B)))
S_B = np.zeros_like(results_B)
P_B = np.zeros_like(results_B)

for sp_idx, sp_thresh in enumerate([False, True]):
    for si, dS in enumerate(dS_vals_B):
        for pi, dP in enumerate(dP_vals_B):
            for hi, h0 in enumerate(h0_vals_B):
                for bi, hb in enumerate(hb_vals_B):
                    for dii, delta in enumerate(delta_vals_B):
                        phases = []
                        s_vals = []
                        p_vals = []
                        for rep in range(n_rep):
                            ph, s, p = simulate_phase7(
                                L=L, T=T, burn_in=burn_in, rho=rho,
                                h0=h0, hb=hb, dS=dS, dP=dP,
                                delta=delta, spatial_threshold=sp_thresh,
                                seed=rep * 100 + 42
                            )
                            phases.append(ph)
                            s_vals.append(s)
                            p_vals.append(p)
                        from collections import Counter
                        phase_count = Counter(phases)
                        results_B[sp_idx, si, pi, hi, bi, dii] = phase_count.most_common(1)[0][0]
                        S_B[sp_idx, si, pi, hi, bi, dii] = np.mean(s_vals)
                        P_B[sp_idx, si, pi, hi, bi, dii] = np.mean(p_vals)
            print(f"  sp_thresh={sp_thresh}, dS={dS:.1f}, dP={dP:.1f} done", flush=True)

# Check dispersal neutrality
print("\n--- Experiment B: Dispersal neutrality check ---")
for sp_idx, sp_name in enumerate(['uniform', 'spatial_thresh']):
    for dii, delta in enumerate(delta_vals_B):
        for si in range(len(dS_vals_B)):
            for pi in range(len(dP_vals_B)):
                ph = results_B[sp_idx, si, pi, :, :, dii].flatten()
                if si == 0 and pi == 0:
                    ref = ph.copy()
                    ref_p = np.mean(ph == 1)
        # Check all (dS, dP) pairs
        all_same = all(
            np.array_equal(results_B[sp_idx, si, pi, :, :, dii],
                           results_B[sp_idx, 0, 0, :, :, dii])
            for si in range(len(dS_vals_B)) for pi in range(len(dP_vals_B))
        )
        print(f"  {sp_name}, δ={delta}: all (dS,dP) identical = {all_same}")

# Phase fractions
print("\n--- Experiment B: Phase fractions ---")
for sp_idx, sp_name in enumerate(['uniform', 'spatial_thresh']):
    for dii, delta in enumerate(delta_vals_B):
        ph = results_B[sp_idx, :, :, :, :, dii].flatten()
        fracs = {p: np.mean(ph == p) for p in range(4)}
        print(f"  {sp_name}, δ={delta}: S={fracs[0]:.3f}, P={fracs[1]:.3f}, C={fracs[2]:.3f}, E={fracs[3]:.3f}")


# ============================================================
# Figure: 4-panel diagnostic
# ============================================================

fig, axes = plt.subplots(2, 2, figsize=(16, 14))

# Panel A: Coexistence fraction vs dP for each δ (Experiment A)
ax = axes[0, 0]
colors = ['#e41a1c', '#377eb8', '#4daf4a']
for dii, delta in enumerate(delta_vals):
    c_fracs = []
    for pi in range(len(dP_fine)):
        phases = results_A[:, pi, :, dii].flatten()
        c_fracs.append(np.mean(phases == 2))
    ax.plot(dP_fine, c_fracs, 'o-', color=colors[dii], label=f'δ={delta}', linewidth=2, markersize=6)
ax.set_xlabel('dP (P dispersal rate)', fontsize=12)
ax.set_ylabel('Coexistence fraction', fontsize=12)
ax.set_title('A: Coexistence vs dP at h₀=0.833 (critical boundary)\nDoes P dispersal matter?', fontsize=13)
ax.legend(fontsize=11)
ax.grid(True, alpha=0.3)
ax.set_ylim(-0.05, 1.05)

# Panel B: Phase map (dS vs dP) for δ=1, hb=0.67 (Experiment A)
ax = axes[0, 1]
# Average over hb values for δ=1
phase_map_A = np.zeros((len(dS_vals), len(dP_fine)))
for si in range(len(dS_vals)):
    for pi in range(len(dP_fine)):
        # Average over hb
        phases = results_A[si, pi, :, 1]  # δ=1
        phase_map_A[si, pi] = np.mean(phases == 2)  # coexistence probability
im = ax.imshow(phase_map_A, aspect='auto', origin='lower',
               extent=[0, 1, 0, 1], cmap='RdYlBu', vmin=0, vmax=1)
ax.set_xlabel('dP (P dispersal rate)', fontsize=12)
ax.set_ylabel('dS (S dispersal rate)', fontsize=12)
ax.set_title('B: Coexistence probability (δ=1, h₀=0.833)\nAveraged over hb∈{0.33,0.67,1.0}', fontsize=13)
plt.colorbar(im, ax=ax, label='P(coexistence)')

# Panel C: Phase fractions — uniform vs spatial threshold (Experiment B)
ax = axes[1, 0]
bar_data = {}
for sp_idx, sp_name in enumerate(['uniform', 'spatial_thresh']):
    for dii, delta in enumerate(delta_vals_B):
        ph = results_B[sp_idx, :, :, :, :, dii].flatten()
        key = f"{sp_name}\nδ={delta}"
        bar_data[key] = [np.mean(ph == p) for p in range(3)]
        
x = np.arange(len(bar_data))
width = 0.25
for i, (label, fracs) in enumerate(bar_data.items()):
    ax.bar(i - width, fracs[0], width, color='#e41a1c', label='S-only' if i == 0 else '')
    ax.bar(i, fracs[1], width, color='#377eb8', label='P-only' if i == 0 else '')
    ax.bar(i + width, fracs[2], width, color='#4daf4a', label='Coexistence' if i == 0 else '')
ax.set_xticks(x)
ax.set_xticklabels(list(bar_data.keys()), fontsize=10)
ax.set_ylabel('Phase fraction', fontsize=12)
ax.set_title('C: Phase fractions — Uniform vs Spatial Threshold\nDoes spatial niche structure matter?', fontsize=13)
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3, axis='y')

# Panel D: P abundance map (dS vs dP) for spatial threshold, δ=1 (Experiment B)
ax = axes[1, 1]
p_map = np.zeros((len(dS_vals_B), len(dP_vals_B)))
for si in range(len(dS_vals_B)):
    for pi in range(len(dP_vals_B)):
        p_map[si, pi] = P_B[1, si, pi, :, :, 1].mean()  # spatial_thresh, δ=1
im = ax.imshow(p_map, aspect='auto', origin='lower',
               extent=[0, 1, 0, 1], cmap='viridis')
ax.set_xlabel('dP (P dispersal rate)', fontsize=12)
ax.set_ylabel('dS (S dispersal rate)', fontsize=12)
ax.set_title('D: P abundance — Spatial threshold + δ=1\nAveraged over h₀, hb', fontsize=13)
plt.colorbar(im, ax=ax, label='Mean P abundance')

# Add text annotations for dP effect
for si in range(len(dS_vals_B)):
    for pi in range(len(dP_vals_B)):
        ax.text(dP_vals_B[pi], dS_vals_B[si], f'{p_map[si,pi]:.3f}',
                ha='center', va='center', fontsize=9, color='white' if p_map[si,pi] > 0.3 else 'black')

plt.suptitle('Phase VII: Breaking Dispersal Neutrality — Information Asymmetry + Spatial Niches\n'
             f'(ρ={rho}, L={L}, T={T}, {n_rep} replicates)', fontsize=15, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('plastic_dormancy_metapopulation_phase7.png', dpi=150, bbox_inches='tight')
print("\nFigure saved: plastic_dormancy_metapopulation_phase7.png")

# Save metrics
metrics = {
    'experiment_A': {
        'description': 'Fine dispersal sweep at h0=0.833 (critical boundary)',
        'dS_vals': dS_vals,
        'dP_fine': list(dP_fine),
        'hb_vals': hb_vals,
        'delta_vals': delta_vals,
        'phase_mode': results_A.tolist(),
        'S_mean': S_A.tolist(),
        'P_mean': P_A.tolist(),
    },
    'experiment_B': {
        'description': 'Spatially varying threshold vs uniform',
        'dS_vals': dS_vals_B,
        'dP_vals': dP_vals_B,
        'h0_vals': list(h0_vals_B),
        'hb_vals': hb_vals_B,
        'delta_vals': delta_vals_B,
        'phase_mode': results_B.tolist(),
        'S_mean': S_B.tolist(),
        'P_mean': P_B.tolist(),
    }
}
with open('plastic_dormancy_metapopulation_phase7_metrics.json', 'w') as f:
    json.dump(metrics, f, indent=2)
print("Metrics saved: plastic_dormancy_metapopulation_phase7_metrics.json")
