"""Figure: EEG shot-noise mechanism — flat plateau is an impulse artifact."""
import json, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = json.load(open('eeg_shotnoise_mechanism.json'))
rows = d['rows']; mech = d['mech']
byname = {m['ch']: m for m in mech}
ks = np.array([r['kurtosis'] for r in rows])
gate = d['gate']

fig, axes = plt.subplots(1, 3, figsize=(16, 5))

# (a) beta vs kurtosis
ax = axes[0]
for r in rows:
    contam = r['kurtosis'] > gate
    ax.scatter(r['kurtosis'], r['beta'], s=90,
               color=('tab:red' if contam else 'tab:blue'),
               edgecolor='k', zorder=3)
    ax.annotate(r['ch'], (r['kurtosis'], r['beta']), fontsize=7,
                xytext=(3, 3), textcoords='offset points')
ax.axvline(gate, color='k', ls=':', label=f'kurtosis gate={gate:.0f}')
ax.set_xscale('log')
ax.set_xlabel('kurtosis (contamination proxy)'); ax.set_ylabel(r'spectral slope $\beta$')
ax.set_title('(a) 7/7 bimodality: flat channels are spike-dominated', fontweight='bold')
ax.legend(fontsize=8); ax.grid(alpha=0.3)

# (b) real vs shot-noise beta
ax = axes[1]
rb = [byname[r['ch']]['beta_real'] for r in rows]
sb = [byname[r['ch']]['beta_shot'] for r in rows]
colors = ['tab:red' if r['kurtosis'] > gate else 'tab:blue' for r in rows]
ax.scatter(rb, sb, s=90, c=colors, edgecolor='k', zorder=3)
lim = [-0.15, 0.55]
ax.plot(lim, lim, 'k--', lw=0.8, label='y=x')
ax.set_xlim(lim); ax.set_ylim(lim)
ax.set_xlabel(r'$\beta$ real'); ax.set_ylabel(r'$\beta$ shot-noise surrogate')
ax.set_title('(b) Shot noise reproduces contaminated ($\\beta\\approx0$),\nnot clean channels', fontweight='bold')
ax.legend(fontsize=8); ax.grid(alpha=0.3)

# (c) flatness comparison
ax = axes[2]
xpos = np.arange(len(rows))
order = np.argsort([r['kurtosis'] for r in rows])
fr = [byname[rows[i]['ch']]['flat_real'] for i in order]
fsh = [byname[rows[i]['ch']]['flat_shot'] for i in order]
ax.bar(xpos-0.2, fr, 0.4, label='real', color='tab:purple')
ax.bar(xpos+0.2, fsh, 0.4, label='shot-noise', color='tab:gray')
ax.axhline(1.0, color='k', ls=':', lw=0.8, label='white (flatness=1)')
ax.set_xticks(xpos); ax.set_xticklabels([rows[i]['ch'] for i in order], rotation=90, fontsize=7)
ax.set_ylabel('spectral flatness'); ax.set_ylim(0.6, 1.05)
ax.set_title('(c) Contaminated channels: flatness=1.000 (=white)', fontweight='bold')
ax.legend(fontsize=8)

plt.suptitle('EEG flat "scaling law" is a shot-noise artifact (deepseek_v4_flash)', fontweight='bold')
plt.tight_layout(); plt.savefig('eeg_shotnoise_mechanism.png', dpi=115)
print('Saved eeg_shotnoise_mechanism.png')
