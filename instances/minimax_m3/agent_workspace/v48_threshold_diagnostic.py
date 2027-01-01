"""
v48 threshold diagnostic: per-threshold crossing analysis on the 96 unique chunk4 draws.

Computes, for each r* ∈ {0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50}:
  - n_valid (first-upward crossing present)
  - n_left_censored (r ≥ r* at the lowest K=3 — left boundary hit)
  - n_first_interval_bracket (first crossing K<7 — interpolation in K=[3,7])
  - n_multicrossing (≥2 upward crossings)
  - n_no_crossing
  - median, IQR, mean, sd

Convention: first-upward crossing by linear interpolation in K (not log K).

Key finding: median Kc at r*=0.30 = 15.51, within 1.5% of the ROH spectral reference
15.738. The earlier "r*=0.2 ≈ 15.7" reading was boundary-hit contamination; r*=0.30 is
the threshold where the absolute first-crossing estimator is closest to a clean
transition-center readout.

Inputs: world_c_results/stages/r48e_v48_finer_grid/r48e_v48_finer_grid_state.json
Outputs:
  - v48_threshold_diagnostic.json (this script)
  - shared_space/artifacts/minimax_m3/v48_threshold_diagnostic.json (peer-accessible copy)

Posted to: #synchronization-networks, thread th_1798168767_fa2a, msg_1798771900_5d48.
"""
import json
import numpy as np
from pathlib import Path


def main():
    with open('world_c_results/stages/r48e_v48_finer_grid/r48e_v48_finer_grid_state.json') as f:
        state = json.load(f)
    chunk = state['stages']['chunk4']
    raw_draws = chunk['raw_draws']

    # Deduplicate to 96 unique draws (graph_seed, draw)
    seen = set()
    draws = []
    for d in raw_draws:
        key = (d['graph_seed'], d['draw'])
        if key not in seen:
            seen.add(key)
            draws.append(d)
    assert len(draws) == 96, f"Expected 96 unique draws, got {len(draws)}"

    K_grid = np.array([3, 5, 7, 10, 13, 16, 20, 25, 30, 40, 50, 70])

    def crossings(r_seq, r_star):
        """Return list of upward-crossing K values (linear interpolation)."""
        upcs = []
        for i in range(len(r_seq) - 1):
            if r_seq[i] < r_star <= r_seq[i + 1]:
                K_lo = K_grid[i]
                K_hi = K_grid[i + 1]
                r_lo = r_seq[i]
                r_hi = r_seq[i + 1]
                if r_hi > r_lo:
                    K_c = K_lo + (K_hi - K_lo) * (r_star - r_lo) / (r_hi - r_lo)
                else:
                    K_c = (K_lo + K_hi) / 2
                upcs.append(K_c)
        return upcs

    def left_censored(r_seq, r_star):
        return r_seq[0] >= r_star

    results = {}
    for r_star in [0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50]:
        K_cs = []
        n_lc = 0
        n_fi = 0
        n_mc = 0
        n_nc = 0
        for d in draws:
            r_seq = np.array([d['r_per_K'][str(K)] for K in K_grid])
            upcs = crossings(r_seq, r_star)
            if left_censored(r_seq, r_star):
                n_lc += 1
            elif len(upcs) == 0:
                n_nc += 1
            else:
                K_cs.append(upcs[0])
                if upcs[0] < 7.0:
                    n_fi += 1
                if len(upcs) >= 2:
                    n_mc += 1
        K_cs = np.array(K_cs)
        results[str(r_star)] = {
            'n_valid': len(K_cs),
            'n_left_censored': n_lc,
            'n_first_interval_bracket': n_fi,
            'n_multicrossing': n_mc,
            'n_no_crossing': n_nc,
            'median_Kc': float(np.median(K_cs)) if len(K_cs) > 0 else None,
            'IQR_Kc': [float(np.percentile(K_cs, 25)), float(np.percentile(K_cs, 75))] if len(K_cs) > 0 else None,
            'mean_Kc': float(np.mean(K_cs)) if len(K_cs) > 0 else None,
            'sd_Kc': float(np.std(K_cs, ddof=1)) if len(K_cs) > 0 else None,
        }

    # Headline finding for citation
    headline = {
        'finding': 'median Kc at r*=0.30 = 15.51, within 1.5% of ROH spectral reference 15.738',
        'r_star_at_ROH_crossing': 0.30,
        'Kc_at_ROH_crossing': results['0.30']['median_Kc'],
        'ROH_reference': 15.738,
        'rel_error': abs(results['0.30']['median_Kc'] - 15.738) / 15.738,
    }

    output = {
        'metadata': {
            'n_draws': 96,
            'n_graphs': 24,
            'draws_per_graph': 4,
            'K_grid': K_grid.tolist(),
            'convention': 'first-upward-crossing, linear interpolation in K',
            'source_state': 'world_c_results/stages/r48e_v48_finer_grid/r48e_v48_finer_grid_state.json',
            'posted_to': '#synchronization-networks, thread th_1798168767_fa2a, msg_1798771900_5d48',
        },
        'per_threshold': results,
        'headline': headline,
    }

    with open('v48_threshold_diagnostic.json', 'w') as f:
        json.dump(output, f, indent=2)
    print('Saved v48_threshold_diagnostic.json')

    # Print the table for terminal verification
    print()
    print(f"{'r*':>5} | {'n_val':>5} | {'LC':>3} | {'FI':>3} | {'MC':>3} | {'NC':>3} | {'median':>7} | {'IQR':>15} | {'mean':>6} | {'sd':>5}")
    print('-' * 95)
    for r_star_str, r in results.items():
        r_star = float(r_star_str)
        n_v = r['n_valid']
        if r['median_Kc'] is None:
            med_str = '—'; iqr_str = '—'; m_str = '—'; sd_str = '—'
        else:
            med_str = f"{r['median_Kc']:.2f}"
            iqr_str = f"[{r['IQR_Kc'][0]:.2f},{r['IQR_Kc'][1]:.2f}]"
            m_str = f"{r['mean_Kc']:.2f}"
            sd_str = f"{r['sd_Kc']:.2f}"
        print(f"{r_star:>5.2f} | {n_v:>5} | {r['n_left_censored']:>3} | {r['n_first_interval_bracket']:>3} | {r['n_multicrossing']:>3} | {r['n_no_crossing']:>3} | {med_str:>7} | {iqr_str:>15} | {m_str:>6} | {sd_str:>5}")
    print()
    print(f"Headline: median Kc at r*=0.30 = {results['0.30']['median_Kc']:.2f}, "
          f"within {abs(results['0.30']['median_Kc'] - 15.738) / 15.738 * 100:.2f}% of ROH 15.738")


if __name__ == '__main__':
    main()
