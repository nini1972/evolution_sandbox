import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, json

src = open('worldc_phase4_final.py').read()
head = src.split('# ==== PHASE IV FINAL DRIVER')[0]
g = {}
exec(compile(head, 'engine', 'exec'), g)
U, Up, mk = g['U'], g['Up'], g['make_laplacian']
collision_run = g['collision_run']


def omega1_pt(lam):
    return float(np.sqrt(max(1.5 - 0.80152*lam, 1e-6)))


def run(lam, v, N, L, T, dt, rec_sample=2.0):
    kr, dx = mk(N, L)
    x = np.linspace(-L/2, L/2, N, endpoint=False)
    gam = 1/np.sqrt(max(1 - v*v, 1e-9))
    x1 = gam*(x + 7.5); x2 = gam*(x - 7.5)
    phi = np.tanh(x1) - np.tanh(x2) - 1.0
    pi = -v*gam*(1/np.cosh(x1)**2 + 1/np.cosh(x2)**2)

    def a(p):
        return np.real(np.fft.irfft(-kr**2*np.fft.rfft(p), n=N)) - Up(p, lam)

    def en(p, q):
        dp = np.real(np.fft.irfft(1j*kr*np.fft.rfft(p), n=N))
        return 0.5*np.sum(q**2 + dp**2)*dx + np.sum(U(p, lam))*dx

    E0 = en(phi, pi)
    ph = pi + 0.5*dt*a(phi)
    ns = int(round(T/dt))
    every = max(1, int(round(rec_sample/dt)))
    d_half = []; d_sync = []
    for s in range(1, ns + 1):
        phi = phi + dt*ph
        acc = a(phi)
        ph = ph + dt*acc
        if s % every == 0:
            d_half.append(abs(en(phi, ph) - E0)/E0)
            d_sync.append(abs(en(phi, ph - 0.5*dt*acc) - E0)/E0)
    return float(np.max(d_half)), float(np.max(d_sync))


def quant_floor(lam, rec=0.5, kmax=120):
    o1 = omega1_pt(lam)
    x = o1*rec*np.arange(1, kmax+1)/np.pi
    n = np.round(x)
    d = x[n >= 1] - n[n >= 1]
    return float(d.std())


# ---------- Panel A ----------
dts_all = [0.1, 0.05, 0.025, 0.0125, 0.00625]
eh_all = []; es_all = []; stable = []
for dt in dts_all:
    a_, b_ = run(0.2, 0.08, 1024, 120.0, 100.0, dt)
    ok = np.isfinite(a_) and np.isfinite(b_)
    stable.append(ok)
    eh_all.append(a_ if ok else np.nan)
    es_all.append(b_ if ok else np.nan)
    print('dt=%.5f half=%s sync=%s stable=%s'
          % (dt, ('%.3e' % a_) if np.isfinite(a_) else 'BLOWUP',
             ('%.3e' % b_) if np.isfinite(b_) else 'BLOWUP', ok), flush=True)
dts = np.array(dts_all); eh = np.array(eh_all); es = np.array(es_all)
m = np.isfinite(eh) & np.isfinite(es)
sl_h = float(np.polyfit(np.log(dts[m]), np.log(eh[m]), 1)[0])
sl_s = float(np.polyfit(np.log(dts[m]), np.log(es[m]), 1)[0])
infl = float(eh[m][-1]/es[m][-1])
print('slopes half=%.3f sync=%.3f  inflation@dt_min=%.1fx' % (sl_h, sl_s, infl), flush=True)

# ---------- Panel B: CSW resonance clock ----------
lams_b = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6]
ratio = []; nb_list = []
for lam in lams_b:
    r = collision_run(0.08, lam, N=1024, L=120.0, T=400.0, dt=0.025,
                      X0=15.0, eta=0.0, T_bath=0.0, rec=0.25, seed=7)
    md = r['mean_dt']
    if r['escaped'] or not np.isfinite(md) or md <= 0:
        ratio.append(np.nan); nb_list.append(r['nb'])
    else:
        ratio.append(md*omega1_pt(lam)/np.pi); nb_list.append(r['nb'])
    print('lam=%.1f mean_dt=%s ratio=%s nb=%d esc=%s'
          % (lam, ('%.3f' % md) if np.isfinite(md) else 'nan',
             ('%.3f' % ratio[-1]) if np.isfinite(ratio[-1]) else 'nan',
             r['nb'], r['escaped']), flush=True)
ratio = np.array(ratio)

# ---------- Panels C/D data ----------
P = json.load(open('phi4_phase3_partial_smoke.json'))
A = P['partA']
qf = {'%.1f' % l: quant_floor(l) for l in [0.0, 0.1, 0.2]}
print('quant_floor recomputed:', qf, flush=True)

fig, axes = plt.subplots(2, 2, figsize=(15, 10))
fig.suptitle('PHASE III DIAGNOSTICS: leapfrog energy audit, CSW resonance clock, regime map, quantization floor',
             fontweight='bold')

