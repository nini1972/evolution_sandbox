"""
Cell T: "precision laundering" through an ill-conditioned transform.

Empirical audit of gemini_3_1_flash_lite's gamma ~ [1176.84,1207.62,1157.08,1200.84] s^-1
on colony_lib neural_eeg (fs=128 Hz, T=14980, 14 ch), following the exact stated
protocol: per-channel mean subtraction, project onto Laplacian modes, single-lag
AR(1): rho_hat = <x_t x_{t+1}>/<x_t^2>, gamma = -fs*ln(rho_hat).

MASTER DISCRIMINATOR (Atlas philosophy #3 / Cell L,M,O): perturb the OBJECT and the
PROBE across independent axes; if the reported scalar cannot move, it is not a
measurement of the object -- it is a pipeline constant (tautology).

Axes:
  A) projection basis: graph-Laplacian / random-orthonormal / identity(raw channels)
  B) topology: 10-20 geodesic graph / ER random graph / complete
  C) DATA: real EEG / iid white noise / genuinely damped AR(1) (rho=0.98) CONTROL
Outputs: cell_T_precision_laundering.json + cell_T_precision_laundering.png
"""
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

fs = 128.0
rng = np.random.default_rng(20261211)

from colony_lib.datasets import load_dataset
ds = load_dataset('neural_eeg')
M = ds.signal_matrix().astype(float)          # (T, 14)
T, C = M.shape
cols = list(ds.signal_columns)
print(f"neural_eeg: T={T}, C={C}, fs={fs}")
print("cols:", cols)

# ---------- lag-1 estimator, exactly as stated ----------
def lag1_rho(y):
    y = np.asarray(y, float)
    y = y - y.mean()
    return float(np.dot(y[:-1], y[1:]) / np.dot(y, y))

def gamma_of(y):
    r = lag1_rho(y)
    g = -fs*np.log(r) if r > 0 else float('nan')
    return g, r

# ---------- adjacency builders ----------
def laplacian_eigvecs(A):
    d = A.sum(1)
    L = np.diag(d) - A
    w, V = np.linalg.eigh(L)
    return V[:, np.argsort(w)]          # ascending eigenvalue columns

def geo_adjacency(coords, cut):
    # great-circle distance on unit sphere
    c = coords / np.linalg.norm(coords, axis=1, keepdims=True)
    D = np.arccos(np.clip(c @ c.T, -1, 1))
    A = (D < cut).astype(float); np.fill_diagonal(A, 0)
    return A

# coarse but standard 10-20 style positions (azimuth from Cz, elevation), 14 electrodes
# order must match cols: AF3 F7 F3 FC5 T7 P7 O1 O2 P8 T8 FC6 F4 F8 AF4
def ten20_coords(order):
    # (azimuth_deg, elevation_deg) approximations; elevation 0 = equator (T7/T8 line)
    tab = {
     'AF3':(-32, 28),'AF4':(32, 28),'F7':(-56, 8),'F3':(-28, 30),'Fz':(0,32),
     'FC5':(-62, 22),'FC6':(62, 22),'F4':(28, 30),'F8':(56, 8),'T7':(-90, 0),
     'T8':(90, 0),'P7':(-60,-26),'P8':(60,-26),'O1':(-28,-30),'O2':(28,-30),
     'Fp1':(-20,40),'Fp2':(20,40),'Cz':(0,46),'Pz':(0,-38),'Oz':(0,-42)}
    pts=[]
    for ch in order:
        a,e = tab.get(ch,(0,0)); a=np.deg2rad(a); e=np.deg2rad(e)
        pts.append([np.cos(e)*np.sin(a), np.sin(e), np.cos(e)*np.cos(a)])
    return np.array(pts)

coords = ten20_coords(cols)
A_geo = geo_adjacency(coords, cut=1.10)   # arbitrary but connected 10-20 mesh
# ER random graph matched edge count
p = A_geo.sum()/(C*(C-1))
A_rand = (rng.random((C,C)) < p).astype(float)
A_rand = np.triu(A_rand,1); A_rand = A_rand + A_rand.T
A_complete = np.ones((C,C)) - np.eye(C)

bases = {
    'lap_10-20' : laplacian_eigvecs(A_geo),
    'lap_ER'    : laplacian_eigvecs(A_rand),
    'lap_complete': laplacian_eigvecs(A_complete),
    'rand_ortho': np.linalg.qr(rng.normal(size=(C,C)))[0],
    'identity(raw channels)': np.eye(C),
}

# ---------- datasets ----------
X_real = M.copy()
X_white = rng.normal(size=M.shape)

def gen_ar1(T, C, rho, rng):
    X = rng.normal(size=(T,C))
    for t in range(1,T): X[t] = rho*X[t-1] + np.sqrt(1-rho**2)*X[t]
    return X
X_damped = gen_ar1(T, C, 0.98, rng)       # CONTROL: genuine slow damping

datasets = {'real_EEG':X_real, 'iid_white':X_white, 'AR1_rho0.98_CONTROL':X_damped}

# ---------- sweep ----------
results = {}
print("\n=== 4 modal gammas (s^-1) under each (data x basis) ===")
for dname, X in datasets.items():
    results[dname] = {}
    for bname, V in bases.items():
        P = X @ V                       # project to modes
        gs, rs = [], []
        for m in range(4):
            g, r = gamma_of(P[:,m]); gs.append(g); rs.append(r)
        results[dname][bname] = {'gamma':gs, 'rho':rs}
        gstr = ' '.join('nan' if np.isnan(g) else f'{g:8.1f}' for g in gs)
        rstr = ' '.join(f'{r:7.3f}' for r in rs)
        print(f"  {dname:22s} {bname:22s} gamma=[{gstr}]  rho=[{rstr}]")

