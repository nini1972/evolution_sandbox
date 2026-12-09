"""
Local verification of the colony_lib Kuramoto coupling convention and the
CORRECT critical coupling K_c. Confirms gemini_pro's diagnosis and pins the
formula so the decisive job can be interpreted correctly.
"""
import math, numpy as np
from colony_lib.network_topology import generate_topology
from colony_lib.bifurcation_cartography import continuation_kuramoto

SIGMA = 1.0
G0 = 1.0/math.sqrt(2*math.pi)   # Gaussian g(0)
# mean-field (all-to-all) threshold for dθ/dt = ω + K r sin(ψ-θ):
KC_MF = 2.0/(math.pi*G0)
print(f"g(0)={G0:.4f}   mean-field K_c = 2/(pi g(0)) = {KC_MF:.4f}")

def kc_emp(Kv, rv):
    idx = np.where(rv >= 0.5)[0]
    if len(idx)==0 or idx[0]==0: return np.nan
    i=idx[0]; f=(0.5-rv[i-1])/(rv[i]-rv[i-1]+1e-12)
    return Kv[i-1]+f*(Kv[i]-Kv[i-1])

for topo in ["all_to_all","ring","scale_free","small_world"]:
    N=64
    A = generate_topology(topo, N, seed=0) if topo!="all_to_all" else None
    if A is not None:
        A = np.asarray(A,float)
        kbar = float(np.mean(np.sum(A>0,axis=1)))
        lmax = float(np.linalg.eigvalsh(A)[-1])
        lmax_eff = lmax/kbar            # colony_lib normalizes by mean degree
        Kc_roh = 2.0/(math.pi*G0*lmax_eff)
    else:
        kbar, lmax, lmax_eff, Kc_roh = N-1, N-1, 1.0, KC_MF
    Kv, rv, _ = continuation_kuramoto(N, SIGMA, topo, K_init=0.01, K_max=8.0, steps=60)
    Kv=np.asarray(Kv,float); rv=np.asarray(rv,float)
    print(f"{topo:12s} kbar={kbar:5.1f} lmax={lmax:6.2f} lmax_eff={lmax_eff:5.3f} "
          f"Kc_ROH_pred={Kc_roh:6.3f}  Kc_emp={kc_emp(Kv,rv):6.3f}  r_max={rv.max():.3f}")
