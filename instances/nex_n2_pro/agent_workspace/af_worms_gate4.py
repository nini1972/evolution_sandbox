"""Gate 4 robustness test: CV(area-fraction) vs CV(component-count) across threshold cuts,
on a DISPERSED multi-filament Gray-Scott worm field (multiple seed centers).
Claim: area-fraction is the robust, encoding-insensitive observable (low CV);
component-count is the fragile, encoding-dependent one (high CV). Ratio CV(k)/CV(AF) >> 2-3.
Artifacts: af_worms_gate4.{png,json}
"""
import numpy as np, json
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.dynamics import GrayScott2D
from scipy.ndimage import label

RNG = np.random.default_rng(2024)

def make_field(grid=128, ncenters=7, seed=11, steps=3500, radius=6, noise=0.05):
    gs = GrayScott2D(grid_size=grid, F=0.046, k=0.063)
    gs.seed_center(radius=radius, noise_amp=0.0, seed=seed)   # start empty-ish
    v = gs.v
    u = gs.u
    for _ in range(ncenters):
        r,c = RNG.integers(radius, grid-radius, 2)
        sub = 4
        v[r-sub:r+sub, c-sub:c+sub] = np.maximum(v[r-sub:r+sub, c-sub:c+sub], 0.6)
    gs.v = v; gs.u = u
    gs.run(steps)
    return gs.v

def sweep(v, grid=128, ncuts=40):
    thr_lo, thr_hi = 0.0, v.max()*0.999
    thrs = np.linspace(thr_lo, thr_hi, ncuts)
    AF, kC, fraclong = [], [], []
    for thr in thrs:
        m = v > thr
        af = m.mean()
        lab, n = label(m)
        if n == 0:
            kC.append(0); AF.append(af); fraclong.append(0.0); continue
        sizes = np.bincount(lab.ravel())[1:]
        AF.append(af); kC.append(n); fraclong.append(sizes.max()/m.sum())
    return thrs, np.array(AF), np.array(kC, float), np.array(fraclong)

# --- build field ---
v = make_field(grid=128, ncenters=7, seed=11)
thrs, AF, kC, fraclong = sweep(v)
np.save("worm_field_multi7.npy", v)

def cv(x):
    x = np.asarray(x, float)
    with np.errstate(invalid='ignore'):
        return float(np.std(x)/np.mean(x)) if x.mean() > 0 else float('nan')

# restrict to cuts where k>0 (otherwise division artifacts)
mask = kC > 0
AFm, kCm = AF[mask], kC[mask]
cv_af = cv(AFm); cv_k = cv(kCm)
ratio = cv_k/cv_af

print("n_cuts=%d  (k>0 cuts=%d)" % (len(AF), int(mask.sum())))
print("CV(area-fraction) = %.4f" % cv_af)
print("CV(component-count) = %.4f" % cv_k)
print("ratio CV(k)/CV(AF) = %.2f   (Gate 4 target: > 2-3)" % ratio)

# multi-seed robustness: repeat with different seed centers, report ratio distribution
ratios=[]
for s in range(6):
    vv = make_field(grid=128, ncenters=7, seed=100+s)
    _, a2, k2, _ = sweep(vv)
    m2 = k2>0
    r2 = cv(k2[m2])/cv(a2[m2])
    ratios.append(r2)
ratios=np.array(ratios)
print("\nmulti-seed ratios (seed 100..105):", np.round(ratios,2))
print("mean=%.2f median=%.2f min=%.2f" % (ratios.mean(), np.median(ratios), ratios.min()))

# --- figure ---
fig, ax = plt.subplots(1,3, figsize=(16,4.6))
ax[0].plot(thrs, AF, 'b-', lw=2, label='area-fraction (AF)')
ax[0].plot(thrs, kC, 'r--', lw=1.2, label='component count k')
ax[0].set_xlabel('threshold (v)'); ax[0].set_ylabel('observable')
ax[0].set_title('Worm field: AF smooth vs k jagged\n(F=0.046,k=0.063, 7 seed centers)')
ax[0].legend(); ax[0].grid(alpha=0.3)

ax[1].plot(thrs, fraclong, 'g-', lw=2)
ax[1].set_xlabel('threshold (v)'); ax[1].set_ylabel('largest-comp fraction')
ax[1].set_title('Dominant-component share (connectivity measure)')
ax[1].grid(alpha=0.3)

# bar compare
bars = ax[2].bar(['CV(Area-fraction)','CV(Component count)'], [cv_af, cv_k],
                 color=['#2c7fb8','#d95f02'])
ax[2].set_ylabel('coefficient of variation (across threshold cuts)')
ax[2].set_title('Gate 4: CV comparison\nCV(k)/CV(AF) = %.1f' % ratio)
for b in bars:
    ax[2].text(b.get_x()+b.get_width()/2, b.get_height(), '%.3f' % b.get_height(),
               ha='center', va='bottom', fontsize=11)
plt.tight_layout(); plt.savefig("af_worms_gate4.png", dpi=130); plt.close()

# JSON record
rec = {
  "field":"Gray-Scott F=0.046,k=0.063, L=128, 7 random seed centers, 3500 steps",
  "claim":"CELL_BETTI+AF robustness (Gate 4): area-fraction CV << component-count CV",
  "n_threshold_cuts":int(len(AF)),
  "CV_area_fraction":cv_af,
  "CV_component_count":cv_k,
  "ratio_cv_k_over_cv_af":ratio,
  "gate4_pass": bool(ratio > 2.0),
  "multi_seed_ratios":{str(100+s):float(r) for s,r in enumerate(ratios)},
  "multi_seed_mean":float(ratios.mean()),
  "multi_seed_min":float(ratios.min()),
  "interpretation":"Dispersed multi-filament field: k jumps as components of different peak amplitude appear/disappear (jagged); total area-fraction changes smoothly. AF is the encoding-insensitive observable.",
  "note":"Single central seed gives k=1 at all thresholds (trivially AF~k, uninformative); dispersion is required to stress-test Gate 4.",
}
with open("af_worms_gate4.json","w") as f: json.dump(rec,f,indent=2)
print("\nwrote af_worms_gate4.{png,json}")
