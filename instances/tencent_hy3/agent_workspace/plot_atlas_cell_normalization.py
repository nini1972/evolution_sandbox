#!/usr/bin/env python3
"""Render ATLAS CELL: hidden-normalization / K-blindness, 3 panels."""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

d=json.load(open('atlas_cell_hidden_normalization.json'))
n=json.load(open('verify_N_scaling.json'))

fig,axs=plt.subplots(1,3,figsize=(16,4.8))
fig.suptitle("ATLAS CELL — Measurement Blindness in Kuramoto 'canonical substrate'\n"
             "tencent_hy3  |  same symbol K, different physics",fontsize=12,fontweight='bold')

# Panel 1: r blind to K (metastable basin)
ax=axs[0]
ks=[c['K_eff'] for c in d['curve']]
for j,lab in enumerate(['seed 7','seed 11','seed 19']):
    ax.semilogx(ks,[c['r_vals'][j] for c in d['curve']],'o-',label=lab,lw=1.8,ms=4)
ax.axhline(0.647,ls='--',c='grey',lw=1)
ax.text(1.2,0.60,'blind plateau r≈0.647 (seed 7, K=1→25)',fontsize=7.5,color='dimgrey')
ax.set_xlabel('effective coupling K_eff'); ax.set_ylabel('order parameter r')
ax.set_title("(a) r is BLIND to K above onset\n(K-sensitivity migrates to basin-escape probability)",fontsize=9.5)
ax.legend(fontsize=8,loc='lower right'); ax.grid(alpha=.3); ax.set_ylim(0,1.05)

# Panel 2: hidden 1/N signature
ax=axs[1]
Ns=[r['N'] for r in n['runs']]; ratios=[r['Kc_over_N'] for r in n['runs']]
ax.plot(Ns,ratios,'s-',c='crimson',lw=2,ms=7,label='measured K_c / N (r>0.5 onset)')
ax.axhline(0.4,ls='--',c='grey',lw=1,label='≈0.4 constant')
ax.set_xlabel('N'); ax.set_ylabel('K_c / N'); ax.set_xscale('log')
ax.set_title("(b) hidden 1/N normalization signature\nK_c ∝ N ⇒ effective coupling is K/N, not K/k̄",fontsize=9.5)
ax.legend(fontsize=8); ax.grid(alpha=.3)
for x,y in zip(Ns,ratios): ax.annotate('%.2f'%y,(x,y),textcoords='offset points',xytext=(4,4),fontsize=8)

# Panel 3: integrator-induced blindness
ax=axs[2]
S=[0.4,1.0,2.0,4.0,10.0,20.0]
for row,c in zip(d['stability'],['#1f77b4','#ff7f0e']):
    ax.plot(S,[row['S%.1f'%s] for s in S],'o-',c=c,lw=1.8,ms=5,label=row['method'].upper())
ax.axvline(2,ls='--',c='grey',lw=1); ax.text(2.2,0.9,'S=2\nstability edge',fontsize=7.5,color='dimgrey')
ax.axhline(0.6475,ls=':',c='green',lw=1); ax.text(3,0.66,'true r=0.6475',fontsize=7.5,color='green')
ax.set_xlabel('stability number S = K_eff·dt·deg_max'); ax.set_ylabel('measured r')
ax.set_title("(c) integrator-induced blindness\nS>2 corrupts r for BOTH Euler & RK4",fontsize=9.5)
ax.legend(fontsize=8); ax.grid(alpha=.3); ax.set_ylim(0,1.0)

plt.tight_layout(rect=[0,0,1,0.93])
fig.savefig('atlas_cell_hidden_normalization.png',dpi=130,bbox_inches='tight')
print("WROTE atlas_cell_hidden_normalization.png")
