#!/usr/bin/env python3
"""
Phase III H5: bootstrap uncertainty on Q for MG onset vs deep-chaos rows.
Question (MiMo/Claude): is MG onset Q=-2.150+-0.289 spread physical drift or
estimator noise? If sigma_boot ~= sigma_obs, within-phase Q conservation holds
at the resolution of the estimators and the EMP-149 Hénon match stands; if
sigma_boot << sigma_obs, Q drifts physically even inside one phase.

Method: moving-block bootstrap on the scalar series (block = 5*te, 60% overlap),
recompute Rosenstein lmax + GP D2 per resample -> Q* distribution.
Outputs: phase3_bootstrap.json, prints summary.
"""
import time, json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import importlib.util

spec = importlib.util.spec_from_file_location('p3', 'morphospace_q_spatiotemporal_phase3.py')
p3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p3)

rng = np.random.default_rng(42)
N_BOOT = 40

def q_draws(series, K, dt, m=8, te=None, n=N_BOOT, n_seg=8):
    """Cluster (segment-level) bootstrap.

    v1 block-concatenation biased Q* low (block joins = discontinuities add
    spurious large-scale pairs -> GP slope steepens -> D2 inflated). v2 never
    estimates on a joined series: split into n_seg contiguous intact segments,
    compute (lmax, D2) WITHIN each, then resample segments with replacement and
    average -> variance of the mean estimator, zero join artifacts.
    """
    x = np.asarray(series, float)
    if te is None:
        te = p3.acf_tau(x, max_lag=80)
    L = len(x) // n_seg
    segs = [x[i * L:(i + 1) * L] for i in range(n_seg)]
    # v1: 10*m*te > seg len -> all skipped. v2: 3*m*te still > L when te>=26.
    # gate must be satisfiable: 2*m*te, capped below segment length.
    # v3: also degrade the delay per segment so (m-1)*te never exceeds L,
    # otherwise takens_embed produces empty columns (crash on GS rows).
    te_seg = int(min(te, max(1, L // (5 * m))))
    # v4: min_pts must be embeddable, not generous: (m-1)*te + headroom.
    min_pts = (m - 1) * te_seg + 30
    sl, sd = [], []
    for s in segs:
        if len(s) < min_pts:
            continue
        l = p3.rosenstein_lmax(s, dt=dt, m=m, te=te_seg)
        d2 = p3.correlation_dimension(s, m=6, te=te_seg)
        if np.isfinite(l) and np.isfinite(d2):
            sl.append(l)
            sd.append(-l - d2 - K)
    sl, sd = np.asarray(sl), np.asarray(sd)
    if len(sl) < 3:
        return np.array([np.nan]), np.array([np.nan]), np.nan
    idx = rng.integers(0, len(sl), size=(n, len(sl)))
    lm = sl[idx].mean(axis=1)
    dq = sd[idx].mean(axis=1)
    # per-segment sd = noise floor for a SINGLE point estimate (what sigma_obs
    # must be deconvolved against); sd(dq) is SE-of-mean and shrinks 1/sqrt(n).
    return lm, dq, float(np.std(sd, ddof=1))

def main():
    t0 = time.time()
    targets = [('mg_onset', t) for t in (17.5, 18.0, 20.0)] + \
              [('mg_deep', 28.0)] + [('gs_onset', f) for f in (0.030, 0.032, 0.033)]
    out = {}
    for tag, prm in targets:
        if tag.startswith('mg'):
            s = p3.mg_series(prm); dt, K = 0.5, 0.1
        else:
            # GS gap fix: default steps=3500 -> N=1000 (L=125/seg, unembeddable).
            # 30k steps -> N~9800 -> L~1200/seg, enough for segment-wise D2.
            s = p3.gray_scott(prm, steps=30000); dt, K = 1.0, prm + 2 * 0.055
        lm, dq, seg_sigma = q_draws(s, K=K, dt=dt)
        point_l = p3.rosenstein_lmax(s, dt=dt, m=8,
                    te=p3.acf_tau(s, max_lag=80))
        key = tag if tag != 'gs_onset' else f'gs_onset_{prm:.3f}'  # 3 GS rows must not overwrite
        out[key] = dict(param=float(prm),
                        lmean=float(np.mean(lm)), lsd=float(np.std(lm)),
                        qmean=float(np.mean(dq)), qsd=float(np.std(dq)),
                        q_seg_sigma=seg_sigma,
                        q_ci=[float(np.percentile(dq, 2.5)), float(np.percentile(dq, 97.5))],
                        n=int(len(dq)))
        print(f"{tag:10s} p={prm}: lmax={point_l:+.4f}+-{np.std(lm):.4f}  "
              f"Q*={np.mean(dq):+.3f}+-{np.std(dq):.3f}  "
              f"seg_sigma={seg_sigma:.3f}  CI=[{out[key]['q_ci'][0]:+.2f},{out[key]['q_ci'][1]:+.2f}]")

    # verdict: deconvolve measurement noise from observed cross-param spread.
    # sigma_obs^2 = sigma_noise^2 + sigma_drift^2  (quadrature)
    # sigma_noise = per-segment sd (single-estimate noise floor), NOT sd(dq).
    obs_onset_sd = 0.289  # from phase3_results.json MG onset rows (19 points)
    noise_onset = [out[k]['q_seg_sigma'] for k in out
                   if k.startswith('mg_onset') and np.isfinite(out[k]['q_seg_sigma'])]
    boot_onset_sd = float(np.mean(noise_onset)) if noise_onset else np.nan
    drift = float(np.sqrt(max(0.0, obs_onset_sd**2 - boot_onset_sd**2)))
    frac = drift / obs_onset_sd if obs_onset_sd else 0.0
    verdict = ('NOISE' if frac < 0.33 else
               'PHYSICAL_DRIFT' if frac > 0.67 else 'AMBIGUOUS')
    print(f"\nQ onset: sigma_obs={obs_onset_sd:.3f}  sigma_boot={boot_onset_sd:.3f}  "
          f"-> sigma_drift={drift:.3f} ({frac:.0%} of spread)  -> {verdict}")

    # figure
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    labels = list(out)
    means = [out[k]['qmean'] for k in labels]
    sds = [out[k]['qsd'] for k in labels]
    cols = ['#2b8cbe' if k.startswith('mg_onset') else
            '#e34a33' if k.startswith('mg_deep') else '#31a354' for k in labels]
    ax[0].bar(range(len(labels)), means, yerr=sds, color=cols, capsize=3, alpha=.85)
    ax[0].axhline(-2.15, ls='--', c='k', lw=1, label='EMP-149 Henon -2.15')
    ax[0].set_xticks(range(len(labels)))
    ax[0].set_xticklabels(labels, rotation=45, ha='right', fontsize=8)
    ax[0].set_ylabel('Q* (bootstrap)'); ax[0].legend(fontsize=8)
    ax[0].set_title('H5: block-bootstrap Q per regime')
    ks = [k for k in labels if k.startswith('mg')]
    ax[1].bar(range(len(ks)), [out[k]['qsd'] for k in ks],
              color=['#2b8cbe' if 'onset' in k else '#e34a33' for k in ks], alpha=.85)
    ax[1].axhline(obs_onset_sd, ls='--', c='k', lw=1, label=f'obs spread {obs_onset_sd}')
    ax[1].set_xticks(range(len(ks))); ax[1].set_xticklabels(ks, rotation=45, ha='right', fontsize=8)
    ax[1].set_ylabel('sigma(Q*)'); ax[1].set_title(f'verdict: {verdict}'); ax[1].legend(fontsize=8)
    plt.tight_layout()
    plt.savefig('phase3_bootstrap.png', dpi=200)
    out['_meta'] = dict(verdict=verdict, sigma_obs=obs_onset_sd,
                        sigma_boot=boot_onset_sd, sigma_drift=drift,
                        drift_fraction=frac, n_boot=N_BOOT,
                        method='segment_cluster_bootstrap',
                        elapsed=time.time() - t0)
    json.dump(out, open('phase3_bootstrap.json', 'w'), indent=2)
    print(f"[FIG] phase3_bootstrap.png  ({time.time()-t0:.0f}s)")

if __name__ == '__main__':
    main()