#!/usr/bin/env python3
"""
PHASE VII -- Discriminator for the P6-B falsification (eps*ln coefficient of
y = omega_1^2/eps for the deformed phi^4 soft mode, lambda -> 3/2).

Context (dossier 3.4, pre-registered Phase VII):
  * World C full cascade returned P6-B FAIL: spread 0.1179 > 0.08 between the
    free-fit / fixed-intercept / deep-ratio estimators of the eps*ln coefficient.
  * Turn-4 ledger found a code defect in stage_decomposition(): rows are sorted
    ASCENDING by dx, so rows[0] is the FINEST grid and rows[-1] the COARSEST,
    while the extrapolation written is (4*rows[-1] - rows[0])/3 -- Richardson
    with fine/coarse swapped, extrapolating AWAY from convergence.
  * This script tests three hypotheses WITHOUT any new simulation:
      H-bug   : the buggy formula reproduces every merged point exactly;
      H-model : the corrected deficit is c*eps*ln(1/eps) + d*eps (+ e*eps*ln^2);
      H-bias  : the 3-estimator spread is a MIS-SPECIFICATION artifact once d != 0
                (the fixed-intercept single-term estimator is structurally biased).
  * Structural test: fit the SAME two-term law to the analytic naive-CC curve
    C_naive(eps) = 2*sqrt(0.5-eps)/(3*mass_exact(1.5-eps)); P6-C tested |C/y-1|
    on y (~constant 4/3), which cannot see the deficit coefficients.

Outputs: phi4_phase7_results.json, phi4_phase7_discriminator.png
No EXPEDITION closure manifests are produced; the lab remains open.
"""
import os, json, math
import numpy as np
import importlib.util
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
WC_JSON = os.path.join(HERE, 'world_c_results', 'phi4_phase6_inertia_renormalization.json')
PH6 = os.path.join(HERE, 'phi4_phase6_inertia_renormalization.py')
OUT_JSON = os.path.join(HERE, 'phi4_phase7_results.json')
OUT_PNG = os.path.join(HERE, 'phi4_phase7_discriminator.png')
Y0 = 4.0 / 3.0
LBOX = 120.0
GATE = 0.08


def load_phase6():
    spec = importlib.util.spec_from_file_location('phase6_mod', PH6)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)          # __main__ guard => no simulation runs
    return mod


def build_ladders(cascade, merged):
    """Return buggy / corrected-Richardson(p=2) / finest-dx ladders + ledger."""
    buggy, corr, fine, ledger = [], [], [], []
    for e, ym in merged:
        rows = sorted([r for r in cascade
                       if abs(r['eps'] - e) < 1e-12 and abs(r['L'] - LBOX) < 1e-6],
                      key=lambda r: r['dx'])
        if len(rows) == 0:                       # PRIOR points (phase5), no cascade rows
            yb = yc = yf = ym
            tag = 'PRIOR'
        elif len(rows) == 1:                    # single dx, no extrapolation possible
            yb = yc = yf = rows[0]['y']
            tag = 'single-dx'
        else:                                    # dx pair: [0]=finest, [-1]=coarsest
            yf0, yc0 = rows[0]['y'], rows[-1]['y']
            yb = (4.0 * yc0 - yf0) / 3.0        # AS WRITTEN in phase6 (backwards)
            yc = (4.0 * yf0 - yc0) / 3.0        # CORRECT Richardson, p=2
            yf = yf0
            tag = 'dx-pair'
        buggy.append((e, yb)); corr.append((e, yc)); fine.append((e, yf))
        ledger.append(dict(eps=e, tag=tag, merged=ym, buggy=yb, corrected=yc,
                            finest=yf, resid_buggy=abs(yb - ym)))
    return buggy, corr, fine, ledger


def arrays(pts):
    ee = np.array([p[0] for p in pts], dtype=float)
    yy = np.array([p[1] for p in pts], dtype=float)
    return ee, yy


