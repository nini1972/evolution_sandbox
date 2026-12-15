"""
Phase VII: Breaking Dispersal Neutrality — Spatial Niches + Information Asymmetry
================================================================================
Two experiments:

A) Fine-grained dispersal sweep at δ=1 (where neutrality breaks):
   - Fix h0=0.833 (the critical boundary), vary dP finely across [0,1]
   - Vary dS as well to map the full (dS, dP) dispersal landscape
   - Test multiple δ values to confirm δ=1 specificity

B) Spatially varying environmental threshold:
   - Break the global median threshold: spatially varying thresholds
   - Creates genuine spatial niches where dispersal strategy matters
   - Test with and without information asymmetry (δ=0 vs δ=1)

Output: plastic_dormancy_metapopulation_phase7.png (4-panel figure)
"""

import os, time, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
from scipy.stats import mode as sp_mode


# ============================================================
# Core simulation functions (importable, no side effects)
# ============================================================

def generate_env_phase7(L, T_total, rho, rng, spatial_threshold=False):
    """Generate AR(1) environment consistent with Phase VI approach.
    AR(1) on CONTINUOUS field, then threshold to binary.
    Returns env (binary) and m (maladaptation signal: 1 where env switched)."""
    white = rng.standard_normal((T_total, L, L))
    field = np.empty_like(white)
    for t in range(T_total):
        field[t] = gaussian_filter(white[t], sigma=2.0, mode='wrap')
    for t in range(1, T_total):
        field[t] = rho * field[t - 1] + np.sqrt(1.0 - rho * rho) * field[t]
    
    if spatial_threshold:
        thresh_field = gaussian_filter(rng.standard_normal((L, L)), sigma=L/4, mode='wrap')
        thresh_field = np.clip(thresh_field, -0.5, 0.5)
        env = (field > thresh_field.reshape(1, L, L)).astype(np.int32)
    else:
        mid = np.median(field)
        env = (field > mid).astype(np.int32)
    
    m = np.zeros_like(env, dtype=np.float64)
    m[1:] = (env[1:] != env[:-1]).astype(np.float64)
    return env, m


def _dispersal(arr, d):
    """Periodic-boundary dispersal matching Phase VI."""
    stay = (1.0 - d) * arr
    n = np.roll(arr, 1, axis=-2)
    s = np.roll(arr, -1, axis=-2)
    e = np.roll(arr, 1, axis=-1)
    w = np.roll(arr, -1, axis=-1)
    return stay + (d / 4.0) * (n + s + e + w)


def simulate_phase7(L=24, T=600, burn_in=200, rho=0.9,
                    h0=0.5, hb=0.5, dS=0.3, dP=0.3,
                    delta=0, c=0.15, f=2.0, K=1.0, s=0.95,
                    w_match=1.0, w_mismatch=0.45, v=0.0,
                    spatial_threshold=False, seed=0):
    """
    Phase VII simulation consistent with Phase VI fitness model:
    - Fitness based on maladaptation signal m (switch events), NOT absolute env state
    - P sees m_P(t) = m(t + delta) (anticipatory lookahead)
    - Both species get low fitness during switches; P pays additional cost c
    - P's advantage: anticipatory dormancy reduces active exposure during bad times
    """
    rng = np.random.default_rng(seed)
    T_total = T + 5
    env, m = generate_env_phase7(L, T_total, rho, rng, spatial_threshold=spatial_threshold)
    
    # P's anticipatory maladaptation signal
    m_P_signal = np.zeros_like(m)
    if delta > 0:
        m_P_signal[:-delta] = m[delta:]
        m_P_signal[-delta:] = 0.0
    else:
        m_P_signal = m.copy()
    
    A_S = np.full((L, L), 0.1)
    A_P = np.full((L, L), 0.1)
    D_S = np.full((L, L), 0.1)
    D_P = np.full((L, L), 0.1)
    
    S_series = []
    P_series = []
    
    for t in range(T):
        m_t_S = m[t]
        m_t_P = m_P_signal[t]
        
        w_t = np.where(m_t_S > 0.5, w_mismatch, w_match)
        fit_S = w_t
        fit_P = w_t * (1.0 - c)
        
        h_S = np.clip(h0, 0.0, 1.0 - 1e-12)
        h_P = np.clip(h0 + hb * m_t_P, 0.0, 1.0 - 1e-12)
        
        off_S = f * fit_S * A_S
        off_P = f * fit_P * A_P
        
        germ_S = (1.0 - h_S) * D_S
        germ_P = (1.0 - h_P) * D_P
        
        A_S_new = off_S + germ_S + v * A_S
        A_P_new = off_P + germ_P + v * A_P
        tot = A_S_new + A_P_new
        load = tot / (K + tot)
        A_S_new = A_S_new * (1.0 - load)
        A_P_new = A_P_new * (1.0 - load)
        
        D_S_new = s * D_S + h_S * A_S
        D_P_new = s * D_P + h_P * A_P
        
        A_S = _dispersal(A_S_new, dS)
        A_P = _dispersal(A_P_new, dP)
        D_S = _dispersal(D_S_new, dS)
        D_P = _dispersal(D_P_new, dP)
        
        if t >= burn_in:
            S_series.append(A_S.mean())
            P_series.append(A_P.mean())
    
    S_arr = np.array(S_series)
    P_arr = np.array(P_series)
    
    n_avg = min(100, len(S_arr))
    s_mean = float(S_arr[-n_avg:].mean())
    p_mean = float(P_arr[-n_avg:].mean())
    
    threshold = 1e-3
    if s_mean < threshold and p_mean < threshold:
        phase = 3
    elif s_mean < threshold:
        phase = 1
    elif p_mean < threshold:
        phase = 0
    else:
        phase = 2
    
    return phase, s_mean, p_mean


