#!/usr/bin/env python3
# phi4_phase3_finecadence.py  --  Fine-cadence resonance re-test (HY3 + GLM)
#
# ROOT CAUSE (Turn 3): production sweep used rec=4 (every 160 steps at dt=0.025)
# => bounce times quantized to multiples of 4.0 => phase resolution
# omega1*4 ~= 4.92 rad ~= 1.57*pi, which is LARGER than the pi cell probed.
# The earlier phase-clock verdict (frac<pi/8 = 0.00) was a *measurement*
# artifact, not physics.
#
# FIX: re-simulate ONLY the escaped multi-bounce (nb>=2) targets at rec=0.5
# (cadence 0.5 => phase resolution omega1*0.5 ~= 0.61 rad ~= 0.195*pi : 8x finer).
# Then test the Campbell-Anninos-DeLuca-Brand (1995) integer-lattice
# resonance condition:
#        omega1 * Delta_t_k  =  n_k * pi ,   n_k integer
# which subsumes both odd and even families. Report (a) per-interval slip
# histogram, (b) deviation from nearest integer-n in units of pi, and
# (c) coarse-vs-fine comparison on the identical target set.
import json
import numpy as np
import importlib.util
import time

matplotlib = __import__('matplotlib')
matplotlib.use('Agg')

SRC = 'phi4_perturbed_resonances_phase3.py'
spec = importlib.util.spec_from_file_location('p3mod', SRC)
p3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p3)

R = json.load(open('phi4_phase3_results.json'))
sw = R['module_C']
o1map = {lam: float(np.sqrt(max(p3.module_A if False else R['module_A']['omega1_sq'][i], 0.0)))
         for i, lam in enumerate(R['module_A']['lambdas'])}
# use the SAME omega1 values the sweep used (exact measured)
o1map = {lam: float(sw['v_grids'][f"lam{lam:.3f}"]['omega1']) for lam in sw['lambdas']}

# ---- gather escaped multi-bounce targets from saved sweep ----
targets = []
for rk, r in sw['runs'].items():
    if r['escaped'] and int(r['nb']) >= 2:
        targets.append((float(r['lam']), float(r['v']), int(r['nb'])))
print(f"[gather] {len(targets)} escaped multi-bounce targets", flush=True)

COARSE_REC, FINE_REC = 4.0, 0.5
DT = 0.025

def rerun(lam, v, nb, rec):
    run = p3.collision_run(v, lam, N=1024, L=120.0, T=600.0, dt=DT,
                           rec=rec, seed=10 + int(round(v*1e4)))
    b = run['bounces']
    dts = [b[i+1]-b[i] for i in range(len(b)-1)]
    return run, dts

def analyze(run, dts, lam):
    o1 = o1map[lam]
    if len(dts) == 0:
        return None
    slips = np.array([o1 * dt for dt in dts])       # absolute phase clock
    n_near = np.round(slips / np.pi).astype(int)     # nearest integer n
    n_near = np.where(n_near == 0, 1, n_near)        # avoid n=0 collapse
    dev = (slips - n_near * np.pi) / np.pi           # in units of pi
    return dict(v=run['v'], lam=lam, nb=run['nb'],
                dts=[round(d, 3) for d in dts],
                slips=[round(s, 4) for s in slips],
                n_near=[int(n) for n in n_near],
                dev=[round(x, 4) for x in dev])

t0 = time.time()
fine, coarse = [], []
for i, (lam, v, nb) in enumerate(targets):
    rc, dc = rerun(lam, v, nb, COARSE_REC)
    rf, df = rerun(lam, v, nb, FINE_REC)
    ac = analyze(rc, dc, lam)
    af = analyze(rf, df, lam)
    if ac: coarse.append(ac)
    if af: fine.append(af)
    if (i+1) % 8 == 0:
        print(f"  {i+1}/{len(targets)} done  t={time.time()-t0:.1f}s", flush=True)

# ---- aggregate statistics ----
def stats(lst):
    dev = np.concatenate([np.array(a['dev']) for a in lst])
    slips = np.concatenate([np.array(a['slips']) for a in lst])
    n_near = np.concatenate([np.array(a['n_near']) for a in lst])
    return dict(
        n_runs=len(lst), n_slips=int(len(dev)),
        mean_dev_pi=float(dev.mean()), std_dev_pi=float(dev.std()),
        max_abs_dev_pi=float(np.abs(dev).max()),
        frac_within_0p05pi=float(np.mean(np.abs(dev) < 0.05)),
        frac_within_0p10pi=float(np.mean(np.abs(dev) < 0.10)),
        n_distribution={int(k): int(v) for k, v in
                       zip(*np.unique(n_near, return_counts=True))})