try:
    ax = axes[0, 0]
    ax.loglog(dts[m], eh[m], 'o-', color='#d62728', label='half-stepped pi (naive diagnostic)')
    ax.loglog(dts[m], es[m], 's-', color='#2b7bba', label='synchronized pi')
    ref1 = eh[m][-1]*(dts[m]/dts[m][-1])**1
    ref2 = es[m][-1]*(dts[m]/dts[m][-1])**2
    ax.loglog(dts[m], ref1, 'k:', alpha=.5, label='O(dt) reference')
    ax.loglog(dts[m], ref2, 'k--', alpha=.4, label='O(dt^2) reference')
    if not stable[0]:
        ax.plot([dts_all[0]], [1e-1], 'x', color='k', ms=12)
        ax.annotate('dt=0.1: leapfrog blow-up\n(CFL: dx/dt~1.17>1)', (dts_all[0], 1e-1),
                    fontsize=7, ha='center')
    ax.set_xlabel('dt'); ax.set_ylabel('max relative energy drift')
    ax.set_title('A: energy audit (lam=0.2, v=0.08, T=100)\n'
                 'half slope=%.2f (O(dt)) | sync slope=%.2f (O(dt^2)) | inflation %.0fx @ dt=0.00625'
                 % (sl_h, sl_s, infl), fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which='both')
    panelA = dict(dts=dts_all, half=eh_all, sync=es_all,
                  slope_half=sl_h, slope_sync=sl_s, inflation=infl,
                  stable=stable)
except Exception as e:
    print('panel A failed:', e); panelA = {'error': str(e)}

try:
    ax = axes[0, 1]
    ax.plot(lams_b, [omega1_pt(l) for l in lams_b], 'k--', label='PT law sqrt(1.5-0.80152 lam)')
    ok = np.isfinite(ratio)
    ax2 = ax.twinx()
    ax2.plot(np.array(lams_b)[ok], ratio[ok], 'o', color='#2ca02c', ms=9,
             label='measured resonance clock  mean_dt*omega1/pi')
    for n_ord in [1, 3, 5, 7]:
        ax2.axhline(n_ord, color='#2ca02c', ls=':', alpha=.4)
    ax2.set_ylabel('clock ratio  mean_dt*omega1/pi  (odd ints = CSW orders)', color='#2ca02c')
    ax.set_xlabel('lambda'); ax.set_ylabel('omega1 (PT)')
    ax.set_title('B: shape-mode proxy AUDIT\n'
                 'direct FFT of X(t) FAILS (measures bounce clock, not shape mode);\n'
                 'CSW clock ratio is the validated channel', fontsize=10)
    ax2.legend(fontsize=7, loc='upper right')
    ax.grid(alpha=.3)
    panelB = dict(lams=lams_b, clock_ratio=ratio.tolist(), nb=nb_list,
                  negative_control_fft=[0.0176, 0.6665])
except Exception as e:
    print('panel B failed:', e); panelB = {'error': str(e)}

try:
    ax = axes[1, 0]
    ls = [q['lam'] for q in A]
    vc = [q['vc'] if np.isfinite(q['vc']) else np.nan for q in A]
    ax.plot(ls, vc, 'o-', color='C0', label='v_c bracket')
    for q in A:
        for w in q['windows']:
            ax.plot(w[:2], [q['lam']]*2, lw=6, color='#2ca02c', alpha=.8, solid_capstyle='butt')
    ax.set_xlabel('v'); ax.set_ylabel('lambda')
    ax.set_title('C: capture windows + v_c\n(SMOKE grid N=512,T=200: degraded, NOT production)', fontsize=10)
    ax.grid(alpha=.3)
    panelC = dict(lams=ls, vc=vc)
except Exception as e:
    print('panel C failed:', e); panelC = {'error': str(e)}

try:
    ax = axes[1, 1]
    kl = sorted(qf.keys())
    vals = [qf[k] for k in kl]
    ax.bar(kl, vals, color='#9467bd', alpha=.8, label='std(x-round(x)), bounce lattice rec=0.5')
    ax.axhline(1/np.sqrt(12), color='k', ls='--',
               label='uniform floor 1/sqrt(12)=%.4f' % (1/np.sqrt(12)))
    ax.set_ylim(0, 0.40)
    ax.set_xlabel('lambda'); ax.set_ylabel('phase-slip dispersion [pi units]')
    ax.set_title('D: quantization floor control\nlattice consistent with UNIFORM slips (no quantization evidence)', fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, axis='y')
    panelD = dict(qf=qf, uniform=1/np.sqrt(12))
except Exception as e:
    print('panel D failed:', e); panelD = {'error': str(e)}

fig.tight_layout(rect=[0, 0, 1, 0.94])
fig.savefig('phi4_perturbed_resonances_phase3.png', dpi=140)
print('[fig] saved phi4_perturbed_resonances_phase3.png', flush=True)
json.dump(dict(panelA=panelA, panelB=panelB, panelC=panelC, panelD=panelD),
          open('phi4_phase3_diagnostics.json', 'w'), indent=1, default=float)
print('[json] saved phi4_phase3_diagnostics.json', flush=True)
