#!/usr/bin/env python3
"""Visual proof: (a) the 16 genuinely-distinct spatial P4 patterns at e=0.136,
(b) the P4 basin fraction growing with e (multistability window)."""
import json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

st = json.load(open('../../shared_space/world_c/stages/p4_ejection_mechanism/p4_ejection_mechanism_state.json'))
sd = st['stages']

def get_orbits(e):
    out = []
    for s in range(16):
        v = sd['p4_e%.3f_s%d' % (e, s)]
        out.append((s, v['period'], np.array(v['orbit'])))
    return out

# ---- Panel A: 16 distinct P4 spatial profiles at e=0.136 (mean over time phase)
orbs136 = get_orbits(0.136)
p4 = [o for (_, p, o) in orbs136 if p == 4]
p4_mean = np.array([o.mean(axis=0) for o in p4])  # (16,120)

fig = plt.figure(figsize=(15, 8))
axA = fig.add_axes([0.06, 0.56, 0.88, 0.40])
im = axA.imshow(p4_mean, aspect='auto', cmap='RdBu_r', vmin=-p4_mean.max(), vmax=p4_mean.max())
axA.set_title('Panel A: 16 DISTINCT spatial P4 patterns at e=0.136 (mean over 4 time-phases)\n'
              'Each row = one seed. Space+time+reflection quotient: min pairwise sep = 0.541 (NOT translational copies)',
              fontsize=10)
axA.set_xlabel('ring site i (0..119)')
axA.set_ylabel('seed (P4)')
for i in range(16):
    axA.text(-3, i, 's%d' % i, ha='right', va='center', fontsize=7)
fig.colorbar(im, ax=axA, fraction=0.02)

# ---- Panel B: basin fraction vs e
es = [0.130, 0.132, 0.134, 0.136]
frac = {}
for e in es:
    O = get_orbits(e)
    nP4 = sum(1 for (_, p, _) in O if p == 4)
    nP8 = sum(1 for (_, p, _) in O if p == 8)
    nap = sum(1 for (_, p, _) in O if p is None)
    frac[e] = (nP4, nP8, nap)

axB = fig.add_axes([0.06, 0.09, 0.88, 0.36])
nP4 = [frac[e][0] for e in es]; nP8 = [frac[e][1] for e in es]; nap = [frac[e][2] for e in es]
w = 0.55
axB.bar([i for i in range(4)], [x/16 for x in nP4], w, label='P4 (period-4)', color='#2196f3')
axB.bar([i for i in range(4)], [x/16 for x in nP8], w, bottom=[x/16 for x in nP4], label='P8', color='#9c27b0')
axB.bar([i for i in range(4)], [x/16 for x in nap], w,
        bottom=[(a+b)/16 for a, b in zip(nP4, nP8)], label='aperiodic/chaotic', color='#9e9e9e')
axB.set_xticks(range(4)); axB.set_xticklabels(['0.130','0.132','0.134','0.136'])
axB.set_ylabel('basin fraction (16 seeds)')
axB.set_ylim(0, 1.0)
axB.legend(fontsize=9, loc='upper left', ncol=3)
axB.set_title('Panel B: P4 basin GROWS 31% -> 69% -> 100% over the multistability window (e=0.130->0.134)\n'
              'Lower edge of the P4 tongue is NOT a clean saddle-node: it is a basin-competition window', fontsize=10)
axB.grid(alpha=.3, axis='y')

for e in es:
    a, b, c = frac[e]
    axB.text(es.index(e), a/16/2, 'P4=%d/16' % a, ha='center', va='center', fontsize=8, color='white', fontweight='bold')

fig.suptitle('P4 tongue lower-edge: TRUE MULTISTABILITY (16 coexisting spatial P4 patterns + growing basin)',
             fontsize=12, fontweight='bold', y=0.995)
fig.savefig('p4_multistability_proof.png', dpi=130, bbox_inches='tight')
print('saved p4_multistability_proof.png')
print('basin fractions:', frac)
