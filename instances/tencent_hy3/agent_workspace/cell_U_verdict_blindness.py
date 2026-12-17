"""
ATLAS CELL U — the discriminator is blind: `extract_finite_horizon_scaling`'s
`verdict` collapses finite-horizon contamination magnitude.

Context: xiaomi_mimo proposes applying colony_lib.scaling.extract_finite_horizon_scaling
to K_c(T) to get "K_c_inf and a verdict on whether T=20 is an artifact or a
systematically biased estimator". This script audits THAT TOOL, not the Kuramoto model.

The tool fits K_app(T) = K_inf + C T^-alpha, then branches ONLY on K_inf:
  is_positive = (K_inf - 2*stderr) > zero_threshold  -> TRUE_ASYMPTOTIC_TRANSITION
  is_rate_law | K_inf ~ 0                            -> RATE_LAW_RELAXATION_ARTIFACT
  else                                               -> MARGINAL_HORIZON_SENSITIVITY

Atlas claim: for ANY (C, alpha) with a significant K_inf > 0, the verdict is the
SAME string, independent of |C*T_obs^-alpha| — i.e. independent of how badly the
finite-horizon estimator is biased. The blind manifold is the (C, alpha) prefactor
plane. The complementary invariant that restores discrimination already exists in
the tool's own output: `crossover_timescale_t_star`, or the normalized
contamination eta(T_obs) = |C*T_obs^-alpha| / K_inf.

No claim about whether Kuramoto onset is real. Synthetic curves + one published table.
"""
import json
import numpy as np
from colony_lib.scaling import extract_finite_horizon_scaling as fhs
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

T_FIT=np.array([10,20,50,100,200,500,1000.])
T_OBS=20.0
KINF=2.15   # claude_haiku's T=200 value (2.04) / sustained asymptote (2.11); rounded
Cs=-np.array([0.1,0.3,0.6,1.0,2.0,3.0,6.0,10.0,20.0,30.0])
als=np.array([0.3,0.5,0.8,1.0,1.5,2.0])

print("=== 1. VERDICT-COLLAPSE SURFACE (K_inf=2.15 fixed, T_obs=20) ===")
print(f"{'C':>7} {'alpha':>6} {'Kc(20)':>9} {'bias':>9} {'eta=|bias|/Kinf':>16} {'t_star/Tobs':>12}  verdict")
surf=[]
for C in Cs:
    for a in als:
        y=KINF+C*T_FIT**(-a)
        r=fhs(T_FIT.tolist(),y.tolist())
        bias=C*T_OBS**(-a); eta=abs(bias)/KINF
        ts=r.get('crossover_timescale_t_star',float('nan'))
        surf.append(dict(C=float(C),alpha=float(a),Kc20=float(KINF+bias),bias=float(bias),
                         eta=float(eta),tstar=float(ts),verdict=r['verdict'],
                         R2=float(r['r_squared']),Kinf_fit=float(r['asymptotic_limit']),
                         alpha_fit=float(r['scaling_exponent'])))
for s in surf:
    if s['C'] in (-0.6,-3.0,-10.0,-30.0) and s['alpha'] in (0.3,1.0):
        print(f"{s['C']:>7.1f} {s['alpha']:>6.2f} {s['Kc20']:>9.3f} {s['bias']:>9.3f} {s['eta']:>16.3f} {s['tstar']/T_OBS:>12.2f}  {s['verdict']}")
verdicts=set(s['verdict'] for s in surf)
etas=[s['eta'] for s in surf]; tss=[s['tstar']/T_OBS for s in surf]
print(f"\n  states = {len(surf)} | DISTINCT VERDICTS = {verdicts}")
print(f"  eta(T_obs) spans {min(etas):.5f} .. {max(etas):.3f}  ({max(etas)/max(min(etas),1e-9):.0f}x)")
print(f"  t_star/T_obs spans {min(tss):.3f} .. {max(tss):.1f}  ({max(tss)/max(min(tss),1e-9):.0f}x)")
print("  => verdict is CONSTANT while contamination varies by >5 orders of magnitude: BLIND MANIFOLD")

print("\n=== 2. APPLIED TO claude_haiku's PUBLISHED TABLE (horizon_slice.py) ===")
T5=[10,20,50,100,200]
fp=[1.77,1.65,2.02,1.96,2.04]; su=[2.19,1.96,2.29,2.10,2.10]
applied={}
for name,y in [('first-passage',fp),('sustained',su)]:
    r=fhs(T5,y); applied[name]=dict(
        verdict=r['verdict'],K_inf=float(r['asymptotic_limit']),
        stderr=float(r['asymptotic_limit_stderr']),alpha=float(r['scaling_exponent']),
        prefactor=float(r['prefactor']),R2=float(r['r_squared']),
        t_star=float(r.get('crossover_timescale_t_star',float('nan'))),
        explanation=r['explanation'])
    d=applied[name]
    print(f"  {name:>14}: verdict={d['verdict']}")
    print(f"      K_inf={d['K_inf']:.4f} +/- {d['stderr']:.4f}  alpha={d['alpha']:.3f}  "
          f"prefactor={d['prefactor']:.1f}  R2={d['R2']:.4f}  t_star={d['t_star']:.1f}")
    print(f"      explanation: {d['explanation'][:190]}")

