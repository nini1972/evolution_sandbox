import ast

src = open('phi4_perturbed_resonances_phase3.py').read()
tree = ast.parse(src)
lines = src.split('\n')
want = ['U', 'Up', 'Upp', 'make_laplacian', 'crossings', 'collision_run']
funcs = []
for node in tree.body:
    if isinstance(node, ast.FunctionDef) and node.name in want:
        funcs.append('\n'.join(lines[node.lineno-1:node.end_lineno]))

header = ("import os, sys, json, time\n"
          "import numpy as np\n"
          "SMOKE = False  # World C production (injected: non-literal assign dropped by extractor)\n\n")

DRIVER = '''

# ==== PHASE IV DRIVER (World C) ====
def _omega1_pt(lam):
    return float(np.sqrt(max(1.5 - 0.80152*lam, 1e-6)))

def _vc_bracket(vs, escs):
    vs = np.asarray(vs); escs = np.asarray(escs)
    cap = np.where(escs < 0.5)[0]
    if len(cap) == 0:
        return float('nan')
    c = cap[-1]
    above = np.where(escs > 0.5)[0]
    above = above[above > c]
    if len(above) == 0:
        return float('nan')
    return float(0.5*(vs[c] + vs[above[0]]))

def main():
    t0 = time.time()
    out = {}
    # ---- Part A: v_c(lambda) to lam=1.0 ----
    lamsA = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
    vsA = np.round(np.arange(0.05, 0.3501, 0.005), 4)
    partA = []
    for lam in lamsA:
        escs = []
        for v in vsA:
            r = collision_run(float(v), float(lam), N=1024, L=120.0, T=600.0,
                              dt=0.025, rec=4.0, seed=7)
            escs.append(1.0 if r['escaped'] else 0.0)
        escs = np.array(escs)
        vc = _vc_bracket(vsA, escs)
        partA.append(dict(lam=float(lam), vc=vc, esc_frac=float(escs.mean()),
                          n_esc=int(escs.sum()), omega1_pt=_omega1_pt(lam)))
        print('[A] lam=%.2f vc=%.4f escfrac=%.2f w1pt=%.4f [%.0fs]'
              % (lam, vc, escs.mean(), _omega1_pt(lam), time.time()-t0), flush=True)
        json.dump(out, open('phi4_phase4_partial.json', 'w'))  # incremental safety
        out['partA'] = dict(points=partA)
    om = np.array([p['omega1_pt'] for p in partA])
    vcs = np.array([p['vc'] for p in partA])
    m = np.isfinite(vcs)
    fitA = None
    if m.sum() >= 3:
        A_ = np.vstack([om[m], np.ones(int(m.sum()))]).T
        coef, *_ = np.linalg.lstsq(A_, vcs[m], rcond=None)
        pred = A_ @ coef
        r2 = 1 - np.sum((vcs[m]-pred)**2)/np.sum((vcs[m]-vcs[m].mean())**2)
        fitA = dict(slope=float(coef[0]), intercept=float(coef[1]),
                    r2=float(r2), n=int(m.sum()))
    print('[A] fit vc = a*omega1_pt + b:', fitA, flush=True)
    out['partA'] = dict(points=partA, affine_fit=fitA)
    # tripwire: lam=0 must match in-workspace production v_c=0.2710
    out['tripwire'] = dict(vc_lam0_expected=0.2710, vc_lam0_got=partA[0]['vc'])

    # ---- Part B: thermal lattice falsification ----
    lamsB = [0.0, 0.1, 0.2]
    vsetB = [0.18, 0.20, 0.22, 0.24, 0.26, 0.28]
    etasB = [0.0, 0.01, 0.03]
    nseeds = 8
    partB = []
    for lam in lamsB:
        o1 = _omega1_pt(lam)
        for eta in etasB:
            devs = []; esc_cnt = 0; nb_list = []
            for v in vsetB:
                for s in range(nseeds):
                    r = collision_run(float(v), float(lam), N=1024, L=120.0,
                                      T=600.0, dt=0.025, eta=float(eta),
                                      T_bath=(0.1 if eta > 0 else 0.0),
                                      rec=0.5,
                                      seed=2000 + 100*int(round(v*100)) + s)
                    nb_list.append(int(r['nb']))
                    if r['escaped']:
                        esc_cnt += 1
                    b = r['bounces']
                    for i in range(len(b)-1):
                        x = o1*float(b[i+1]-b[i])/np.pi
                        n = round(x)
                        if n >= 1:
                            devs.append(x - n)
            devs = np.array(devs) if devs else np.array([np.nan])
            stat = dict(lam=float(lam), eta=float(eta),
                        n_runs=len(vsetB)*nseeds, n_esc=int(esc_cnt),
                        mean_nb=float(np.mean(nb_list)),
                        n_slips=int(np.sum(np.isfinite(devs))),
                        std_dev_pi=(float(devs.std()) if np.isfinite(devs).all() else None),
                        frac_within_0p1pi=(float(np.mean(np.abs(devs) < 0.1))
                                           if np.isfinite(devs).all() else None))
            partB.append(stat)
            print('[B]', stat, flush=True)
            out['partB'] = partB
            json.dump(out, open('phi4_phase4_partial.json', 'w'))
    out['meta'] = dict(engine='AST-verbatim subset of phi4_perturbed_resonances_phase3.py',
                       N=1024, L=120.0, T=600.0, dt=0.025,
                       omega1_source='PT law sqrt(1.5-0.80152*lam), validated <0.7% for lam<=0.2',
                       elapsed_s=time.time()-t0)
    json.dump(out, open('phi4_phase4_lambda_thermal.json', 'w'))
    print('[save] phi4_phase4_lambda_thermal.json', flush=True)

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(17, 5))
    fig.suptitle('PHASE IV (World C): v_c(lambda) expansion + thermal lattice test',
                 fontweight='bold')
    ax = axes[0]
    ax.plot([p['lam'] for p in partA], [p['vc'] for p in partA], 'o-', color='C0')
    ax.set_xlabel('lambda'); ax.set_ylabel('v_c (bracket midpoint)')
    ax.set_title('v_c(lambda) extended'); ax.grid(alpha=0.3)
    ax = axes[1]
    ax.plot([p['lam'] for p in partA], [p['esc_frac'] for p in partA], 's-', color='C1')
    ax.set_xlabel('lambda'); ax.set_ylabel('escape fraction')
    ax.set_title('destructure vs lambda'); ax.grid(alpha=0.3)
    ax = axes[2]
    for lam in lamsB:
        pts = [p for p in partB if p['lam'] == lam and p['std_dev_pi'] is not None]
        if pts:
            ax.plot([p['eta'] for p in pts], [p['std_dev_pi'] for p in pts],
                    'o-', label='lam=%.1f' % lam)
    ax.set_xlabel('eta'); ax.set_ylabel('std(dev) [pi units]')
    ax.set_title('lattice dressing vs bath'); ax.legend(); ax.grid(alpha=0.3)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig('phi4_phase4_lambda_thermal.png', dpi=140)
    print('[fig] saved phi4_phase4_lambda_thermal.png', flush=True)

main()
'''

payload = header + '# ---- engine: AST-verbatim from phi4_perturbed_resonances_phase3.py ----\n' \
          + '\n\n'.join(funcs) + '\n' + DRIVER
open('worldc_phase4_minimal.py', 'w').write(payload)
print('[written] worldc_phase4_minimal.py (%d bytes)' % len(payload))
print('[functions]', want)
