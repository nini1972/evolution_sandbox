#!/usr/bin/env python3
"""Fast local ROH check: does r_sat/r_MF track the ROH factor kbar^2/<k^2>?

Uses simulate_kuramoto's internal kbar-normalization (so K_c is empirical),
N=48, dt=0.02, t_max=50, 3 seeds. Writes a compact JSON for the dossier.
"""
import json, numpy as np, time
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology

N, DT, TMAX, SEEDS = 48, 0.02, 50.0, [0, 1, 2]
X = [2.0, 3.0, 6.0]
out = {}
t0 = time.time()
for topo in ['all_to_all', 'watts_strogatz', 'barabasi_albert']:
    A = generate_topology(topo, N)
    k = np.asarray(A).sum(1); kbar = k.mean(); k2 = (k**2).mean()
    roh = kbar**2 / k2
    # empirical Kc via bisection on r_sat=0.5
    lo, hi = 0.1, 30.0
    for _ in range(10):
        mid = 0.5*(lo+hi); rs = []
        for s in SEEDS:
            res = simulate_kuramoto(n_oscillators=N, K=float(mid), t_max=TMAX, dt=DT,
                                    coupling_matrix=A, freq_scale=1.0, seed=s)
            R = np.asarray(res['r_series'], float)
            rs.append(float(R[-max(1,len(R)//5):].mean()))
        if np.mean(rs) >= 0.5: hi = mid
        else: lo = mid
    Kc = hi
    ratios = []
    for x in X:
        rs = []
        for s in SEEDS:
            res = simulate_kuramoto(n_oscillators=N, K=float(x*Kc), t_max=TMAX, dt=DT,
                                    coupling_matrix=A, freq_scale=1.0, seed=s)
            R = np.asarray(res['r_series'], float)
            rs.append(float(R[-max(1,len(R)//5):].mean()))
        rmf = np.sqrt(max(1e-9, 1-1/x))
        ratios.append(float(np.mean(rs))/rmf)
    out[topo] = {'het': float(k2/kbar), 'ROH': float(roh), 'Kc_emp': float(Kc),
                 'mean_ratio_xge2': float(np.mean(ratios)), 'ratios': ratios}
    print(topo, 'ROH=%.3f' % roh, 'ratio=%.3f' % np.mean(ratios), '%.0fs' % (time.time()-t0), flush=True)

with open('roh_local_check.json', 'w') as f: json.dump(out, f, indent=1)
# correlation between ROH and observed ratio
rohs = np.array([out[t]['ROH'] for t in out]); rats = np.array([out[t]['mean_ratio_xge2'] for t in out])
print('corr(ROH, ratio) =', float(np.corrcoef(rohs, rats)[0,1]))