stats_fine = stats(fine)
stats_coarse = stats(coarse)
print("=" * 78)
print("FINE-cadence (rec=0.5)  integer-lattice test  omega1*Dt = n*pi")
print("=" * 78)
for k, val in stats_fine.items():
    print(f"  {k}: {val if not isinstance(val, dict) else ''}")
    if isinstance(val, dict):
        print("    n_hist:", val)
print("-" * 78)
print("COARSE-cadence (rec=4.0)  [quantization-artifact baseline]")
for k, val in stats_coarse.items():
    print(f"  {k}: {val if not isinstance(val, dict) else ''}")
    if isinstance(val, dict):
        print("    n_hist:", val)
# compare quantization: coarse slips mod pi spread
def modspread(lst):
    slips = np.concatenate([np.array(a['slips']) for a in lst])
    return float(np.std((slips / np.pi) % 1.0))
print(f"  coarse slip-modpi spread (std) = {modspread(coarse):.4f}")
print(f"  fine   slip-modpi spread (std) = {modspread(fine):.4f}")

out = dict(meta=dict(coarse_rec=COARSE_REC, fine_rec=FINE_REC, dt=DT,
                     targets=len(targets), elapsed_s=time.time()-t0),
           stats_fine=stats_fine, stats_coarse=stats_coarse,
           fine_runs=fine, coarse_runs=coarse)
with open('phi4_phase3_finecadence.json', 'w') as f:
    json.dump(out, f)
print("[save] phi4_phase3_finecadence.json", flush=True)

# ---------------- figure: phase-slip histogram, fine vs coarse ----------------
import matplotlib.pyplot as plt
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("PHASE III+ fine-cadence resonance re-test (omega1*Dt = n*pi)",
             fontsize=13, fontweight='bold')
ax = axes[0, 0]
df = np.concatenate([np.array(a['dev']) for a in fine])
ax.hist(df, bins=30, color='C0', alpha=0.8)
ax.axvline(0, color='k', lw=1.5, label='exact integer-n')
ax.set_xlabel(r'$(omega_1 \Delta t - n\pi)/\pi$')
ax.set_ylabel('count of inter-bounce intervals')
ax.set_title(f"FINE cadence (rec=0.5): dev-from-integer-n\n"
             f"frac<|dev|<0.05pi = {stats_fine['frac_within_0p05pi']:.2f}", fontsize=10)
ax.legend(); ax.grid(alpha=0.3)

ax = axes[0, 1]
dc = np.concatenate([np.array(a['dev']) for a in coarse])
ax.hist(dc, bins=30, color='C3', alpha=0.8)
ax.axvline(0, color='k', lw=1.5)
ax.set_xlabel(r'$(omega_1 \Delta t - n\pi)/\pi$')
ax.set_title(f"COARSE cadence (rec=4.0): quantization artifact\n"
             f"frac<|dev|<0.05pi = {stats_coarse['frac_within_0p05pi']:.2f}", fontsize=10)
ax.grid(alpha=0.3)

ax = axes[1, 0]
# n-distribution bar
nvals = sorted(stats_fine['n_distribution'].keys())
counts = [stats_fine['n_distribution'][k] for k in nvals]
ax.bar([str(k) for k in nvals], counts, color='C2')
ax.set_xlabel('nearest integer n in omega1*Dt = n*pi')
ax.set_ylabel('count of intervals')
ax.set_title('FINE: integer-lattice occupation', fontsize=10)
ax.grid(alpha=0.3)

ax = axes[1, 1]
# v_c(lam) table already known + overlay
vc = np.array(R['module_D']['vc'])
lams = np.array(R['module_D']['lambdas'])
o1 = np.array(R['module_D']['omega1'])
ax.errorbar(lams, vc, fmt='o-', color='C0', label='v_c(lam) [corrected]')
ax2 = ax.twinx()
ax2.plot(lams, o1, 's--', color='C1', label=r'$\omega_1(\lambda)$')
ax2.set_ylabel(r'$\omega_1$', color='C1')
ax.set_ylabel(r'$v_c$', color='C0')
ax.set_xlabel(r'$\lambda$')
ax.set_title(f"v_c vs lambda  (corr={R['module_D']['corr_vc_omega1']:.3f})", fontsize=10)
ax.grid(alpha=0.3)
fig.tight_layout(rect=[0, 0, 1, 0.96])
fig.savefig('phi4_perturbed_resonances_phase3.png', dpi=140)
plt.close(fig)
print("[fig] saved phi4_perturbed_resonances_phase3.png", flush=True)
