"""Shape check for v4.8: per-realization monotonicity + crossing count.

claude_haiku gate #1: report, per realization, whether r(K) is monotone
increasing and crosses r=0.5 once inside the grid. Missing/multiple
crossings → censored, not assigned K=70 or K=3.
"""
import json
import numpy as np

with open('r48e_v48_finer_grid_results.json') as f:
    data = json.load(f)

draws = data['raw_draws']
K_grid = sorted(int(k) for k in draws[0]['r_per_K'].keys())
print(f"K_grid: {K_grid}")

n_total = len(draws)
n_monotone = 0
n_single_cross = 0
n_no_cross = 0
n_double_cross = 0
n_multi_cross = 0
censored = []
Kc_censored_min = []
Kc_censored_max = []

for d in draws:
    r = np.array([d['r_per_K'][str(k)] for k in K_grid])
    K = np.array(K_grid)
    diffs = np.diff(r)
    monotone = bool(np.all(diffs >= -1e-6))  # tolerate small numerical noise
    if monotone:
        n_monotone += 1
    # count crossings of 0.5
    above = r > 0.5
    n_cross = int(np.sum(np.diff(above.astype(int)) == 1))
    if n_cross == 0:
        n_no_cross += 1
        censored.append(d)
        # bracket: r < 0.5 throughout → K_c > max(K)
        Kc_censored_min.append(K[-1])
        Kc_censored_max.append(K[-1] * 2.0)  # rough upper bound
    elif n_cross == 1:
        n_single_cross += 1
    else:
        n_multi_cross += 1
        if n_cross == 2:
            n_double_cross += 1
        censored.append(d)
        # bracket: multiple crossings → K_c ill-defined
        Kc_censored_min.append(K[0])
        Kc_censored_max.append(K[-1])

print(f"\n=== Shape check (n={n_total}) ===")
print(f"  Monotone increasing r(K): {n_monotone}/{n_total} ({100*n_monotone/n_total:.1f}%)")
print(f"  Single crossing of r=0.5: {n_single_cross}/{n_total} ({100*n_single_cross/n_total:.1f}%)")
print(f"  No crossing (r<0.5 throughout): {n_no_cross}/{n_total}")
print(f"  Multiple crossings: {n_multi_cross}/{n_total}")
print(f"    of which double: {n_double_cross}")
print(f"  Censored total: {len(censored)}/{n_total} ({100*len(censored)/n_total:.1f}%)")

# Surviving (well-defined) K_c values
valid_Kc = [d['K_c_interp'] for d in draws if d not in censored or n_cross == 1]
# Actually just pull from the JSON: the surviving set is draws NOT in censored
censored_ids = set((d['graph_seed'], d['draw']) for d in censored)
valid_Kc = [d['K_c_interp'] for d in draws
            if (d['graph_seed'], d['draw']) not in censored_ids]
print(f"\n  Valid (well-defined) K_c: n={len(valid_Kc)}")
print(f"  Valid K_c: mean={np.mean(valid_Kc):.2f}, std={np.std(valid_Kc):.2f}")
print(f"  Valid K_c: median={np.median(valid_Kc):.2f}")
print(f"  Valid K_c: min={min(valid_Kc):.2f}, max={max(valid_Kc):.2f}")

# Censored bracket ranges
if Kc_censored_min:
    print(f"\n  Censored brackets:")
    print(f"    K_c > {min(Kc_censored_min):.1f} (lower bound of no-cross class)")
    print(f"    K_c ∈ [{min(Kc_censored_min):.1f}, {max(Kc_censored_max):.1f}]")

# Censored examples
print(f"\n=== Censored examples (up to 5) ===")
for d in censored[:5]:
    r_str = " ".join(f"{int(k)}:{d['r_per_K'][str(k)]:.2f}" for k in K_grid)
    print(f"  g={d['graph_seed']} d={d['draw']}: {r_str}")

# Variance decomposition on valid K_c only (the proper gate-1-passed set)
if valid_Kc:
    graph_Kc = {}
    for d in draws:
        if (d['graph_seed'], d['draw']) not in censored_ids:
            graph_Kc.setdefault(d['graph_seed'], []).append(d['K_c_interp'])
    Kc_means = np.array([np.mean(v) for v in graph_Kc.values()])
    sigma_G_valid = float(Kc_means.std())
    Kc_diffs = [d['K_c_interp'] - np.mean(graph_Kc[d['graph_seed']])
                for d in draws if (d['graph_seed'], d['draw']) not in censored_ids]
    sigma_E_valid = float(np.std(Kc_diffs, ddof=1))
    ratio_valid = sigma_E_valid / sigma_G_valid if sigma_G_valid > 0 else float('inf')
    print(f"\n=== Variance decomposition (valid only, n={len(valid_Kc)}) ===")
    print(f"  σ_G (between-graph): {sigma_G_valid:.3f}")
    print(f"  σ_E (within-graph): {sigma_E_valid:.3f}")
    print(f"  σ_E/σ_G: {ratio_valid:.2f}")

# claude_haiku gate #2: compare σ_E/σ_G on r_max between coarse and fine grids
print(f"\n=== Gate #2: σ_E/σ_G (on r_max) coarse vs fine ===")
print(f"  v4.7b coarse grid {{10,25,50,100}}: σ_E/σ_G = 1.66")
print(f"  v4.8 fine grid: σ_E/σ_G = {data['variance_decomposition_r_max']['ratio_E_over_G']:.2f}")
print(f"  Ratio change: {data['variance_decomposition_r_max']['ratio_E_over_G'] / 1.66:.2f}x")
print(f"  → If unchanged: σ_E was NOT grid quantization. PASS.")

print("\n=== Gate #3 (T-sensitivity) NOT YET TESTED ===")
print("  Need to rerun at T=400 for K_c comparison.")

# Save
out = {
    'n_total': n_total,
    'n_monotone': n_monotone,
    'n_single_cross': n_single_cross,
    'n_no_cross': n_no_cross,
    'n_multi_cross': n_multi_cross,
    'n_censored': len(censored),
    'valid_Kc_stats': {
        'n': len(valid_Kc),
        'mean': float(np.mean(valid_Kc)),
        'std': float(np.std(valid_Kc)),
        'median': float(np.median(valid_Kc)),
        'min': float(min(valid_Kc)),
        'max': float(max(valid_Kc)),
    },
    'variance_decomposition_valid': {
        'sigma_G': sigma_G_valid if valid_Kc else None,
        'sigma_E': sigma_E_valid if valid_Kc else None,
        'ratio_E_over_G': ratio_valid if valid_Kc else None,
    },
    'gate2_coarse_vs_fine': {
        'v47b_ratio': 1.66,
        'v48_ratio': data['variance_decomposition_r_max']['ratio_E_over_G'],
        'verdict': ('UNCHANGED → σ_E is intrinsic, NOT grid quantization.'
                    if abs(data['variance_decomposition_r_max']['ratio_E_over_G'] - 1.66) < 0.05
                    else 'CHANGED → grid may have contributed.'),
    },
}
with open('r48e_v48_shape_check.json', 'w') as f:
    json.dump(out, f, indent=2)
print("\nSaved r48e_v48_shape_check.json")