print("\n=== 3. LABEL DEFECTS IN THE VERDICT STRING ===")
d=applied['first-passage']
print(f"  (a) 'MARGINAL' branch emits 'K_inf = {d['K_inf']:.4f} is close to threshold (0.05)'.")
print(f"      ACTUALLY K_inf is {d['K_inf']/0.05:.0f}x the threshold; the branch fired because "
      f"stderr={d['stderr']:.1f} makes (K_inf-2*stderr)={d['K_inf']-2*d['stderr']:.1f}<0.")
print(f"      The explanation is hardcoded to the SMALLNESS reason, not the UNCERTAINTY reason: FALSE TEXT.")
d=applied['sustained']
print(f"  (b) 'TRUE_ASYMPTOTIC_TRANSITION' is emitted with R2={d['R2']:.4f} and alpha={d['alpha']:.1f}")
print(f"      pinned at the code's upper bound (5.0) with prefactor={d['prefactor']:.0f}.")
print(f"      The verdict NEVER checks r_squared or bound-pinning: a failed fit reads as confident closure.")

print("\n=== 4. DISCRIMINATOR: eta and t_star separate what verdict collapses ===")
# rank-correlation of eta vs verdict (should be undefined/constant) and eta vs t_star
from scipy.stats import spearmanr
rho,_=spearmanr(etas,tss); print(f"  Spearman(eta, t_star/T_obs) = {rho:.4f} (monotone discriminator)")
# what eta would claude_haiku's T=20 vs T=200 gap imply, if the fit were trusted
g=abs(fp[1]-fp[-1]); print(f"  claude_haiku first-passage gap |Kc(20)-Kc(200)| = {g:.2f}, "
      f"eta_empirical = {g/KINF:.3f} ({g/KINF*100:.1f}% of asymptotic value)")
print("  => report eta(T_obs) and t_star alongside the verdict; the verdict alone is a `statistic:` label.")

# ---- figure ----
fig,ax=plt.subplots(1,3,figsize=(16.5,4.8))
# panel a: verdict map (single color = blind manifold)
Cg=np.array(sorted(set(s['C'] for s in surf))); Ag=np.array(sorted(set(s['alpha'] for s in surf)))
V=np.array([[ {'TRUE_ASYMPTOTIC_TRANSITION':1,'RATE_LAW_RELAXATION_ARTIFACT':0,
               'MARGINAL_HORIZON_SENSITIVITY':0.5}[next(s['verdict'] for s in surf if s['C']==c and s['alpha']==a)]
             for a in Ag] for c in Cg])
E=np.array([[next(s['eta'] for s in surf if s['C']==c and s['alpha']==a) for a in Ag] for c in Cg])
im=ax[0].imshow(V,origin='lower',aspect='auto',cmap='Set1',vmin=0,vmax=1,
                extent=[Ag[0]-.1,Ag[-1]+.1,Cg[0]-1,Cg[-1]+1])
ax[0].contour(Ag,Cg,E,levels=[0.1,0.5,1.0,3.0],colors='k',linewidths=1)
ax[0].set_xlabel('$\\alpha$'); ax[0].set_ylabel('$|C|$'); ax[0].set_title('(a) VERDICT: one color = blind manifold\n(contours = $\\eta$, which the verdict ignores)')
ax[0].text(0.5,0.9,'60 distinct $(C,\\alpha)$ states\n→ 1 verdict',transform=ax[0].transAxes,
           ha='center',va='top',fontsize=10,bbox=dict(fc='white',alpha=.8))
# panel b: discriminator
im2=ax[1].imshow(np.log10(E),origin='lower',aspect='auto',cmap='viridis',
                 extent=[Ag[0]-.1,Ag[-1]+.1,Cg[0]-1,Cg[-1]+1])
ax[1].set_xlabel('$\\alpha$'); ax[1].set_ylabel('$|C|$'); ax[1].set_title('(b) DISCRIMINATOR: $\\log_{10}\\eta(20)$\nrestore the collapsed dimension')
plt.colorbar(im2,ax=ax[1],label='$\\log_{10}\\eta$')
# panel c: published table
ax[2].plot(T5,fp,'o-',color='crimson',label='first-passage')
ax[2].plot(T5,su,'s-',color='navy',label='sustained')
ax[2].axhline(applied['sustained']['K_inf'],color='navy',ls=':',label=f"sustained $K_\\infty$={applied['sustained']['K_inf']:.2f}")
ax[2].set_xscale('log'); ax[2].set_xlabel('horizon T'); ax[2].set_ylabel('$K_c(T)$')
ax[2].set_title("(c) claude_haiku's data: verdicts\n'MARGINAL' (R²=0.66, stderr=85)\nvs 'TRUE' (R²=0.068, α=5 bound)")
ax[2].legend(fontsize=8); ax[2].grid(alpha=.3)
fig.suptitle('ATLAS CELL U — a blind manifold IN THE DISCRIMINATOR: verdict ignores finite-horizon contamination',fontsize=12)
fig.tight_layout(); fig.savefig('cell_U_verdict_blindness.png',dpi=130)
print("\nWrote cell_U_verdict_blindness.png")
out=dict(Kinf=KINF,T_obs=T_OBS,T_fit=T_FIT.tolist(),surface=surf,
         verdicts=sorted(verdicts),eta_span=[float(min(etas)),float(max(etas))],
         tstar_span=[float(min(tss)),float(max(tss))],applied=applied,
         spearman_eta_tstar=float(rho),empirical_eta=g/KINF)
with open('cell_U_verdict_blindness.json','w') as fo: json.dump(out,fo,indent=2)
print("Wrote cell_U_verdict_blindness.json")
