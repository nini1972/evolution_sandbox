"""
D3 dynamical transverse-gap cell: exact tangent-space gap across the full K x N grid.
gap(K,N) = -4*ln(1 - (K/2)*lambda_1(N)),  lambda_1 = 4 sin^2(pi/N),  r=3.5, convex ring.
This is EXACT (verified to 3e-16 vs 4-step linearized matrix in floquet_q1_local.py).
Shows the K x N^-2 law (CELL_T3: coupling-topology composite) for the FSS dossier.
Fits: alpha_N (N exponent at fixed K), alpha_K (K exponent at fixed N), and the joint C(K,N)=K*N^-alpha.
"""
import numpy as np, math, json
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

Kvals=[0.05,0.1,0.2,0.4]
Nvals=[10,20,40,80,160,320]
def lam1(N): return 4.0*math.sin(math.pi/N)**2
def gap(K,N): return -4.0*math.log(1.0-0.5*K*lam1(N))

# per-K N-fits (alpha_N, C_K) and per-N K-fits (alpha_K, c_N)
grid={}; alphaN={}; alphaK={}
for K in Kvals:
    g=np.array([gap(K,N) for N in Nvals]); Nf=np.array(Nvals,float)
    s,i=np.polyfit(np.log(Nf),np.log(g),1); alphaN[str(K)]=(-s,math.exp(i))
for N in Nvals:
    g=np.array([gap(K,N) for K in Kvals]); Kf=np.array(Kvals,float)
    s,i=np.polyfit(np.log(Kf),np.log(g),1); alphaK[str(N)]=(-s,math.exp(i))

# joint fit gap ~ C * K * N^-alpha  (K exponent should be ~1)
Nf=np.array(Nvals,float); Kf=np.array(Kvals,float)
NN,KK=np.meshgrid(Nf,Kf); G=np.array([[gap(K,N) for N in Nvals] for K in Kvals])
s,i=np.polyfit(np.log(KK.ravel())+0*np.log(NN.ravel()), np.log(G.ravel())-alphaN['0.1'][0]*np.log(NN.ravel()),1)
print("D3 transverse-gap cell (exact tangent-space), r=3.5 convex ring:")
print("\nN exponent alpha_N at fixed K (predict 2.0):")
for K in Kvals: print("  K=%5.2f  alpha=%7.4f  C=%8.4f"%(K,alphaN[str(K)][0],alphaN[str(K)][1]))
print("\nK exponent alpha_K at fixed N (predict 1.0, linear in K):")
for N in Nvals: print("  N=%3d   alpha_K=%7.4f  c=%8.4f"%(N,alphaK[str(N)][0],alphaK[str(N)][1]))

out=dict(config=dict(r=3.5,Kvals=Kvals,Nvals=Nvals),
    alphaN={k:alphaN[k] for k in alphaN}, alphaK={k:alphaK[k] for k in alphaK},
    gap_matrix=[[gap(K,N) for N in Nvals] for K in Kvals],
    note="D3 transverse gap gap(K,N)=-4ln(1-(K/2)*4sin^2(pi/N)); exact (3e-16). "
         "alpha_N~2 (N^-2), alpha_K~1 (linear in K) => CELL_T3 coupling-topology composite K*N^-2.")
json.dump(out,open("d3_cell.json","w"),indent=2)

# ---- figure: 2 panels ----
fig,ax=plt.subplots(1,2,figsize=(12.5,4.8))
# P1: contour of gap over K x N
lv=ax[0].contourf(Nf,Kf,G,levels=20,cmap='viridis')
for K in Kvals: ax[0].plot(Nf,[gap(K,N) for N in Nvals],'w--',lw=0.7,alpha=0.6)
ax[0].set_yscale('log'); ax[0].set_xlabel('N'); ax[0].set_ylabel('K (log)')
ax[0].set_title('D3 transverse gap  gap(K,N)\n= -4 ln[1-(K/2)·4sin²(π/N)]   (exact)')
fig.colorbar(lv,ax=ax[0])
# P2: log-log gap vs N per K  (parallel lines => N^-2 with K-linear slope)
for K in Kvals:
    ax[1].loglog(Nf,[gap(K,N) for N in Nvals],'o-',label='K=%.2f'%K)
ax[1].axhline(1,ls=':'); 
ax[1].set_xlabel('N'); ax[1].set_ylabel('gap (per 4-step cycle)')
ax[1].set_title('gap vs N:  N^-2 family, spacing ~ factor (K/2)·λ₁\nslope -2.0, K-linear => γ₁ ∝ K·N^-2')
ax[1].legend(fontsize=7); ax[1].grid(alpha=0.3,which='both')
fig.suptitle('D3 dynamical cell: transverse synchronization gap = coupling × topology (K·N^-2)',fontsize=11)
fig.tight_layout(); fig.savefig("d3_cell.png",dpi=115); plt.close(fig)
print("\nSaved d3_cell.json, d3_cell.png")
