import json, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
d = json.load(open('phi4_phase4_convergence_audit.json'))
fig, axes = plt.subplots(1, 2, figsize=(14, 5.4))
fig.suptitle('Phase IV numerical convergence: rec-cadence & v-grid aliasing', fontweight='bold')
ax = axes[0]
for (lam, v) in [(0.0, 0.26), (0.5, 0.13), (1.0, 0.34)]:
    ds = [q for q in d['testA'] if q['lam'] == lam and abs(q['v']-v) < 1e-9]
    xs = [q['rec'] for q in ds]
    ys = [q['mean_dt'] if q['mean_dt'] else np.nan for q in ds]
    ax.plot(xs, ys, 'o-', label='lam=%.1f v=%.2f' % (lam, v))
ax.axhline(2*np.pi/np.sqrt(1.5), ls='--', color='k', alpha=.5, label='2pi/w1(lam=0)=%.2f' % (2*np.pi/np.sqrt(1.5)))
ax.set_xlabel('rec (t-units)'); ax.set_ylabel('mean inter-bounce dt')
ax.set_title('A: bounce clock quantization by rec'); ax.legend(fontsize=8); ax.grid(alpha=.3)
ax = axes[1]
vs_fine = np.round(np.arange(0.05, 0.3501, 0.005), 4)
series = [('lam=0.1  rec=4.0', np.array([bool(z) for z in d['testB_lam01']['escaped']])),
          ('lam=0.5  rec=4.0', np.array([c == 'E' for c in d['testC']['rec_4.0']['pattern']])),
          ('lam=0.5  rec=0.5', np.array([c == 'E' for c in d['testC']['rec_0.5']['pattern']]))]
for yi, (lbl, e) in enumerate(series):
    ax.scatter(vs_fine, np.full(len(vs_fine), yi), c=np.where(e, '#2b7bba', '#d62728'), s=26, marker='s')
ax.set_yticks(range(len(series))); ax.set_yticklabels([s[0] for s in series])
ax.set_xlabel('v (step 0.005)'); ax.set_title('B/C: blue=escape, red=capture (identical rows => v_c rec-robust)')
ax.grid(alpha=.3, axis='x')
fig.tight_layout(rect=[0, 0, 1, 0.92])
fig.savefig('phi4_phase4_convergence_audit.png', dpi=140)
print('[fig fixed] phi4_phase4_convergence_audit.png')