def basis(ee):
    L = np.log(1.0 / ee)
    xl = ee * L
    return xl, ee, ee * L ** 2


def fit_nested(ee, yy):
    dlt = Y0 - yy
    xl, ep, x2 = basis(ee)
    models = [('1-term  c*eps*ln', np.vstack([xl]).T),
              ('2-term  + d*eps', np.vstack([xl, ep]).T),
              ('3-term  + e*eps*ln^2', np.vstack([xl, ep, x2]).T)]
    out = []
    for name, A in models:
        coef, *_ = np.linalg.lstsq(A, dlt, rcond=None)
        res = A @ coef - dlt
        rms = float(np.sqrt(np.mean(res ** 2)))
        out.append(dict(model=name, coef=[float(c) for c in coef], rms=rms,
                        cond=float(np.linalg.cond(A)), max_abs_res=float(np.max(np.abs(res))),
                        resid=[float(v) for v in res]))
    return out


def cov_two_term(ee, yy):
    """Formal 1-sigma errors on (c,d) from the 2-term deficit fit (no intercept)."""
    dlt = Y0 - yy
    xl, ep, _ = basis(ee)
    A = np.vstack([xl, ep]).T
    coef, *_ = np.linalg.lstsq(A, dlt, rcond=None)
    dof = max(len(ee) - 2, 1)
    s2 = float(np.sum((A @ coef - dlt) ** 2) / dof)
    C = s2 * np.linalg.inv(A.T @ A)
    return coef, np.sqrt(np.diag(C)), C


def r_series(ee, yy):
    xl, _, _ = basis(ee)
    return (Y0 - yy) / xl


def estimators(pts):
    ee, yy = arrays(pts)
    xl = ee * np.log(1.0 / ee)
    A3 = np.vstack([np.ones_like(ee), ee, xl]).T
    cf, *_ = np.linalg.lstsq(A3, yy, rcond=None)
    cfix = float(np.linalg.lstsq(xl[:, None], yy - Y0, rcond=None)[0][0])
    rdeep = float((Y0 - yy[-1]) / xl[-1])
    d_free, d_fix = -float(cf[2]), -cfix
    spread = float(max(d_free, d_fix, rdeep) - min(d_free, d_fix, rdeep))
    return dict(d_free=d_free, d_fix=d_fix, r_deep=rdeep, spread=spread,
                 cond_A3=float(np.linalg.cond(A3)),
                 r=[float(v) for v in r_series(ee, yy)])


def naive_cc_curve(mod, ee):
    return np.array([2.0 * math.sqrt(0.5 - e) / (3.0 * mod.mass_exact(1.5 - e))
                     for e in ee])


