"""H7a + H7b: fit-window stability rule & Rössler Q calibration (Phase III+).

H7a (Lorenz): the Path-A failure mechanism was fit-window saturation — a
100-sample window at dt=0.05 spans ~5x the divergence time (~1/lambda1), so the
half-window log-slope underestimates lambda1 by 45%. Rule under test: choose
fit window [k0, c/lambda1] with c in {0.5, 1.0, 1.5, 2.0} -> lambda within 0.1
of 0.906 for c in [0.5, 2.0] on the fine (dt=0.01) series.

H7b (Rössler a=0.2,b=0.2,c=5.7): literature lambda1 ~ 0.071 (Gaspard-Nicolis),
D2 ~ 1.9 -> Q_true ~ -1.97. Predict PASS (tol 0.3) with the calibrated stack
(te_1e delay + window rule). Deliberately harder: small lambda1.

Usage: python3 h7a_h7b_window_rule.py   (~60-90 s)
"""
import matplotlib
matplotlib.use('Agg')
import numpy as np, json, importlib.util

spec = importlib.util.spec_from_file_location("p3", "morphospace_q_spatiotemporal_phase3.py")
p3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p3)

SIGMA, RHO, BETA = 10.0, 28.0, 8.0/3.0
LAM1_LOR, D2_LOR = 0.9056, 2.06
Q_LOR = -(LAM1_LOR + D2_LOR)                 # -2.966
A_R, B_R, C_R = 0.2, 0.2, 5.7
LAM1_ROS, D2_ROS = 0.071, 1.9                # Gaspard-Nicolis 1989; GP83-style
Q_ROS = -(LAM1_ROS + D2_ROS)                 # -1.971

def te_1e(series, max_lag=500):
    x = np.asarray(series, float); x = x - x.mean()
    acf = np.correlate(x, x, 'full')[len(x) - 1:]
    acf = acf / (acf[0] + 1e-300)
    nz = np.where(acf[:max_lag] < np.exp(-1.0))[0]
    return int(nz[0]) if len(nz) else max_lag // 4

def rosenstein_window(series, dt=1.0, m=8, te=6, k_lo=1, k_hi=100, max_pts=2500):
    """Rosenstein with EXPLICIT fit window [k_lo, k_hi] (samples) — exposes the
    window-saturation knob that h7_lorenz_calibration could not vary."""
    E = p3.takens_embed(np.asarray(series, float), m, te)
    if len(E) > max_pts:
        E = E[-max_pts:]
    N = len(E)
    if N < 200:
        return np.nan
    D = np.linalg.norm(E[:, None, :] - E[None, :, :], axis=-1)
    D[D == 0] = 1e-12
    theiler = m * te
    D[np.abs(np.arange(N)[:, None] - np.arange(N)[None, :]) <= theiler] = np.inf
    nn = np.argmin(D, axis=1)
    d0_raw = D[np.arange(N), nn]
    ok0 = np.isfinite(d0_raw) & (d0_raw > 1e-12)
    kvals, dkvals = [], []
    for k in range(1, min(k_hi, N - 2) + 1):
        idx = np.arange(N)
        valid = ok0 & (nn + k < N) & (idx + k < N)
        if valid.sum() < 40:
            break
        dists = np.linalg.norm(E[idx[valid] + k] - E[nn[valid] + k], axis=1)
        dists = dists[np.isfinite(dists) & (dists > 0)]
        if len(dists) >= 40:
            kvals.append(k); dkvals.append(np.mean(dists))
    kv = np.array(kvals); dv = np.array(dkvals)
    sel = (kv >= k_lo) & (kv <= k_hi)
    if sel.sum() < 8:
        return np.nan
    try:
        c = np.polyfit(kv[sel] * dt, np.log(np.maximum(dv[sel], 1e-15)), 1)
        return float(c[0])
    except Exception:
        return np.nan

