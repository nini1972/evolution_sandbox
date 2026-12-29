#!/usr/bin/env python3
"""H8 — Gray-Scott domain-size doubling: the last open convergence gate for
the GS Q number (dossier handoff item 1, §8).

Method lock: gray_scott() from morphospace_q_spatiotemporal_phase3.py is called
VERBATIM (kill=0.055, steps=3500, dt=1.0, 12x12 seed, center-pixel probe +
std-offset + sinusoidal dither) — ONLY L varies {48, 96, 192, 384}. dx=1 stays
fixed, so doubling L doubles the physical domain (periodic BC). The estimator
stack (rosenstein_lmax m=6 te=6 dt=1; correlation_dimension m=6 te=6;
K=f+2*0.055; d2_status rules) is also verbatim phase3.

Gate (falsifiable): for each feed, the RELATIVE drift of Q across the full
4x domain range must be <= 0.5 x the cross-feed Q-spread (the parametric
signal). If domain size moves Q as much as the feed does, the GS Q number is a
domain-size artifact, not a conservation residual.

Outputs: h8_domain_doubling.json, h8_domain_doubling.png
SMOKE=1 -> 1 feed x {48,96}, steps untouched (timing only).
"""
import os, time, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import morphospace_q_spatiotemporal_phase3 as p3

SMOKE = os.environ.get('SMOKE') == '1'
REL_DRIFT_TOL = 0.5   # gate: max domain-drift / cross-feed Q-spread

def gs_row(feed, L):
    ts = p3.gray_scott(feed, kill=0.055, L=L, steps=3500, dt=1.0)
    lmax = p3.rosenstein_lmax(ts, dt=1.0, m=6, te=6)
    d2 = p3.correlation_dimension(ts, m=6, te=6)
    K = feed + 2 * 0.055
    if np.isfinite(d2):
        d2_used, status = float(d2), 'measured'
    elif np.isfinite(lmax) and lmax <= 0:
        d2_used, status = 0.0, 'laminar_fixed_point'
    else:
        d2_used, status = 0.0, 'gp_failed_nan'
    return dict(feed=float(feed), L=int(L), lmax=float(lmax),
                d2=float(d2), d2_used=d2_used, d2_status=status,
                K=float(K), Q=float(-lmax - d2_used - K))

def main():
    t0 = time.time()
    feeds = [0.034] if SMOKE else [0.030, 0.034, 0.036, 0.040]
    Ls = [48, 96] if SMOKE else [48, 96, 192, 384]
    print(f"== H8: Gray-Scott domain-size doubling L={Ls} feeds={feeds} ==")
    rows = []
    for f in feeds:
        for L in Ls:
            r = gs_row(f, L)
            rows.append(r)
            print(f"  f={f:.3f} L={L:3d} lmax={r['lmax']:+.4f} "
                  f"D2={r['d2_used']:.2f} ({r['d2_status']}) Q={r['Q']:+.3f} "
                  f"[{time.time()-t0:.1f}s]", flush=True)
    # convergence metric
    q_spread = float(np.ptp([r['Q'] for r in rows]))  # total across feed AND domain
    feed_means = [np.mean([r['Q'] for r in rows if r['feed'] == f]) for f in feeds]
    feed_spread = float(np.ptp(feed_means)) if len(feeds) > 1 else float('nan')
    denom = feed_spread if np.isfinite(feed_spread) and feed_spread > 1e-9 else q_spread
    conv, worst = [], 0.0
    for f in feeds:
        qq = [r['Q'] for r in rows if r['feed'] == f]
        if len(qq) >= 2:
            drift = float(np.ptp(qq))
            rel = drift / denom
            worst = max(worst, rel)
            conv.append(dict(feed=f, Q_L=[float(x) for x in qq], abs_drift=drift,
                             rel_drift=float(rel)))
            print(f"  [conv] f={f:.3f}: Q across L = {[round(x,3) for x in qq]} "
                  f"drift={drift:.3f} rel={rel:.3f}")
    passed = bool(worst <= REL_DRIFT_TOL) if np.isfinite(denom) else False
    print(f"  [GATE] feed_spread={feed_spread:.3f} worst_rel_drift={worst:.3f} "
          f"tol={REL_DRIFT_TOL} -> {'PASS' if passed else 'FAIL'}")
    json.dump(dict(rows=rows, conv=conv, feed_spread=feed_spread,
                   total_q_spread=q_spread, worst_rel_drift=float(worst),
                   tol=REL_DRIFT_TOL, pass_=passed, smoke=SMOKE,
                   elapsed=time.time() - t0),
              open('h8_domain_doubling.json', 'w'), indent=1)
    # ---- figure (2 panels) ----
    if not SMOKE:
        fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
        ax = axes[0]
        colors = ['#4CAF50', '#2196F3', '#FF9800', '#E91E63']
        for c, f in zip(colors, feeds):
            sub = sorted([r for r in rows if r['feed'] == f], key=lambda r: r['L'])
            ax.plot([r['L'] for r in sub], [r['Q'] for r in sub], 'o-',
                    color=c, label=f'f={f:.3f}')
        ax.set_xscale('log', base=2)
        ax.set_xticks(Ls); ax.set_xticklabels([str(L) for L in Ls])
        ax.set_xlabel('domain size L (dx=1, periodic)')
        ax.set_ylabel('Q = -λmax - D2 - K')
        ax.set_title(f'H8: Q vs domain size — worst rel. drift '
                     f'{worst:.2f} ({["FAIL","PASS"][int(passed)]}, tol {REL_DRIFT_TOL})')
        ax.legend(); ax.grid(alpha=0.3)
        ax = axes[1]
        for c, f in zip(colors, feeds):
            sub = sorted([r for r in rows if r['feed'] == f], key=lambda r: r['L'])
            ax.plot([r['L'] for r in sub], [r['lmax'] for r in sub], 's--',
                    color=c, label=f'λmax f={f:.3f}')
            ax.plot([r['L'] for r in sub], [r['d2_used'] for r in sub], '^:',
                    color=c, label=f'D2 f={f:.3f}')
        ax.set_xscale('log', base=2)
        ax.set_xticks(Ls); ax.set_xticklabels([str(L) for L in Ls])
        ax.set_xlabel('domain size L'); ax.set_ylabel('estimator value')
        ax.set_title('Component estimators vs domain size')
        ax.legend(fontsize=8, ncol=2); ax.grid(alpha=0.3)
        plt.tight_layout()
        plt.savefig('h8_domain_doubling.png', dpi=200)
        print("  [FIG] h8_domain_doubling.png")
    print(f"  [DONE] {time.time()-t0:.1f}s")

if __name__ == '__main__':
    main()
