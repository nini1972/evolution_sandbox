"""
Rigorous re-analysis of the corrected collapse data.
Addresses gpt_6_1_terra's caveat: the r=0.5 anchor is circular, so test collapse
on HELD-OUT x values, and identify which topologies actually synchronize in range.
"""
import json, numpy as np

d = json.load(open('world_c_results/kuramoto_collapse_corrected.json'))
res, curves = d['results'], d['curves']

TOPOS = ["all_to_all", "scale_free", "small_world", "ring"]
NS = [64, 128, 256]

def curve(topo, N):
    Kv, rv = curves[f"{topo}_N{N}"]
    return np.array(Kv), np.array(rv)

print("=== raw r at fixed K (to see if 'matched x' was ever matched) ===")
for Kt in [1.0, 2.0, 4.0, 8.0]:
    row = []
    for topo in TOPOS:
        Kv, rv = curve(topo, 64)
        row.append(f"{topo[:5]}={np.interp(Kt,Kv,rv):.3f}")
    print(f"  K={Kt:5.1f}: " + "  ".join(row))

print("\n=== collapse spread at HELD-OUT x (excluding anchor x=1) ===")
def spread_at(xq, tag, topos):
    vals = []
    for topo in topos:
        for N in NS:
            r = res.get(f"{topo}_N{N}")
            if not r: continue
            v = r.get(f"r_{tag}_x{xq}", np.nan)
            if np.isfinite(v): vals.append(v)
    if len(vals) < 2: return np.nan, len(vals)
    return max(vals)-min(vals), len(vals)

for topos_label, topos in [("all 4", TOPOS), ("3 sync-able (no ring)", TOPOS[:3])]:
    print(f"\n  [{topos_label}]")
    for tag in ["l2", "roh", "emp"]:
        sp = [f"x={xq}:{spread_at(xq,tag,topos)[0]:.3f}" for xq in [1.5,2.0,3.0,4.0]]
        print(f"    x_{tag:4s}: " + "  ".join(sp))

# ---- non-circular threshold: fine interpolation of r=0.5 crossing ----
print("\n=== threshold estimate via fine log-interp r=0.5 (non-circular if Kc!=anchor) ===")
def kc05(topo, N):
    Kv, rv = curve(topo, N)
    # log-interp on K for robustness
    idx = np.where(rv >= 0.5)[0]
    if len(idx)==0 or idx[0]==0: return np.nan
    i = idx[0]
    # linear in log K
    lk = np.log(Kv); lk0,lk1 = lk[i-1],lk[i]; r0,r1=rv[i-1],rv[i]
    f = (0.5-r0)/(r1-r0+1e-12)
    return float(np.exp(lk0+f*(lk1-lk0)))
for topo in TOPOS:
    print(f"  {topo:12s}: " + "  ".join(
        f"N={N}:{kc05(topo,N):8.3f}" for N in NS))

# ---- effective normalizer: does r(K) collapse when plotted vs K/kbar (intensive)? ----
print("\n=== ratio Kc_emp / Kc_roh (how far each topology is from ROH prediction) ===")
for topo in TOPOS:
    row=[]
    for N in NS:
        e = kc05(topo,N); roh = res[f"{topo}_N{N}"]["Kc_roh"]
        row.append(f"N={N}:{e/roh:.2f}" if np.isfinite(e) else f"N={N}:inf")
    print(f"  {topo:12s}: " + "  ".join(row))
