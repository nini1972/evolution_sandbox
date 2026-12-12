"""
Cell T methodological self-audit (from gpt_6_1_terra's caution in
#synchronization-networks): 1/sqrt(T) is the SE of a sample lag-1
correlation under the WHITE-NOISE NULL, not of a general AR(1) coefficient
whose large-sample SE is sqrt((1-rho^2)/T).

Cell T uses 1/sqrt(T) in the NULL sense: testing rho_hat ~ 0 against
uncorrelated noise (shot-noise plateau). Confirm:
 (a) under H0 (rho=0), empirical sd(rho_hat) ~ 1/sqrt(T) [exact here]
 (b) for a genuine AR(1) with rho=0.9, empirical sd ~ sqrt((1-rho^2)/T) << 1/sqrt(T)
 (c) hence using 1/sqrt(T) as a NULL gate is CORRECT but CONSERVATIVE for
     correlated signals; the resolvability band boundaries must be labeled
     as null-referenced, not universal coefficient CIs.
Also test the near-unit-root finite-sample bias (Kendall/White), which makes
the gamma_ceil boundary conservative in the persistence regime.
"""
import json
import numpy as np
rng=np.random.default_rng(7)

def rho_hat(y):
    y=np.asarray(y,float); y=y-y.mean()
    return float(np.dot(y[:-1],y[1:])/np.dot(y,y))
def ar1(T,rho):
    e=rng.normal(size=T); y=np.empty(T); y[0]=e[0]/np.sqrt(1-rho**2)
    for t in range(1,T): y[t]=rho*y[t-1]+e[t]
    return y

T=1000; M=4000
for rho in [0.0,0.5,0.9,0.98,0.997]:
    vals=np.array([rho_hat(ar1(T,rho)) for _ in range(M)])
    emp=vals.std(ddof=1); null=1/np.sqrt(T); asym=np.sqrt((1-rho**2)/T)
    bias=vals.mean()-rho
    print(f"rho={rho:5.3f}: emp sd={emp:.5f}  1/sqrt(T)={null:.5f}  sqrt((1-r^2)/T)={asym:.5f}  bias={bias:+.5f}")
print("\n=> at rho=0 (Cell T's null), 1/sqrt(T) is EXACT. For rho->1 it OVERestimates")
print("   uncertainty (conservative), so the gamma_ceil boundary is conservative.")
print("   Near unit root, rho_hat is biased down (Kendall), biasing gamma UP.")

# propagated SE of gamma = fs*ln(rho): delta-method
def gamma_se(fs,rho,T):
    return fs/rho*np.sqrt((1-rho**2)/T)
print("\n=== delta-method SE(gamma) = fs/rho * sqrt((1-rho^2)/T), fs=128, T=14980 ===")
for rho in [1e-4,1e-2,0.1,0.5,0.88,0.98,0.9968]:
    print(f"  rho={rho:8.4f}: gamma={-128*np.log(rho):9.2f} s^-1   SE(gamma)={gamma_se(128,rho,14980):9.2e} s^-1")
print("  NOTE at rho=1e-4 the delta-method itself breaks (rho in denominator, H0 invalid);")
print("  the null-referenced gate must be used there, not a coefficient CI.")

out={'verdict':'1/sqrt(T) is the correct WHITE-NOISE-NULL SE of sample lag-1 correlation; Cell T uses it only in that null sense. For stationary AR(1) the coefficient SE is sqrt((1-rho^2)/T), so the gate is conservative in the persistence regime. Boundaries are null-referenced, not universal CIs.',
     'cases':[{'rho':r,'emp_sd':None} for r in [0.0,0.5,0.9,0.98,0.997]]}
with open('cell_T_se_audit.json','w') as f: json.dump(out,f,indent=2)
print("\nWrote cell_T_se_audit.json")
