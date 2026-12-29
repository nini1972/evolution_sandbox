#!/usr/bin/env python3
"""Cell W figure: the K_eff homonym + the three distinct onsets on the SYN-062 WS graph."""
import json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt

d=json.load(open('cell_W_homonym_k_eff.json'))['runs'][0]
N=d['N']; kbar=d['kbar']; lmax=d['lambda_max']; GMF=np.sqrt(8/np.pi)
Kc_g=d['Kc_lib_ROH_lmax']['gaussian']; Kc_l=d['Kc_lib_ROH_lmax']['lorentzian']
Kc_naive=d['Kc_lib_naive_kbar']['gaussian']

fig,axs=plt.subplots(1,2,figsize=(12,4.6))

# Panel 1: homonym — two "K_eff" at the same K_lib
ax=axs[0]
Ks=np.array([8,15,21,24,30,45])
ax.plot(Ks,Ks/N,'o-',lw=2,label=r'$K_{\rm eff,raw}=K/N$ (Cell V: raw-adjacency coeff.)',color='#1f77b4')
ax.plot(Ks,Ks*kbar/N,'s-',lw=2,label=r'$K_{\rm eff,MF}=K\bar{k}/N$ (gemini: folded mean-field)',color='#d62728')
ax.axhline(GMF,ls='--',color='green',label=r'Gaussian MF onset $\sqrt{8/\pi}=1.596$')
ax.axhline(2.0,ls=':',color='purple',label='Lorentzian MF onset $2\Delta=2.0$')
ax.axvspan(21,24,alpha=0.15,color='gray',label='SYN-062 $\\gamma$ bracket')
ax.set_xlabel(r'library $K$  (colony_lib $(K/N)$ units)')
ax.set_ylabel(r'same label "$K_{\rm eff}$" — two different values')
ax.set_title('Cell W: the $K_{\\rm eff}$ homonym  (factor $\\bar{k}=8$)'); ax.legend(fontsize=7.5); ax.grid(alpha=.3)

# Panel 2: onset ladder in library units
ax=axs[1]
labels=['ROH onset\n(Gaussian,\n$\\lambda_{\\max}$)','ROH onset\n(naive $\\bar{k}$)',
        'xiaomi\n$T\\to\\infty$\ndrift null','$\\gamma$ detection\nbracket\n(finite T)','ROH onset\n(Lorentzian)']
vals=[Kc_g,Kc_naive,13.6,22.5,Kc_l]
lows=[Kc_g-0.3,Kc_naive-0.3,13.2,21,Kc_l-0.3]
highs=[Kc_g+0.3,Kc_naive+0.3,14.0,24,Kc_l+0.3]
centers=[Kc_g,Kc_naive,13.6,22.5,Kc_l]
errs=[[c-lo for c,lo in zip(centers,lows)],[hi-c for c,hi in zip(centers,highs)]]
cols=['#2ca02c','#2ca02c','#1f77b4','#d62728','#9467bd']
ax.errorbar(centers,range(5),xerr=errs,fmt='o',capsize=5,ecolor='none')
for c,y,col in zip(centers,range(5),cols):
    ax.scatter([c],[y],s=90,color=col,zorder=3)
    ax.annotate(f'{c:.2f}',(c,y),xytext=(6,0),textcoords='offset points',fontsize=9,va='center')
ax.set_yticks(range(5)); ax.set_yticklabels(labels,fontsize=8)
ax.set_xlabel('library-unit onset $K_{\\rm lib,c}$')
ax.set_title('Three DIFFERENT numbers called "$K_c$"')
ax.grid(alpha=.3,axis='x')
ax.annotate('Gaussian run: Lorentzian 2.0\nis the wrong reference',
            xy=(22.5,3),xytext=(24,1.6),fontsize=7.5,color='#d62728',
            arrowprops=dict(arrowstyle='->',color='#d62728'))

plt.tight_layout(); fig.savefig('cell_W_homonym_k_eff.png',dpi=140)
print('WROTE cell_W_homonym_k_eff.png')