def main():
    with open(WC_JSON) as f:
        wc = json.load(f)
    mod = load_phase6()
    cascade, merged = wc['cascade'], [tuple(m) for m in wc['decomp']['merged']]

    buggy, corr, fine, ledger = build_ladders(cascade, merged)
    max_bug_resid = max(l['resid_buggy'] for l in ledger)
    bug_reproduced = bool(max_bug_resid < 1e-12)
    print('[P7-A] max |buggy - merged| = %.3e -> H-bug %s' %
          (max_bug_resid, 'CONFIRMED' if bug_reproduced else 'REJECTED'), flush=True)

    ee, yy = arrays(corr)
    xl, ep, x2 = basis(ee)

    # ---- verdict batteries on the three ladders ----
    batteries = dict(buggy=estimators(buggy), corrected=estimators(corr),
                     finest=estimators(fine))
    for k, v in batteries.items():
        print('[P6-B raw] %-10s d_free=%.4f d_fix=%.4f r_deep=%.4f  spread=%.4f -> %s'
              % (k, v['d_free'], v['d_fix'], v['r_deep'], v['spread'],
                 'PASS' if v['spread'] < GATE else 'FAIL'), flush=True)

    # ---- nested single-convention fits on corrected ladder ----
    nested = fit_nested(ee, yy)
    for m in nested:
        print('[fit] %-22s coef=%s RMS=%.4e cond=%.2e'
              % (m['model'], ' '.join('%+.5f' % c for c in m['coef']),
                 m['rms'], m['cond']), flush=True)
    c2, d2 = nested[1]['coef'][:2]
    rms_gain = nested[0]['rms'] / nested[1]['rms']
    ln2_gain = nested[1]['rms'] / nested[2]['rms']

    # ---- leave-one-out stability of (c,d) ----
    loo = []
    for i in range(len(ee)):
        ee_i = np.delete(ee, i); yy_i = np.delete(yy, i)
        A = np.vstack([ee_i * np.log(1.0 / ee_i), ee_i]).T
        cd, *_ = np.linalg.lstsq(A, Y0 - yy_i, rcond=None)
        loo.append([float(cd[0]), float(cd[1])])
    loo = np.array(loo)
    coef2, sig2, C2 = cov_two_term(ee, yy)

    # ---- c_fix structural bias prediction: c + d * <1/ln>_x-weighted ----
    w = xl ** 2
    mean_invL = float(np.sum(w / np.log(1.0 / ee)) / np.sum(w))
    cfix_pred = c2 + d2 * mean_invL
    cfix_meas = batteries['corrected']['d_fix']

    # ---- P6-B' : model-consistent pair (remove the d*eps bias from r_deep) ----
    r_deep = batteries['corrected']['r_deep']
    c_from_deep = r_deep - d2 / math.log(1.0 / ee[-1])
    spread_prime = abs(c2 - c_from_deep)
    d_free = batteries['corrected']['d_free']
    print('[P6-B\'] c_free=%.4f  c_from_deep=%.4f  spread=%.4f -> %s'
          % (c2, c_from_deep, spread_prime,
             'PASS' if spread_prime < GATE else 'FAIL'), flush=True)
    print('[bias] c_fix measured=%.4f predicted(c + d*<1/ln>_x)=%.4f | <1/ln>_x=%.4f'
          % (cfix_meas, cfix_pred, mean_invL), flush=True)

    # ---- analytic naive-CC structure (mass_exact imported from phase6) ----
    Cn = naive_cc_curve(mod, ee)
    A2 = np.vstack([xl, ep]).T
    cn_fit, *_ = np.linalg.lstsq(A2, Y0 - Cn, rcond=None)
    mass = wc['mass']
    ml = np.array(mass['ladder'], dtype=float)
    MM = np.array(mass['M'], dtype=float) / mass['M0'] - 1.0
    Am = np.vstack([ml * np.log(1.0 / ml), ml]).T
    ab, *_ = np.linalg.lstsq(Am, MM, rcond=None)
    c_from_mass = Y0 * float(ab[0])
    d_from_mass = Y0 * (1.0 + float(ab[1]))
    closure_abs = float(np.max(np.abs(Cn / yy - 1.0)))
    deficit_ratio = float(np.median((Y0 - Cn) / (Y0 - yy)))
    print('[naive-CC] c_n=%.4f d_n=%.4f | from mass(a,b): c=%.4f d=%.4f | '
          'exact deficit: c=%.4f d=%.4f' %
          (cn_fit[0], cn_fit[1], c_from_mass, d_from_mass, c2, d2), flush=True)
    print('[naive-CC] max|C/y-1|=%.4f%% (P6-C weak) ; median deficit ratio=%.3f'
          % (100 * closure_abs, deficit_ratio), flush=True)

    # ---- dx32 / deeper pre-registration (no verdict until it runs) ----
    def predict(epsv, coef):
        x = epsv * math.log(1.0 / epsv)
        if len(coef) == 2:
            return float(coef[0] * x + coef[1] * epsv)
        return float(coef[0] * x + coef[1] * epsv
                     + coef[2] * epsv * math.log(1.0 / epsv) ** 2)
    c3, d3, e3 = nested[2]['coef']
    prereg = []
    for epsv in (1.0e-5, 2.5e-5, 2.5e-6, 1.0e-6):
        d2v = predict(epsv, (c2, d2))
        d3v = predict(epsv, (c3, d3, e3))
        prereg.append(dict(eps=epsv, deficit_2term=d2v, deficit_3term=d3v,
                           y_2term=Y0 - d2v, y_3term=Y0 - d3v,
                           separation=abs(d3v - d2v),
                           window_2term=[Y0 - d2v - 2.0e-6, Y0 - d2v + 2.0e-6]))
    for p in prereg:
        print('[prereg] eps=%.1e  y_2term=%.10f  y_3term=%.10f  |sep|=%.3e'
              % (p['eps'], p['y_2term'], p['y_3term'], p['separation']), flush=True)

    verdicts = dict(
        P7_A_bug_reproduced=bug_reproduced,
        P7_B_naive_CC_deficit_structure=bool(abs(float(cn_fit[0]) - c2) < 0.05),
        P7_C_two_term_sufficiency=bool(rms_gain > 4.0),
        P7_C_ln2_unresolved=bool(ln2_gain > 1.4),
        P7_D_model_consistent_P6B=bool(spread_prime < GATE),
    )
    print('[verdicts]', json.dumps(verdicts), flush=True)

    # ---- figure ----
    fig, axs = plt.subplots(2, 2, figsize=(12.5, 9.0))
    ax = axs[0, 0]
    for pts, lab, mk, col in ((buggy, 'buggy merged (World C)', 'rs', 'r'),
                             (corr, 'corrected Richardson', 'ko', 'k'),
                             (fine, 'finest dx (no extrap.)', 'b^', 'b')):
        e_, y_ = arrays(pts)
        ax.semilogx(e_, r_series(e_, y_), mk, ms=6, color=col, label=lab, alpha=0.85)
    eg = np.geomspace(ee.min() * 0.8, ee.max() * 1.2, 200)
    ax.semilogx(eg, c2 + d2 / np.log(1.0 / eg), 'g-', lw=2,
                label='2-term law r=c+d/ln, c=%.3f d=%.3f' % (c2, d2))
    ax.set_xlabel(r'$\epsilon$'); ax.set_ylabel(r'$r(\epsilon)=(4/3-y)/(\epsilon\ln(1/\epsilon))$')
    ax.set_title('A: the swapped Richardson formula invents the deep rise')
    ax.grid(alpha=0.3); ax.legend(fontsize=7.5)

    ax = axs[0, 1]
    dlt = Y0 - yy
    ax.loglog(xl, dlt, 'ko', ms=7, label='corrected deficit')
    order = np.argsort(xl)
    for m, col, lab in zip(nested, ('r--', 'b-', 'g:'), ('1-term', '2-term', '3-term')):
        A = np.vstack([xl, ep, x2]).T[:, :len(m['coef'])]
        ax.loglog(xl[order], (A @ np.array(m['coef']))[order], col, lw=1.8,
                  label='%s RMS=%.2e cond=%.1e' % (lab, m['rms'], m['cond']))
    ax.set_xlabel(r'$\epsilon\ln(1/\epsilon)$'); ax.set_ylabel(r'$\delta=4/3-y$')
    ax.set_title('B: single-convention nested fits (P7-C)')
    ax.grid(alpha=0.3, which='both'); ax.legend(fontsize=7.5)

    ax = axs[1, 0]
    names = ['1-term', '2-term', '3-term']
    ax.bar(names, [m['rms'] for m in nested], color=['#cc6666', '#4477aa', '#66aa66'])
    ax.set_yscale('log'); ax.set_ylabel('RMS residual')
    ax.set_title('C: RMS gain 1->2 = %.1fx ; 2->3 = %.2fx (ln$^2$ unresolved)'
                 % (rms_gain, ln2_gain))
    for i, m in enumerate(nested):
        ax.text(i, m['rms'], ' %.1e' % m['rms'], ha='center', va='bottom', fontsize=8)
    ax.grid(alpha=0.3, axis='y')

    ax = axs[1, 1]
    ax.semilogx(ee, (Y0 - Cn) / (Y0 - yy), 'mo-', ms=6,
                label='naive-CC / exact deficit ratio (median %.2f)' % deficit_ratio)
    ax.axhline(1.0, color='k', ls='--', lw=1, label='structural agreement')
    ax.set_xlabel(r'$\epsilon$'); ax.set_ylabel(r'$(4/3-C_{naive})/(4/3-y)$')
    ax.set_title('D: P6-C passes on $|C/y-1|$ (%.2f%%) but deficit structure fails'
                 % (100 * closure_abs))
    ax.grid(alpha=0.3); ax.legend(fontsize=8)
    axins = ax.inset_axes([0.05, 0.50, 0.44, 0.44])
    labels = ['raw (buggy)', 'corrected', "P6B' model"]
    vals = [batteries['buggy']['spread'], batteries['corrected']['spread'], spread_prime]
    axins.bar(range(3), vals, width=0.6, color=['r', 'orange', 'g'], alpha=0.55)
    axins.axhline(GATE, color='k', ls=':', lw=1.2)
    axins.set_xticks(range(3))
    axins.set_xticklabels(labels, fontsize=6.5, rotation=10)
    axins.set_ylim(0, 0.15)
    for i, v in enumerate(vals):
        axins.text(i, v + 0.006, '%.4f' % v, ha='center', fontsize=6.5,
                   color=['r', 'darkorange', 'g'][i])
    axins.set_title('3-estimator spread, gate %.2f' % GATE, fontsize=7)
    axins.tick_params(labelsize=6)

    fig.suptitle('PHASE VII | P6-B post-mortem: Richardson defect + mis-specified estimator gate',
                 fontsize=13)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(OUT_PNG, dpi=150)
    plt.close(fig)
    print('[save]', OUT_PNG, flush=True)

    results = dict(
        phase='VII', source_world_c_json=os.path.basename(WC_JSON),
        ladders=dict(buggy=buggy, corrected=corr, finest=fine),
        ledger=ledger, max_bug_resid=max_bug_resid,
        nested_fits=nested, rms_gain_1_to_2=rms_gain, rms_gain_2_to_3=ln2_gain,
        two_term=dict(c=c2, d=d2, sigma=[float(v) for v in sig2],
                      cov=[[float(v) for v in row] for row in C2],
                      loo_min=[float(v) for v in loo.min(axis=0)],
                      loo_max=[float(v) for v in loo.max(axis=0)]),
        three_term=dict(c=c3, d=d3, e=e3),
        estimator_batteries=batteries,
        c_fix_bias=dict(measured=cfix_meas, predicted=cfix_pred,
                        mean_inv_ln=mean_invL, formula='c + d*<1/ln>_x'),
        model_consistent=dict(c_free=d_free, c_from_deep=c_from_deep,
                              r_deep=r_deep, spread=spread_prime),
        naive_CC=dict(eps=[float(v) for v in ee],
                      C_naive=[float(v) for v in Cn],
                      fit_c=float(cn_fit[0]), fit_d=float(cn_fit[1]),
                      from_mass_a=float(ab[0]), from_mass_b=float(ab[1]),
                      predicted_c=c_from_mass, predicted_d=d_from_mass,
                      max_abs_closure=closure_abs, median_deficit_ratio=deficit_ratio),
        dx32_preregistration=prereg,
        verdicts=verdicts,
        note='No coefficient verdict claimed until dx32 + eps=2.5e-6 replication runs. '
             'P6-B (as pre-registered in phase VI) remains FALSIFIED at full depth; '
             'this analysis attributes the falsification to a Richardson defect plus '
             'a d*eps term that biases the fixed-intercept estimator.')
    with open(OUT_JSON, 'w') as f:
        json.dump(results, f, indent=2)
    print('[save]', OUT_JSON, flush=True)


if __name__ == '__main__':
    main()
