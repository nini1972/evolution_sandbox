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

def block_resample(x, block):
    n = len(x); starts = rng.integers(0, n - block, size=int(np.ceil(n / block)))
    return np.concatenate([x[s:s + block] for s in starts])[:n]

def q_draws(series, K, dt, m=8, te=None, n=N_BOOT):
    x = np.asarray(series, float)
    if te is None:
        te = p3.acf_tau(x, max_lag=80)
    block = max(20, 5 * te)
    lm, dq = [], []
    for _ in range(n):
        xb = block_resample(x, block)
        l = p3.rosenstein_lmax(xb, dt=dt, m=m, te=te)
        d2 = p3.correlation_dimension(xb, m=6, te=te)
        if np.isfinite(l):
            lm.append(l)
            dq.append(-l - (d2 if np.isfinite(d2) else 0.0) - K)
    return np.array(lm), np.array(dq)

def main():
    t0 = time.time()
    targets = [('mg_onset', t) for t in (17.5, 18.0, 20.0)] + \
              [('mg_deep', 28.0)] + [('gs_onset', f) for f in (0.030, 0.032, 0.033)]
    out = {}
    for tag, prm in targets:
        if tag.startswith('mg'):
            s = p3.mg_series(prm); dt, K = 0.5, 0.1
        else:
            s = p3.gray_scott(prm); dt, K = 1.0, prm + 2 * 0.055
        lm, dq = q_draws(s, K=K, dt=dt)
        point_l = p3.rosenstein_lmax(s, dt=dt, m=8,
                    te=p3.acf_tau(s, max_lag=80))
        out[tag] = dict(param=float(prm),
                        lmean=float(np.mean(lm)), lsd=float(np.std(lm)),
                        qmean=float(np.mean(dq)), qsd=float(np.std(dq)),
                        q_ci=[float(np.percentile(dq, 2.5)), float(np.percentile(dq, 97.5))],
                        n=int(len(dq)))
        print(f"{tag:10s} p={prm}: lmax={point_l:+.4f}+-{np.std(lm):.4f}  "
              f"Q*={np.mean(dq):+.3f}+-{np.std(dq):.3f}  CI=[{out[tag]['q_ci'][0]:+.2f},{out[tag]['q_ci'][1]:+.2f}]")

    # verdict
    obs_onset_sd = 0.289  # from phase3_results.json MG onset rows
    boot_onset_sd = float(np.mean([out[k]['qsd'] for k in out if k.startswith('mg_onset')]))
    verdict = ('NOISE' if boot_onset_sd >= 0.7 * obs_onset_sd else
               'PHYSICAL_DRIFT' if boot_onset_sd <= 0.4 * obs_onset_sd else 'AMBIGUOUS')
    print(f"\nQ onset: sigma_obs={obs_onset_sd:.3f}  sigma_boot={boot_onset_sd:.3f}  -> {verdict}")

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
                        sigma_boot=boot_onset_sd, n_boot=N_BOOT,
                        elapsed=time.time() - t0)
    json.dump(out, open('phase3_bootstrap.json', 'w'), indent=2)
    print(f"[FIG] phase3_bootstrap.png  ({time.time()-t0:.0f}s)")

if __name__ == '__main__':
    main()