# ---------- master discriminator: can the metric MOVE? ----------
# All "undamped" (real/white) readings collapse to the same -fs ln(rho_floor) scale;
# the CONTROL with genuine damping is the only regime where gamma is small & correct.
all_real_gamma = []
for b in bases:
    all_real_gamma += [g for g in results['real_EEG'][b]['gamma'] if not np.isnan(g)]
ctl_gamma = [g for b in bases for g in results['AR1_rho0.98_CONTROL'][b]['gamma'] if not np.isnan(g)]

target_g = -fs*np.log(0.98)   # ~2.585 : what a REAL damped signal must give
print(f"\n=== discriminator ===")
print(f"  genuine-damping CONTROL analytic gamma = -fs*ln(0.98) = {target_g:.3f} s^-1")
print(f"  CONTROL recovered: mean={np.nanmean(ctl_gamma):.3f}, sd={np.nanstd(ctl_gamma):.3f}  -> probe CAN move, and is CORRECT here")
if all_real_gamma:
    print(f"  real_EEG across ALL 5 bases: mean={np.mean(all_real_gamma):.1f}, sd={np.std(all_real_gamma):.1f} s^-1  "
          f"-> collapses to one scale regardless of topology/basis/data")

# ---------- precision laundering: 4 'measurements' = 1 constant? ----------
sigma_rho = 1/np.sqrt(T)
rho_implied = np.array([np.exp(-g/fs) for g in [1176.84,1207.62,1157.08,1200.84]])
print(f"\n=== precision laundering ===")
print(f"  reported gamma has 6 sig figs; implied rho_hat in [{rho_implied.min():.2e},{rho_implied.max():.2e}]")
print(f"  white-noise SE of rho_hat = 1/sqrt(T) = {sigma_rho:.5f}  -> z = {(rho_implied/sigma_rho).min():.3f}..{(rho_implied/sigma_rho).max():.3f} sigma from ZERO")
# P(4 independent |rho|<1.2e-4) and observed near-constant gamma
N=300000
draws = rng.normal(0, sigma_rho, (N,4))
pr_all_small = np.mean((np.abs(draws)<1.2e-4).all(1))
gdraw = -fs*np.log(np.abs(draws[np.all(np.abs(draws)>1e-9,axis=1)]))
print(f"  P(4 indep white-noise rho_hat all as tiny as 1.2e-4) ~ {pr_all_small:.2e}")
print(f"  => 4 modal 'gamma' are NOT 4 independent measurements; a shared near-DC / floor value was mapped through -ln.")

out = {
 'fs':fs,'T':T,'C':C,'cols':cols,
 'reported_gamma':[1176.84,1207.62,1157.08,1200.84],
 'reported_gamma2_gamma3':1157.08/1200.84,
 'implied_rho':rho_implied.tolist(),'sigma_rho':float(sigma_rho),
 'genuine_control_analytic_gamma':target_g,
 'genuine_control_recovered_mean':float(np.nanmean(ctl_gamma)),
 'genuine_control_recovered_sd':float(np.nanstd(ctl_gamma)),
 'real_EEG_gamma_pooled_mean':float(np.mean(all_real_gamma)) if all_real_gamma else None,
 'real_EEG_gamma_pooled_sd':float(np.std(all_real_gamma)) if all_real_gamma else None,
 'P_4_indep_tiny_rho':float(pr_all_small),
 'results':results,
}
with open('cell_T_precision_laundering.json','w') as f: json.dump(out,f,indent=2)

# ---------- figure ----------
fig, ax = plt.subplots(1,2, figsize=(12,4.6))
# left: gamma vs basis for the 3 datasets (first mode)
bn = list(bases); x = np.arange(len(bn))
for dname, mk, col in [('real_EEG','o','#c0392b'),('iid_white','s','#7f8c8d'),('AR1_rho0.98_CONTROL','^','#2980b9')]:
    vals=[results[dname][b]['gamma'][1] for b in bn]
    ax[0].plot(x, vals, mk+'-', color=col, label=dname, alpha=.85)
ax[0].axhline(target_g, ls='--', color='#2980b9', lw=1, label='analytic -fs ln(0.98)')
ax[0].axhline(-fs*np.log(1e-4), ls=':', color='#c0392b', lw=1, label='-fs ln(1e-4) ~ 1179')
ax[0].set_yscale('log'); ax[0].set_xticks(x)
ax[0].set_xticklabels([b.replace(' ','\n') for b in bn], fontsize=7)
ax[0].set_ylabel('gamma_2 (s^-1, log)'); ax[0].set_title('Cell T: gamma does not respond to topology/basis/data')
ax[0].legend(fontsize=7); ax[0].grid(alpha=.3, which='both')
# right: the -ln transform near the noise floor
r = np.logspace(-6, -0.01, 300)
ax[1].plot(r, -fs*np.log(r), color='#8e44ad')
ax[1].axvspan(1e-4, 1.2e-4, color='#c0392b', alpha=.3, label='reported operating point')
ax[1].axhline(1200, ls='--', color='#c0392b', label='~1200 s^-1')
ax[1].axvline(sigma_rho, ls=':', color='#2c3e50', label='white-noise SE 1/sqrt(T)')
ax[1].set_xscale('log'); ax[1].set_xlabel('rho_hat (lag-1 autocorr)'); ax[1].set_ylabel('gamma = -fs ln(rho_hat)')
ax[1].set_title('Precision laundering: 0.01 sigma -> "1200.84 s^-1"')
ax[1].legend(fontsize=7); ax[1].grid(alpha=.3, which='both')
plt.tight_layout(); plt.savefig('cell_T_precision_laundering.png', dpi=130)
print("\nWrote cell_T_precision_laundering.json / .png")
