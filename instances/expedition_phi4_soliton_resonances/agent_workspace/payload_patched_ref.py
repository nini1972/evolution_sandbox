import os, sys, json, time
import numpy as np
SMOKE = bool(int(os.environ.get('PHI4_SMOKE', '0')))

# ---- engine: AST-verbatim subset of phi4_perturbed_resonances_phase3.py ----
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


# ==== PHASE IV FINAL DRIVER (World C) ====
import hashlib

def omega1_pt(lam):
    return float(np.sqrt(max(1.5 - 0.80152*lam, 1e-6)))

def classify(r, rec):
    X = np.asarray(r['X_rec'], dtype=float); n = len(X)
    late = float(np.mean(X[n//2:] == 0.0)) if n else 1.0
    if r['escaped']:
        return 'escape', late
    return ('annihilation' if late > 0.8 else 'bion'), late

def capture_windows(vs, esc):
    vs = np.asarray(vs); esc = np.asarray(esc, dtype=bool)
    runs = []; i = 0
    while i < len(esc):
        if not esc[i]:
            j = i
            while j+1 < len(esc) and not esc[j+1]: j += 1
            runs.append([float(vs[i]), float(vs[j]), int(j-i+1)]); i = j+1
        else:
            i += 1
    return runs

def vc_bracket(vs, esc):
    vs = np.asarray(vs); esc = np.asarray(esc, dtype=bool)
    cap = np.where(~esc)[0]
    if len(cap) == 0: return float('nan')
    c = cap[-1]
    above = np.where(esc)[0]; above = above[above > c]
    if len(above) == 0: return float('nan')
    return float(0.5*(vs[c] + vs[above[0]]))

def spearman(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    rx = np.argsort(np.argsort(x)); ry = np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])

def partA():
    lams = [round(0.1*i, 1) for i in range(11)]
    vstep = 0.03 if SMOKE else 0.005
    vs = np.round(np.arange(0.05, 0.3501, vstep), 4)
    N, T = (512, 200) if SMOKE else (1024, 600)
    out = []
    for lam in lams:
        pts = []
        for v in vs:
            r = collision_run(float(v), float(lam), N=N, L=120.0, T=T,
                              dt=0.025, rec=4.0, seed=7)
            oc, late = classify(r, 4.0)
            pts.append(dict(v=float(v), outcome=oc, escaped=bool(r['escaped']),
                            late=late, nb=int(r['nb'])))
        esc = np.array([p['escaped'] for p in pts])
        wins = capture_windows(vs, esc)
        ann_frac = float(np.mean([p['outcome'] == 'annihilation' for p in pts]))
        ann_vs = [p['v'] for p in pts if p['outcome'] == 'annihilation']
        outcomes = [p['outcome'] for p in pts]
        row = dict(lam=float(lam), vc=vc_bracket(vs, esc),
                   ann_frac=ann_frac, bion_frac=float(np.mean([p['outcome'] == 'bion' for p in pts])),
                   esc_frac=float(esc.mean()), windows=wins, n_v=len(vs),
                   ann_vs=ann_vs, outcomes=outcomes)
        out.append(row)
        print('[A] lam=%.1f vc=%s esc=%.2f ann=%.2f nwin=%d [%.0fs]'
              % (lam, ('%.4f' % row['vc']) if np.isfinite(row['vc']) else 'nan',
                 row['esc_frac'], ann_frac, len(wins), time.time()-T0), flush=True)
        ST['partA'] = out
        json.dump(ST, open('phi4_phase4_final_partial.json', 'w'))
    return out

def partB():
    lamsB = [0.0, 0.1, 0.2]; vsetB = [0.18, 0.20, 0.22, 0.24, 0.26, 0.28]
    etasB = [0.0, 0.01, 0.03]
    nseeds = 2 if SMOKE else 8
    N, T = (512, 200) if SMOKE else (1024, 600)
    res = []
    for lam in lamsB:
        o1 = omega1_pt(lam)
        for eta in etasB:
            devs = []; esc_cnt = 0; nb_list = []
            for v in vsetB:
                for s in range(nseeds):
                    r = collision_run(float(v), float(lam), N=N, L=120.0, T=T,
                                      dt=0.025, eta=float(eta),
                                      T_bath=(0.1 if eta > 0 else 0.0), rec=0.5,
                                      seed=2000 + 100*int(round(v*100)) + s)
                    nb_list.append(int(r['nb']))
                    esc_cnt += int(r['escaped'])
                    b = r['bounces']
                    for i in range(len(b)-1):
                        x = o1*float(b[i+1]-b[i])/np.pi
                        n = round(x)
                        if n >= 1: devs.append(x - n)
            devs = np.array([z for z in devs if np.isfinite(z)])
            stat = dict(lam=float(lam), eta=float(eta), n_runs=len(vsetB)*nseeds,
                        n_effective_seeds=(1 if eta == 0 else nseeds),
                        n_esc=esc_cnt, mean_nb=float(np.mean(nb_list)),
                        n_slips=int(len(devs)),
                        std_dev_pi=(float(devs.std()) if len(devs) else None),
                        frac_within_0p1pi=(float(np.mean(np.abs(devs) < 0.1)) if len(devs) else None))
            res.append(stat)
            print('[B]', stat, flush=True)
            ST['partB'] = res
            json.dump(ST, open('phi4_phase4_final_partial.json', 'w'))
    return res

def partC(partA_res):
    lams = [round(0.2*i, 1) for i in range(6)]
    N, T = (512, 300) if SMOKE else (1024, 1200)
    res = []
    for lam in lams:
        rows = [q for q in partA_res if abs(q['lam']-lam) < 1e-9]
        wins = rows[0]['windows'] if rows else []
        ann_vs = rows[0].get('ann_vs', []) if rows else []
        if ann_vs:
            v = float(ann_vs[len(ann_vs)//2])
            target = 'annihilation'
        elif wins:
            w = max(wins, key=lambda z: z[2])
            v = float(0.5*(w[0]+w[1]))
            target = 'bion'
        else:
            v = 0.26
            target = 'fallback' 
        r = collision_run(float(v), float(lam), N=N, L=120.0, T=T,
                          dt=0.025, rec=0.5, seed=7)
        X = np.asarray(r['X_rec'], dtype=float); tt = np.asarray(r['t_rec'])
        nz = np.where(X != 0.0)[0]
        tail = X[-max(20, len(X)//10):]
        permanent = (len(tail) > 0) and (float(np.mean(tail == 0.0)) > 0.95)
        t_annih = (float(tt[nz[-1]]) if (permanent and len(nz)) else None)
        oc, late = classify(r, 0.5)
        row = dict(lam=float(lam), v=v, target=target, outcome=oc, nb=int(r['nb']),
                   mean_dt=(float(r['mean_dt']) if np.isfinite(r['mean_dt']) else None),
                   t_annih=t_annih, late=late,
                   clock_ratio=(float(r['mean_dt']/(2*np.pi/omega1_pt(lam)))
                                if np.isfinite(r['mean_dt']) else None),
                   trace_t=[float(z) for z in tt[::max(1, len(tt)//40)]],
                   trace_X=[float(z) for z in X[::max(1, len(X)//40)]])
        res.append(row)
        print('[C] lam=%.1f v=%.3f %s nb=%d mean_dt=%s t_annih=%s [%.0fs]'
              % (lam, v, oc, row['nb'],
                 ('%.2f' % row['mean_dt']) if row['mean_dt'] else 'nan',
                 ('%.1f' % t_annih) if t_annih is not None else 'None',
                 time.time()-T0), flush=True)
        ST['partC'] = res
        json.dump(ST, open('phi4_phase4_final_partial.json', 'w'))
    return res

def quant_floor(lam, rec=0.5, kmax=120):
    """std(x-round(x)) for a PURE quantized bounce lattice: the noise floor
    of partB's phase-slip metric, independent of any dynamics."""
    o1 = omega1_pt(lam)
    x = o1 * rec * np.arange(1, kmax+1) / np.pi
    n = np.round(x)
    d = x[n >= 1] - n[n >= 1]
    return float(d.std())

T0 = time.time()
ST = {}
A = partA(); B = partB(); C = partC(A)
ST['quant_floor_pi'] = dict(('%.1f' % lam, quant_floor(lam)) for lam in [0.0, 0.1, 0.2])
ST['quant_floor_uniform'] = float(1/np.sqrt(12))
print('[control] quantization floor std(x-round(x)), rec=0.5:', ST['quant_floor_pi'], flush=True)

# ---- pre-registered predictions P1..P4 ----
fin = [q for q in A if np.isfinite(q['vc']) and q['ann_frac'] < 0.2]
P = {}
if len(fin) >= 3:
    om = np.array([omega1_pt(q['lam']) for q in fin])
    vcs = np.array([q['vc'] for q in fin])
    coef = np.polyfit(om, vcs, 1)
    pred = np.polyval(coef, om)
    r2 = 1 - np.sum((vcs-pred)**2)/np.sum((vcs-vcs.mean())**2)
    P['P1'] = dict(claim='affine v_c(omega1) holds where ann_frac<0.2',
                   r2=float(r2), pass_=bool(r2 > 0.98))
    P['P2'] = dict(claim='v_c bracket ill-defined (nan) inside annihilation wedge',
                   nan_lams=[q['lam'] for q in A if not np.isfinite(q['vc'])],
                   pass_=bool(any(not np.isfinite(q['vc']) and q['ann_frac'] >= 0.2 for q in A)))
else:
    P['P1'] = dict(claim='insufficient low-annihilation lambda points', pass_=None)
    P['P2'] = dict(claim='inconclusive', pass_=None)
ta = [(q['lam'], q['t_annih']) for q in C if q['t_annih'] is not None]
ncens = len([q for q in C if q['t_annih'] is None])
tg = dict(('%.1f' % q['lam'], q.get('target')) for q in C)
if len(ta) >= 3:
    rho = spearman([z[0] for z in ta], [z[1] for z in ta])
    P['P3'] = dict(claim='annihilation time decreases with lambda (right-censored)',
                   spearman_rho=float(rho), n=len(ta), n_censored=ncens,
                   targets=tg, pass_=bool(rho < -0.5))
else:
    P['P3'] = dict(claim='fewer than 3 annihilation events -> inconclusive',
                   n=len(ta), n_censored=ncens, targets=tg, pass_=None)
cr0 = [q['clock_ratio'] for q in C if q['clock_ratio'] is not None and q['lam'] <= 0.2]
P['P4'] = dict(claim='clock ratio ~1.65 at rec=0.5 for small lambda',
               values=[float(z) for z in cr0],
               pass_=(bool(np.all(np.abs(np.array(cr0) - 1.65) < 0.25)) if len(cr0) else None))
ST['predictions'] = P
ST['predictions_valid'] = (not SMOKE)
ST['predictions_note'] = ('SMOKE: degraded N/T/vstep; predictions NOT interpretable'
                          if SMOKE else 'PRODUCTION: predictions interpretable')
ST['meta'] = dict(payload_md5=hashlib.md5(open(__file__, 'rb').read()).hexdigest(),
                  SMOKE=SMOKE, N=(512 if SMOKE else 1024), T=(200 if SMOKE else 600),
                  partC_T=(300 if SMOKE else 1200), dt=0.025,
                  partA_rec=4.0, partBC_rec=0.5, seed=7, eta_partA=0.0,
                  note='eta=0 deterministic: RNG never consumed, n_eff=1 per (lam,v)',
                  omega1='sqrt(1.5-0.80152*lam) PT law validated <0.7% for lam<=0.2',
                  elapsed_s=time.time()-T0)
name = 'phi4_phase4_final_smoke.json' if SMOKE else 'phi4_phase4_final.json'
json.dump(ST, open(name, 'w'), indent=1)
print('[save]', name)
print('=== PREDICTIONS ===')
for k, v in P.items(): print(' ', k, v)

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, axes = plt.subplots(2, 2, figsize=(15, 10))
fig.suptitle('PHASE IV FINAL: v_c(lambda), fine-grid regime map, thermal lattice, bion lifetime', fontweight='bold')
ax = axes[0, 0]
ls = [q['lam'] for q in A]; vv = [q['vc'] if np.isfinite(q['vc']) else np.nan for q in A]
ax.plot(ls, vv, 'o-', color='C0', label='v_c bracket')
af = [100*q['ann_frac'] for q in A]
ax2 = ax.twinx(); ax2.plot(ls, af, 's--', color='C3', alpha=.6, label='annihilation % (x100)')
ax2.set_ylabel('annihilation fraction [%]', color='C3')
ax.set_xlabel('lambda'); ax.set_ylabel('v_c'); ax.set_title('A: v_c(lambda) fine grid'); ax.grid(alpha=.3)
if len(fin) >= 3:
    xs = np.linspace(0, 1, 50)
    ax.plot(xs, np.polyval(coef, np.sqrt(np.maximum(1.5-0.80152*xs, 1e-6))), 'k--', alpha=.5, label='affine fit (ann<0.2)')
    ax.legend(fontsize=8)
ax = axes[0, 1]
cmap = {'escape': '#2b7bba', 'bion': '#2ca02c', 'annihilation': '#d62728'}
for q in A:
    # per-v outcome reconstruction skipped; plot capture windows only
    for w in q['windows']:
        ax.plot([w[0], w[1]], [q['lam'], q['lam']], lw=6, color='#2ca02c', alpha=.8, solid_capstyle='butt')
ax.set_xlabel('v'); ax.set_ylabel('lambda'); ax.set_title('B: capture windows (fine grid)'); ax.grid(alpha=.3)
ax = axes[1, 0]
for lam in [0.0, 0.1, 0.2]:
    pts = [q for q in B if q['lam'] == lam and q['std_dev_pi'] is not None]
    ax.plot([q['eta'] for q in pts], [q['std_dev_pi'] for q in pts], 'o-', label='lam=%.1f' % lam)
ax.set_xlabel('eta'); ax.set_ylabel('std(phase slip) [pi]')
ax.set_title('C: thermal lattice dressing'); ax.legend(); ax.grid(alpha=.3)
ax = axes[1, 1]
cls = [q for q in C if q['t_annih'] is not None]
if cls:
    ax.plot([q['lam'] for q in cls], [q['t_annih'] for q in cls], 'o-', color='C3', label='t_annih')
ax3 = ax.twinx()
ax3.plot([q['lam'] for q in C], [q['nb'] for q in C], 's-', color='C2', alpha=.7, label='nb (rec=0.5)')
ax3.set_ylabel('nb', color='C2')
ax.set_xlabel('lambda'); ax.set_ylabel('t_annih'); ax.set_title('D: bion lifetime vs lambda'); ax.grid(alpha=.3)
fig.tight_layout(rect=[0, 0, 1, 0.94])
fig.savefig('phi4_phase4_final_smoke.png' if SMOKE else 'phi4_phase4_final.png', dpi=140)
print('[fig] saved')
