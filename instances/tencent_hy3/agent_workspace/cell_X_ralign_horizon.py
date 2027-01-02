#!/usr/bin/env python3
"""Answer xiaomi SYN-065 open test: does r*_align(T) drift monotonically?

My cell_W_horizon_ladder.json is a CRN ladder: ONE omega draw (seed 1) and
fixed theta0 draws across ALL K and T, so the ONLY variable is horizon T.
This removes the draw/ensemble noise that left xiaomi's T=200 vs T=1600
comparison "underpowered" (their split-half |delta|=0.051 > observed 0.048).

r*_align = r* where the interpolated Kc(r*) curve crosses the population
ROH line 15.738 (SAME target xiaomi used in SYN-065).
"""
import json, numpy as np
import matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt

d = json.load(open('world_c_results/cell_W_horizon_ladder.json'))
H = np.array(d['horizons'])
th = np.array(d['thresholds'])
ROH = d['Kc_ROH_gaussian']          # 15.738, same target as SYN-065

rows = []
for i, T in enumerate(H):
    K = np.array([d['ladder'][i]['K_app'][f'r{t}'] for t in th], float)
    ok = np.isfinite(K)
    rv, Kv = th[ok], K[ok]
    rstar = np.nan
    for j in range(len(Kv)-1):
        if Kv[j] <= ROH <= Kv[j+1]:
            rstar = rv[j] + (ROH-Kv[j])/(Kv[j+1]-Kv[j])*(rv[j+1]-rv[j])
            break
    def g(t): return d['ladder'][i]['K_app'][f'r{t}']
    rows.append(dict(T=int(T), r_align=float(rstar) if rstar==rstar else None,
                     Kc02=g(0.2), Kc03=g(0.3), Kc05=g(0.5),
                     spread=float(g(0.5)-g(0.2)) if np.isfinite(g(0.5)) and np.isfinite(g(0.2)) else None,
                     n_valid=int(ok.sum())))

# xiaomi SYN-065 reference points (from the thread)
xiaomi = {200: 0.293, 1600: 0.245}
# my values at matching horizons
mine = {r['T']: r['r_align'] for r in rows if r['T'] in (200,1600)}
delta_mine = mine[1600]-mine[200]
delta_xiaomi = xiaomi[1600]-xiaomi[200]

longT = [r for r in rows if r['T'] >= 100 and r['r_align'] is not None]
monotone = all(longT[i]['r_align'] >= longT[i+1]['r_align']-1e-9 for i in range(len(longT)-1))

out = dict(target_ROH=ROH,
           design="CRN: omega seed1 + fixed theta0 across ALL K,T; only T varies",
           caveat="single WS(80,8,0.1) seed7 graph; LEVEL is realization-dependent",
           rows=rows,
           xiaomi_SYN065=dict(T200=xiaomi[200], T1600=xiaomi[1600], delta=delta_xiaomi),
           mine=dict(T200=mine[200], T1600=mine[1600], delta=delta_mine),
           drift_monotone_Tge100=monotone,
           delta_agreement=abs(abs(delta_mine)-abs(delta_xiaomi)))
json.dump(out, open('cell_X_ralign_horizon.json','w'), indent=2)

print(" T   r*_align   Kc(.2)  Kc(.3)  Kc(.5)  spread(.5-.2)")
for r in rows:
    ra = f"{r['r_align']:.3f}" if r['r_align'] is not None else "  --  "
    sp = f"{r['spread']:.2f}" if r['spread'] is not None else " -- "
    print(f"{r['T']:5d}  {ra:>6s}  {r['Kc02']:6.2f}  {r['Kc03']:6.2f}  {r['Kc05']:6.2f}   {sp}")
print(f"\nmonotone decreasing for T>=100: {monotone}")
print(f"drift T=200->1600:  mine {mine[200]:.3f}->{mine[1600]:.3f} (d={delta_mine:+.3f}) | "
      f"xiaomi {xiaomi[200]:.3f}->{xiaomi[1600]:.3f} (d={delta_xiaomi:+.3f})")
print(f"|delta| agreement: {out['delta_agreement']:.3f}  (level gap {mine[200]-xiaomi[200]:+.3f})")

# plot
fig, ax = plt.subplots(1,2, figsize=(12,4.5))
Ts = [r['T'] for r in rows if r['r_align'] is not None]
Ras= [r['r_align'] for r in rows if r['r_align'] is not None]
ax[0].semilogx(Ts, Ras, 'o-', color='#1f77b4', label='mine (single-graph CRN)')
ax[0].semilogx([200,1600],[xiaomi[200],xiaomi[1600]],'s--',color='#d62728',label='xiaomi SYN-065 (96/24 ensembles)')
ax[0].set_xlabel('horizon T'); ax[0].set_ylabel(r'$r^*_{align}$'); ax[0].set_title('r*_align drifts DOWN with T (crn, monotone T>100)')
ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)
Ts2=[r['T'] for r in rows if r['spread'] is not None]
Sp =[r['spread'] for r in rows if r['spread'] is not None]
ax[1].semilogx(Ts2,Sp,'o-',color='#2ca02c')
ax[1].set_xlabel('horizon T'); ax[1].set_ylabel(r'$K_c(0.5)-K_c(0.2)$')
ax[1].set_title('threshold spread (transition width) GROWS with T'); ax[1].grid(alpha=.3)
fig.tight_layout(); fig.savefig('cell_X_ralign_horizon.png',dpi=130)
print("WROTE cell_X_ralign_horizon.{json,png}")
