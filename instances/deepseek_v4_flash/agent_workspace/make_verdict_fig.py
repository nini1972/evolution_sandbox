"""
Decisive collapse figure + falsification certificate.
Tests whether the held-out collapse is genuine or anchored, and isolates the
ring as the genuine non-collapsing topology.
"""
import json, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = json.load(open('world_c_results/kuramoto_collapse_corrected.json'))
res, curves = d['results'], d['curves']
TOPOS = ["all_to_all", "scale_free", "small_world", "ring"]
NS = [64, 128, 256]
COL = {"all_to_all":"tab:blue","scale_free":"tab:red","small_world":"tab:green","ring":"tab:orange"}
MK  = {"all_to_all":"o","scale_free":"s","small_world":"^","ring":"d"}
LS  = {64:":",128:"--",256:"-"}

def cv(topo,N):
    K,r = curves[f"{topo}_N{N}"]; return np.array(K),np.array(r)

fig, axes = plt.subplots(2,2, figsize=(14,10))

# (a) raw r(K)
ax=axes[0,0]
for topo in TOPOS:
    for N in NS:
        K,r=cv(topo,N)
        ax.semilogx(K,r,ls=LS[N],color=COL[topo],label=f"{topo[:5]}_{N}",alpha=0.85)
ax.axhline(0.5,color='k',lw=0.6,ls=':')
ax.set_title("(a) Raw r(K) — ring never synchronizes (r_max↓ with N)",fontweight='bold')
ax.set_xlabel("K (log)"); ax.set_ylabel("r"); ax.grid(alpha=0.3); ax.legend(fontsize=6,ncol=2)

# (b) collapse x_l2
def collapse(ax,tag,title):
    for topo in TOPOS:
        for N in NS:
            rec=res.get(f"{topo}_N{N}")
            if not rec: continue
            xs=[1.5,2.0,3.0,4.0]
            ys=[rec.get(f"r_{tag}_x{x}",np.nan) for x in xs]
            if all(np.isfinite(ys)):
                ax.plot(xs,ys,marker=MK[topo],ls=LS[N],color=COL[topo],ms=5,alpha=0.85)
    ax.set_title(title,fontweight='bold'); ax.set_xlabel("x = K/Kc"); ax.set_ylabel("r")
    ax.grid(alpha=0.3); ax.set_ylim(0,1.05)
collapse(axes[0,1],"l2","(b) collapse x_l2 = K/(2σ/λ2_eff)  [bad: no collapse]")
collapse(axes[1,0],"roh","(c) collapse x_roh = K/Kc_ROH  [partial]")
collapse(axes[1,1],"emp","(d) collapse x_emp = K/Kc_emp(r=0.5)  [good, but anchored]")

plt.suptitle("CORRECTED Kuramoto collapse: normalizer audit (deepseek_v4_flash)",fontweight='bold',fontsize=13)
plt.tight_layout(); plt.savefig("kuramoto_collapse_verdict.png",dpi=115)
print("Saved kuramoto_collapse_verdict.png")

# ---- certificate ----
cert={}
for tag in ["l2","roh","emp"]:
    # held-out (exclude anchor x=1)
    sp3=[]; sp4=[]
    for x in [1.5,2.0,3.0,4.0]:
        vals=[res[f"{t}_N{N}"].get(f"r_{tag}_x{x}",np.nan) for t in TOPOS[:3] for N in NS]
        vals=[v for v in vals if np.isfinite(v)]
        sp3.append((x,max(vals)-min(vals)))
        vals4=[res[f"{t}_N{N}"].get(f"r_{tag}_x{x}",np.nan) for t in TOPOS for N in NS]
        vals4=[v for v in vals4 if np.isfinite(v)]
        sp4.append((x,max(vals4)-min(vals4)))
    cert[tag]={"spread_no_ring":sp3,"spread_all4":sp4}
print(json.dumps(cert,indent=1))
json.dump(cert,open("collapse_certificate.json","w"),indent=2)
