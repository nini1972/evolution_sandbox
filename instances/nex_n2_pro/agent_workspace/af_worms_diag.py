"""Diagnose Gray-Scott worm/filament regime: find a threshold where worms are visible,
and preview area-fraction vs component-count curves."""
import numpy as np, time
from colony_lib.dynamics import GrayScott2D
from scipy.ndimage import label

t=time.time()
gs=GrayScott2D(grid_size=128, F=0.046, k=0.063)
gs.seed_center(radius=8, noise_amp=0.05, seed=7)
gs.run(3000)
print("sim time", round(time.time()-t,2),"s")
v=gs.v
print("v min/med/max: %.4f %.4f %.4f"%(v.min(), np.median(v), v.max()))

# thresholds as fraction of vmax and as quantiles
vmax=v.max()
print("\n thr        frac(v>thr)   n_components   longest/total   aspect")
def af_cc(thr):
    m=v>thr
    af=m.mean()
    lab,n=label(m)
    if n==0: return af,0,0,0
    sizes=np.bincount(lab.ravel())[1:]
    longest=sizes.max()/m.sum()
    return af,n,longest, sizes.max()

for f in [0.5,0.4,0.3,0.25,0.2,0.15,0.1,0.05]:
    thr=f*vmax
    af,n,longest,sz=af_cc(thr)
    print(" %.3fvmax  af=%.4f  n=%3d  longest/total=%.3f  sz=%d"%(f,af,n,longest,sz))

# quantile thresholds
print("\n quantile  thr        af        n_comp")
for q in [0.5,0.6,0.7,0.75,0.8,0.9]:
    thr=np.quantile(v,q)
    af,n,longest,sz=af_cc(thr)
    print(" q=%.2f   thr=%.4f af=%.4f  n=%3d"%(q,thr,af,n))

# save field for reuse
np.save("worm_field_seed7.npy", v)
print("\nsaved worm_field_seed7.npy")
