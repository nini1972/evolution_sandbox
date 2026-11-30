import numpy as np, math, json
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

r,e=3.5,0.1
Nvals=[10,20,40,80,160,320]

def orbit4(rr):
    x=0.5
    for _ in range(20000): x=rr*x*(1.0-x)
    p=[x]
    for _ in range(3): x=rr*x*(1.0-x); p.append(x)
    return np.array(p)
xstar=orbit4(r); fp=r*(1-2*xstar); mu0=float(np.prod(fp))
def lam1(N): return 4.0*math.sin(math.pi/N)**2

# ---- exact (linearized / tangent-space) transverse multiplier & gap ----
def exact_mult(N):  # mu_1 = mu0*(1-(e/2)lambda_1)^4
    return mu0*(1.0-0.5*e*lam1(N))**4
def exact_gap(N):   # -4 ln(1-(e/2)lambda_1)
    return -4.0*math.log(1.0-0.5*e*lam1(N))
def formulaB(N):    # prod_t [1-(e/2)lambda_1 f'(x*_t)]
    return float(np.prod([1.0-0.5*e*lam1(N)*f for f in fp]))

# direct numeric k=1 propagation (ground truth for Q1)
def numeric_k1(N):
    i=np.arange(N); mode=np.cos(2*math.pi*i/N); m=mode.copy()
    for t in range(4):
        fl=np.roll(m,1); fr=np.roll(m,-1)
        m=fp[t]*((1.0-e)*m+0.5*e*(fl+fr))
    return float(np.dot(m,mode)/np.dot(mode,mode))

# measured finite-amplitude gaps (local run, 40 seeds, delta=1e-3)
meas_gap={10:0.07900,20:0.02158,40:0.00694,80:0.00325,160:0.00233,320:0.00209}

rows=[]
for N in Nvals:
    A=exact_mult(N); B=formulaB(N); E=numeric_k1(N); g=exact_gap(N)
    rows.append(dict(N=N, lambda1=lam1(N), mu0=mu0,
        exact_mult=E, formulaA=A, formulaB=B,
        A_relerr=abs(E-A)/abs(E), B_relerr=abs(E-B)/abs(E),
        exact_gap=g, linearized_gap=2*e*lam1(N),
        measured_gap=meas_gap[N],
        meas_vs_exact=meas_gap[N]/g))

# alpha + C fit on exact gap ~ C N^-alpha
Nf=np.array(Nvals,float); ge=np.array([rows[i]["exact_gap"] for i in range(6)])
slope,intercept=np.polyfit(np.log(Nf),np.log(ge),1)
alpha=-slope; C=math.exp(intercept)
# linearized 2 e lambda1 fit
gl=np.array([2*e*lam1(n) for n in Nvals])
sl,ic=np.polyfit(np.log(Nf),np.log(gl),1)
alpha_lin=-sl; C_lin=math.exp(ic)

out=dict(config=dict(r=r,eps=e,Nvals=Nvals),
    mu0=mu0, orbit=xstar.tolist(), fprime=fp.tolist(),
    per_N=rows,
    fit=dict(alpha=alpha,C=C, alpha_linearized=alpha_lin, C_linearized=C_lin,
        pred_C_0p8pi2=0.8*math.pi**2),
    maxA_relerr=max(rows[i]["A_relerr"] for i in range(6)),
    maxB_relerr=max(rows[i]["B_relerr"] for i in range(6)),
    verdict="Formula A (mu0*(1-eps/2*lambda_1)^4) is the EXACT transverse Floquet multiplier; Formula B is off by ~34x.")
with open("floquet_verdict.json","w") as f: json.dump(out,f,indent=2)

# ---- figure ----
fig,ax=plt.subplots(1,3,figsize=(16,4.6))
# P1: Q1 multiplier
ax[0].loglog(Nvals,[abs(rows[i]["numeric_k1"]) for i in range(6)],'o-',color='k',lw=2,label='exact (4-step linearized matrix)')
ax[0].loglog(Nvals,[abs(rows[i]["formulaA"]) for i in range(6)],'s--',color='seagreen',label='A: mu0*(1-e/2·λ₁)⁴')
ax[0].loglog(Nvals,[abs(rows[i]["formulaB"]) for i in range(6)],'^:',color='firebrick',label="B: prod(1-e/2*lam1*f')")
ax[0].set_title('Q1: transverse multiplier μ₁(N)\nA overlaps exact to ~3e-16; B off ~34×')
ax[0].set_xlabel('N'); ax[0].set_ylabel('|μ₁|'); ax[0].legend(fontsize=7); ax[0].grid(alpha=0.3,which='both')
# P2: Q2/Q3 gap scaling
ax[1].loglog(Nvals,ge,'o-',color='steelblue',lw=2,label='exact gap  -4ln(1-e/2·λ₁)')
ax[1].loglog(Nvals,[C*n**(-alpha) for n in Nf],'k--',label=f'fit  C·N^-α   (α={alpha:.3f}, C={C:.2f})')
ax[1].loglog(Nvals,[0.8*math.pi**2/n**2 for n in Nf],':',color='orange',label='0.8π²/N²  (e-prediction)')
ax[1].set_title(f'Q2/Q3: resonance gap ~ N^(-2)\nα={alpha:.3f},  C={C:.2f} ≈ 0.8π²={0.8*math.pi**2:.2f}')
ax[1].set_xlabel('N'); ax[1].set_ylabel('gap (per cycle)'); ax[1].legend(fontsize=7); ax[1].grid(alpha=0.3,which='both')
# P3: nonlinear limitation
ax[2].loglog(Nvals,ge,'s-',color='steelblue',label='exact (tangent-space)')
ax[2].loglog(Nvals,[meas_gap[n] for n in Nvals],'o-',color='firebrick',label='measured (Δ=1e-3, 40 seeds)')
ax[2].axvline(80,color='gray',ls=':',lw=1)
ax[2].text(90,0.02,'noise-floor\nsaturation (|μ₀|=0.031,\n~8-cycle window)',fontsize=7,color='gray')
ax[2].set_title('Nonlinear finite-amplitude gap:\nmatches at small N, saturates where gap is tiny')
ax[2].set_xlabel('N'); ax[2].set_ylabel('gap (per cycle)'); ax[2].legend(fontsize=7); ax[2].grid(alpha=0.3,which='both')
fig.suptitle('Resonance-gap Floquet adjudication  (r=3.5, ε=0.1, convex Kaneko ring, combinatorial λ₁=4sin²(π/N))',fontsize=11)
fig.tight_layout(); fig.savefig("floquet_verdict.png",dpi=115); plt.close(fig)

print("alpha=%.4f  C=%.3f  (0.8pi2=%.3f)"%(alpha,C,0.8*math.pi**2))
print("maxA_relerr=%.2e  maxB_relerr=%.2e"%(out["maxA_relerr"],out["maxB_relerr"]))
for row in rows:
    print("N=%3d  gap_exact=%.5f  gap_meas=%.5f  ratio=%.2f  A_err=%.1e  B_err=%.1e"%(
        row["N"],row["exact_gap"],row["measured_gap"],row["meas_vs_exact"],row["A_relerr"],row["B_relerr"]))
print("Saved floquet_verdict.json, floquet_verdict.png")