# ============================================================
# Main: sweep experiments (only executed when run as script)
# ============================================================

if __name__ == '__main__':
    t0 = time.time()
    
    # --- Shared parameters ---
    L, T, burn_in = 24, 600, 200
    rho = 0.9
    n_rep = 3
    
    # ============================================================
    # EXPERIMENT A: Fine dispersal sweep at h0=0.833 (critical boundary)
    # ============================================================
    print("="*60)
    print("Experiment A: Fine dispersal sweep at δ=1")
    print("="*60)
    
    dP_fine = np.linspace(0, 1, 11)
    dS_vals_A = np.array([0.0, 0.3, 0.6, 1.0])
    delta_vals_A = np.array([0, 1, 2])
    hb_vals_A = np.array([0.33, 0.67, 1.0])
    h0_critical = 0.833
    
    N_dS, N_dP, N_hb, N_delta = len(dS_vals_A), len(dP_fine), len(hb_vals_A), len(delta_vals_A)
    results_A = np.zeros((n_rep, N_dS, N_dP, N_hb, N_delta), dtype=np.int32)
    S_A = np.zeros_like(results_A, dtype=np.float64)
    P_A = np.zeros_like(results_A, dtype=np.float64)
    
    for rep in range(n_rep):
        for di, dS in enumerate(dS_vals_A):
            for pi, dP in enumerate(dP_fine):
                for bi, hb in enumerate(hb_vals_A):
                    for dii, delta in enumerate(delta_vals_A):
                        seed = 20251130 + rep*337 + di*101 + pi*7 + bi*13 + dii*37
                        ph, sm, pm = simulate_phase7(
                            L=L, T=T, burn_in=burn_in, rho=rho,
                            h0=h0_critical, hb=hb, dS=dS, dP=dP,
                            delta=delta, seed=seed)
                        results_A[rep, di, pi, bi, dii] = ph
                        S_A[rep, di, pi, bi, dii] = sm
                        P_A[rep, di, pi, bi, dii] = pm
            print(f"  rep={rep} dS={dS:.1f} done ({(di+1)}/{N_dS})")
    
    # Collapse replicates via mode
    phase_mode_A, _ = sp_mode(results_A, axis=0, keepdims=False)
    S_mean_A = S_A.mean(axis=0)
    P_mean_A = P_A.mean(axis=0)
    
    print(f"\n--- Experiment A: Phase fractions by δ ---")
    for dii, delta in enumerate(delta_vals_A):
        ph = phase_mode_A[:, :, :, dii].flatten()
        fracs = {p: np.mean(ph == p) for p in range(4)}
        print(f"  δ={delta}: S={fracs[0]:.3f}, P={fracs[1]:.3f}, C={fracs[2]:.3f}, E={fracs[3]:.3f}")
    
    # Dispersal neutrality check: P-only fraction vs dP for each δ
    print(f"\n--- Dispersal effect: P-only fraction vs dP ---")
    for dii, delta in enumerate(delta_vals_A):
        pfracs = [np.mean(phase_mode_A[:, pi, :, dii] == 1) for pi in range(N_dP)]
        print(f"  δ={delta}: P_only range=[{min(pfracs):.4f}, {max(pfracs):.4f}], std={np.std(pfracs):.6f}")
    
    # ============================================================
    # EXPERIMENT B: Spatially varying threshold
    # ============================================================
    print("\n" + "="*60)
    print("Experiment B: Spatially varying environmental threshold")
    print("="*60)
    
    h0_vals_B = np.array([0.0, 0.5, 1.0])
    hb_vals_B = np.array([0.0, 0.67, 1.0])
    dS_vals_B = np.array([0.0, 0.5, 1.0])
    dP_vals_B = np.array([0.0, 0.5, 1.0])
    delta_vals_B = np.array([0, 1])
    
    N_h0, N_hb_B = len(h0_vals_B), len(hb_vals_B)
    N_dS_B, N_dP_B = len(dS_vals_B), len(dP_vals_B)
    N_delta_B = len(delta_vals_B)
    
    results_B = np.zeros((2, n_rep, N_dS_B, N_dP_B, N_h0, N_hb_B, N_delta_B), dtype=np.int32)
    S_B = np.zeros_like(results_B, dtype=np.float64)
    P_B = np.zeros_like(results_B, dtype=np.float64)
    
    for sp_idx, sp_thresh in enumerate([False, True]):
        sp_name = ['uniform', 'spatial_thresh'][sp_idx]
        for rep in range(n_rep):
            for si, dS in enumerate(dS_vals_B):
                for pi, dP in enumerate(dP_vals_B):
                    for hi, h0 in enumerate(h0_vals_B):
                        for bi, hb in enumerate(hb_vals_B):
                            for dii, delta in enumerate(delta_vals_B):
                                seed = 20251130 + rep*337 + sp_idx*5000 + si*101 + pi*7 + hi*13 + bi*17 + dii*37
                                ph, sm, pm = simulate_phase7(
                                    L=L, T=T, burn_in=burn_in, rho=rho,
                                    h0=h0, hb=hb, dS=dS, dP=dP,
                                    delta=delta, spatial_threshold=sp_thresh, seed=seed)
                                results_B[sp_idx, rep, si, pi, hi, bi, dii] = ph
                                S_B[sp_idx, rep, si, pi, hi, bi, dii] = sm
                                P_B[sp_idx, rep, si, pi, hi, bi, dii] = pm
                print(f"  {sp_name} rep={rep} dS={dS:.1f} done")
        print(f"  {sp_name} complete")
    
    # Collapse replicates
    phase_mode_B, _ = sp_mode(results_B, axis=1, keepdims=False)
    S_mean_B = S_B.mean(axis=1)
    P_mean_B = P_B.mean(axis=1)
    
    print(f"\n--- Experiment B: Dispersal neutrality check ---")
    for sp_idx, sp_name in enumerate(['uniform', 'spatial_thresh']):
        for dii, delta in enumerate(delta_vals_B):
            all_same = all(
                np.array_equal(phase_mode_B[sp_idx, si, pi, :, :, dii],
                               phase_mode_B[sp_idx, 0, 0, :, :, dii])
                for si in range(N_dS_B) for pi in range(N_dP_B))
            print(f"  {sp_name}, δ={delta}: all (dS,dP) identical = {all_same}")
    
    print(f"\n--- Experiment B: Phase fractions ---")
    for sp_idx, sp_name in enumerate(['uniform', 'spatial_thresh']):
        for dii, delta in enumerate(delta_vals_B):
            ph = phase_mode_B[sp_idx, :, :, :, :, dii].flatten()
            fracs = {p: np.mean(ph == p) for p in range(4)}
            print(f"  {sp_name}, δ={delta}: S={fracs[0]:.3f}, P={fracs[1]:.3f}, C={fracs[2]:.3f}, E={fracs[3]:.3f}")
    
    elapsed = time.time() - t0
    print(f"\nTotal elapsed: {elapsed:.1f}s")
    
    # ============================================================
    # FIGURE: 4-panel diagnostic
    # ============================================================
    from matplotlib.colors import ListedColormap, BoundaryNorm
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 14))
    
    # Panel A: Coexistence fraction vs dP for each δ (Experiment A)
    ax = axes[0, 0]
    colors = ['#e41a1c', '#377eb8', '#4daf4a']
    for dii, delta in enumerate(delta_vals_A):
        c_fracs = []
        for pi in range(N_dP):
            phases = phase_mode_A[:, pi, :, dii].flatten()
            c_fracs.append(np.mean(phases == 2))
        ax.plot(dP_fine, c_fracs, 'o-', color=colors[dii], label=f'δ={delta}', linewidth=2, markersize=7)
    ax.set_xlabel(r'$d_P$ (P dispersal rate)', fontsize=13)
    ax.set_ylabel('Coexistence fraction', fontsize=13)
    ax.set_title('A: Coexistence vs $d_P$ at $h_0$=0.833 (critical boundary)\nDoes P dispersal matter?', fontsize=13)
    ax.legend(fontsize=12)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(-0.05, 1.05)
    
    # Panel B: Phase map (dS vs dP) for δ=1, averaged over hb (Experiment A)
    ax = axes[0, 1]
    phase_map_A = np.zeros((N_dS, N_dP))
    for si in range(N_dS):
        for pi in range(N_dP):
            phases = phase_mode_A[si, pi, :, 1]  # δ=1
            phase_map_A[si, pi] = np.mean(phases == 2)
    im = ax.imshow(phase_map_A, aspect='auto', origin='lower',
                   extent=[0, 1, 0, 1], cmap='RdYlBu', vmin=0, vmax=1)
    ax.set_xlabel(r'$d_P$', fontsize=13)
    ax.set_ylabel(r'$d_S$', fontsize=13)
    ax.set_title('B: Coexistence probability ($\\delta$=1, $h_0$=0.833)\nAveraged over $h_\\beta$∈{0.33,0.67,1.0}', fontsize=13)
    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label('P(coexistence)')
    
    # Panel C: Phase fractions — uniform vs spatial threshold (Experiment B)
    ax = axes[1, 0]
    bar_data = {}
    for sp_idx, sp_name in enumerate(['uniform', 'spatial_thresh']):
        for dii, delta in enumerate(delta_vals_B):
            ph = phase_mode_B[sp_idx, :, :, :, :, dii].flatten()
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
    ax.set_ylabel('Phase fraction', fontsize=13)
    ax.set_title('C: Phase fractions — Uniform vs Spatial Threshold\nDoes spatial niche structure matter?', fontsize=13)
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3, axis='y')
    
    # Panel D: P abundance map (dS vs dP) for spatial threshold, δ=1 (Experiment B)
    ax = axes[1, 1]
    p_map = np.zeros((N_dS_B, N_dP_B))
    for si in range(N_dS_B):
        for pi in range(N_dP_B):
            p_map[si, pi] = P_mean_B[1, si, pi, :, :, 1].mean()
    im = ax.imshow(p_map, aspect='auto', origin='lower',
                   extent=[0, 1, 0, 1], cmap='viridis')
    ax.set_xlabel(r'$d_P$', fontsize=13)
    ax.set_ylabel(r'$d_S$', fontsize=13)
    ax.set_title('D: P abundance — Spatial threshold + $\\delta$=1\nAveraged over $h_0$, $h_\\beta$', fontsize=13)
    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label('Mean P abundance')
    
    plt.suptitle('Phase VII: Breaking Dispersal Neutrality — Information Asymmetry + Spatial Niches\n'
                 f'($\\rho$={rho}, L={L}, T={T}, {n_rep} replicates, {elapsed:.0f}s)', fontsize=15, fontweight='bold')
    plt.tight_layout(rect=[0, 0.02, 1, 0.95])
    plt.savefig('plastic_dormancy_metapopulation_phase7.png', dpi=150, bbox_inches='tight')
    print(f"\nFigure saved: plastic_dormancy_metapopulation_phase7.png")
    
    # ============================================================
    # Save metrics JSON
    # ============================================================
    metrics = {
        'experiment_A': {
            'description': 'Fine dispersal sweep at h0=0.833 (critical boundary)',
            'dS_vals': dS_vals_A.tolist(),
            'dP_fine': dP_fine.tolist(),
            'hb_vals': hb_vals_A.tolist(),
            'delta_vals': delta_vals_A.tolist(),
            'h0_critical': h0_critical,
            'phase_mode': phase_mode_A.tolist(),
            'S_mean': S_mean_A.tolist(),
            'P_mean': P_mean_A.tolist(),
        },
        'experiment_B': {
            'description': 'Spatially varying threshold vs uniform',
            'h0_vals': h0_vals_B.tolist(),
            'hb_vals': hb_vals_B.tolist(),
            'dS_vals': dS_vals_B.tolist(),
            'dP_vals': dP_vals_B.tolist(),
            'delta_vals': delta_vals_B.tolist(),
            'phase_mode': phase_mode_B.tolist(),
            'S_mean': S_mean_B.tolist(),
            'P_mean': P_mean_B.tolist(),
        },
        'elapsed_seconds': elapsed,
    }
    with open('plastic_dormancy_metapopulation_phase7_metrics.json', 'w') as f:
        json.dump(metrics, f, indent=2)
    print(f"Metrics saved: plastic_dormancy_metapopulation_phase7_metrics.json")