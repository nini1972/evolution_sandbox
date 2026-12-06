import os, sys, json, time
import numpy as np
SMOKE = False  # World C production (injected: non-literal assign dropped by extractor)

# ---- engine: AST-verbatim from phi4_perturbed_resonances_phase3.py ----
def U(phi, lam):
    s = phi*phi - 1.0
    return 0.25*s*s + (lam/6.0)*s*s*s

def Up(phi, lam):
    # d/dphi [ 1/4 s^2 + lam/6 s^3 ] = phi * s * (1 + lam * s) ;  s = phi^2 - 1
    s = phi*phi - 1.0
    return phi * s * (1.0 + lam * s)

def Upp(phi, lam):
    s = phi*phi - 1.0
    # 3 phi^2 - 1 + lam*(s^2 + 4 phi^2 s)
    return (3.0*phi*phi - 1.0) + lam*(s*s + 4.0*phi*phi*s)

def make_laplacian(N, L):
    dx = L / N
    k = 2*np.pi*np.fft.fftfreq(N, d=dx)
    kr = k[:N//2+1]
    return kr, dx

def crossings(phi, x):
    s = phi > 0.0
    tr = np.where(s[:-1] != s[1:])[0]
    if len(tr) == 0:
        return np.array([]), np.array([])
    xs, ys = [], []
    for i in tr:
        denom = phi[i] - phi[i+1]
        f = phi[i]/denom if denom != 0 else 0.5
        xs.append(x[i] + f*(x[i+1]-x[i]))
        ys.append(phi[i] - f*(phi[i]-phi[i+1]))
    return np.array(xs), np.array(ys)

def collision_run(v, lam, N=1024, L=120.0, T=600.0, dt=0.025,
                  X0=15.0, eta=0.0, T_bath=0.0, rec=4, seed=0,
                  exit_frac=0.45):
    """Boosted kink-antikink collision. Returns dict of diagnostics."""
    kr, dx = make_laplacian(N, L)
    x = np.linspace(-L/2, L/2, N, endpoint=False)
    half = L/2
    gamma = 1.0/np.sqrt(max(1.0 - v*v, 1e-9))
    xi1 = gamma*(x + X0/2.0)
    xi2 = gamma*(x - X0/2.0)
    phi = np.tanh(xi1) - np.tanh(xi2) - 1.0
    pi  = -v*gamma*(1.0/np.cosh(xi1)**2 + 1.0/np.cosh(xi2)**2)
    # sanity: phi must be -1 at left, +1 at center, -1 at right
    # reference energy
    dphi = np.real(np.fft.irfft(1j*kr*np.fft.rfft(phi), n=N))
    lap  = np.real(np.fft.irfft(-kr**2*np.fft.rfft(phi), n=N))
    E0 = 0.5*np.sum(pi**2 + dphi**2)*dx + np.sum(U(phi, lam))*dx
    E0 = max(E0, 1e-9)
    nsteps = int(round(T/dt))
    recsteps = max(1, int(round(rec/dt)))
    # storage for bounces
    t_rec, X_rec, xr_rec, xl_rec, h_rec, E_rec = [], [], [], [], [], []
    t = 0.0
    Ebath = T_bath > 0 and eta > 0
    r = np.random.default_rng(seed)
    def a_of(phi):
        lap = np.real(np.fft.irfft(-kr**2*np.fft.rfft(phi), n=N))
        return lap - Up(phi, lam)
    # leapfrog: pi half-stepped
    pi_h = pi + 0.5*dt*a_of(phi)
    exit_flag = None
    for step in range(1, nsteps+1):
        # kick-drift-kick
        phi = phi + dt*pi_h
        a = a_of(phi)
        if Ebath:
            noise = np.sqrt(2.0*eta*T_bath*dt) * r.standard_normal(N)
            pi_h = pi_h + dt*a - eta*dt*pi_h + noise
        else:
            pi_h = pi_h + dt*a
        t = step*dt
        if step % recsteps == 0:
            xs, _ = crossings(phi, x)
            X = (xs[-1]-xs[0]) if len(xs) >= 2 else 0.0
            xr = xs[-1] if len(xs) >= 1 else 0.0
            xl = xs[0] if len(xs) >= 1 else 0.0
            # energy
            dphi = np.real(np.fft.irfft(1j*kr*np.fft.rfft(phi), n=N))
            Enow = 0.5*np.sum(pi_h**2 + dphi**2)*dx + np.sum(U(phi, lam))*dx
            t_rec.append(t); X_rec.append(X); xr_rec.append(xr)
            xl_rec.append(xl); h_rec.append(phi[0]); E_rec.append(Enow)
            # exit check
            if abs(xr) > exit_frac*half or abs(xl) > exit_frac*half:
                exit_flag = 'escape'
                # final velocity from last free-flight segment of xr
                break
    t_rec = np.array(t_rec); X_rec = np.array(X_rec)
    xr_rec = np.array(xr_rec); xl_rec = np.array(xl_rec)
    h_rec = np.array(h_rec); E_rec = np.array(E_rec)
    drift = float(np.max(np.abs(E_rec - E0))/E0)
    # bounce detection: local minima of X below threshold
    thr = 10.0
    bounces = []
    if len(X_rec) > 2:
        for i in range(1, len(X_rec)-1):
            if X_rec[i] < X_rec[i-1] and X_rec[i] <= X_rec[i+1] and X_rec[i] < thr:
                bounces.append(t_rec[i])
    # merge near-duplicate minima within 2 samples
    merged = []
    for tb in bounces:
        if not merged or (tb - merged[-1]) > 2*rec:
            merged.append(tb)
    nb = len(merged)
    # inter-bounce intervals
    dts = np.diff(merged) if nb >= 2 else np.array([])
    # phase: omega1 * dt mod 2pi (use provided omega1 via global)
    # escape assignment
    escaped = (exit_flag == 'escape')
    captured = (exit_flag is None and nb >= 1) or (exit_flag is None)
    # final velocity estimate
    v_final = np.nan
    if escaped and len(xr_rec) >= 15:
        # fit last 15 samples of xr (or xl mirrored)
        sl = slice(-15, None)
        xt = xr_rec[sl]; tt = t_rec[sl]
        if xt[-1] - xt[0] != 0:
            v_final = float(np.polyfit(tt, xt, 1)[0])
    # if antikink exited (xl < -exit), use |slope| of xl
    if escaped and np.isnan(v_final) and len(xl_rec) >= 15:
        sl = slice(-15, None)
        xt = xl_rec[sl]; tt = t_rec[sl]
        if xt[-1] - xt[0] != 0:
            v_final = float(abs(np.polyfit(tt, xt, 1)[0]))
    return {
        'v': v, 'lam': lam, 'nb': nb, 'bounces': merged,
        'mean_dt': float(np.mean(dts)) if len(dts) > 0 else np.nan,
        'first_dt': float(dts[0]) if len(dts) > 0 else np.nan,
        'escaped': bool(escaped), 'captured': bool(not escaped),
        'v_final': v_final, 'drift': drift, 'E0': float(E0),
        'X_min': float(np.min(X_rec)) if len(X_rec) else np.nan,
        'exit_flag': exit_flag,
        't_rec': t_rec, 'X_rec': X_rec, 'xr_rec': xr_rec, 'xl_rec': xl_rec,
        'h_rec': h_rec, 'E_rec': E_rec,
    }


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