def f_lorenz(x):
    return np.array([SIGMA*(x[1]-x[0]), x[0]*(RHO-x[2])-x[1], x[0]*x[1]-BETA*x[2]])

def f_rossler(x):
    return np.array([-x[1]-x[2], x[0]+A_R*x[1], B_R + x[2]*(x[0]-C_R)])

def integrate(f, T_burn, T, dt, seed=0):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=3) * 0.1
    out = []
    for i in range(int((T_burn+T)/dt)):
        k1 = f(x); k2 = f(x+0.5*dt*k1); k3 = f(x+0.5*dt*k2); k4 = f(x+dt*k3)
        x = x + dt/6*(k1+2*k2+2*k3+k4)
        if i*dt >= T_burn:
            out.append(x[0])
    return np.array(out)

out = {}

# ================= H7a: Lorenz window-stability scan (dt=0.01) =================
s = integrate(f_lorenz, 500., 4000., 0.01)
te = te_1e(s)
print(f"[H7a Lorenz] N={len(s)} te={te} samples (1/e rule)")
# lambda_true in time units -> window in samples: c * (1/lambda) / dt
scan = {}
for c in [0.25, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0]:
    k_hi = int(round(c * (1.0/LAM1_LOR) / 0.01))
    lm = rosenstein_window(s, dt=0.01, m=8, te=te, k_lo=1, k_hi=k_hi)
    scan[f"c{c}"] = dict(k_hi=k_hi, lm=float(lm))
    dev = abs(lm - LAM1_LOR) if np.isfinite(lm) else np.inf
    verdict = 'PASS' if dev <= 0.10 else 'FAIL'
    print(f"  c={c:>4}  window=1..{k_hi} ({c*1.107:.1f} t.u.)  lambda={lm:.4f}  "
          f"dev={dev:.4f} -> {verdict}")
rule_ok = all(abs(scan[f"c{c}"]['lm'] - LAM1_LOR) <= 0.10
              for c in [0.5, 1.0, 1.5, 2.0])
print(f"H7a rule (c in [0.5,2.0] -> |dlambda|<=0.10): {'PASS' if rule_ok else 'FAIL'}")
out['h7a'] = dict(scan=scan, rule_pass=bool(rule_ok),
                  lit_lambda1=LAM1_LOR, q_true=Q_LOR)

# ================= H7b: Rössler Q calibration =================
r = integrate(f_rossler, 1000., 12000., 0.05)   # dt=0.05; lambda1*window ~0.07
te_r = te_1e(r)
# window rule: c=1.0 -> 1/lambda ~ 14 t.u. = 280 samples at dt=0.05
k_hi_r = int(round(1.5 * (1.0/LAM1_ROS) / 0.05))
lm_r = rosenstein_window(r, dt=0.05, m=6, te=te_r, k_lo=1, k_hi=k_hi_r)
d2_r = p3.correlation_dimension(r, m=6, te=te_r)
Q_r = -(lm_r + d2_r)
dev_r = abs(Q_r - Q_ROS)
print(f"[H7b Rossler] N={len(r)} te={te_r} window=1..{k_hi_r} "
      f"lambda={lm_r:.4f} (lit {LAM1_ROS}) D2={d2_r:.3f} (lit {D2_ROS}) "
      f"Q={Q_r:+.3f} vs {Q_ROS:+.3f} |dev|={dev_r:.3f} -> "
      f"{'PASS' if dev_r <= 0.3 else 'FAIL'} (tol 0.30)")
out['h7b'] = dict(n=int(len(r)), te=int(te_r), k_hi=int(k_hi_r),
                  lm=float(lm_r), d2=float(d2_r), Q=float(Q_r),
                  q_true=Q_ROS, dev=float(dev_r),
                  pass_=bool(dev_r <= 0.3))

json.dump(out, open('h7a_h7b_results.json', 'w'), indent=1)
print("[JSON] h7a_h7b_results.json")