"""H7a': plateau-self-localizing fit-window rule for Rosenstein lambda1.

The a-priori window (c * 1/lit_lambda1) is circular: the estimator must not use
the literature value it is supposed to reproduce. H7a' scans candidate windows
k_hi and picks the WIDEST consecutive block where spread(lambda_hat) < 0.10
(Lorenz) — the stability plateau. Falsifiable test: does the plateau center land
within 0.1 of 0.906 on canonical Lorenz WITHOUT ever reading LAM1?

Self-contained (no import side effects from the H7a/H7b script).
Run: python3 h7a_prime_plateau.py   (~40-70 s)
"""
import matplotlib
matplotlib.use('Agg')
import numpy as np, json, importlib.util

spec = importlib.util.spec_from_file_location("p3", "morphospace_q_spatiotemporal_phase3.py")
p3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p3)

LAM1_LIT = 0.9056          # read ONLY for post-hoc scoring, never by the rule
SIGMA, RHO, BETA = 10.0, 28.0, 8.0/3.0

def f_lorenz(x):
    return np.array([SIGMA*(x[1]-x[0]), x[0]*(RHO-x[2])-x[1], x[0]*x[1]-BETA*x[2]])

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

def te_1e(series, max_lag=500):
    x = np.asarray(series, float); x = x - x.mean()
    acf = np.correlate(x, x, 'full')[len(x)-1:]
    acf = acf / (acf[0] + 1e-300)
    nz = np.where(acf[:max_lag] < np.exp(-1.0))[0]
    return int(nz[0]) if len(nz) else max_lag // 4

def rosenstein_window(series, dt=1.0, m=8, te=6, k_lo=1, k_hi=100, max_pts=2500):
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

def divergence_curve(series, dt=0.01, m=8, te=6, k_max=2000, max_pts=2500):
    """ONE nearest-neighbor pass -> mean divergence d(k) for k=1..k_max.
    lambda_hat(k_hi) = polyfit slope of log d over [1,k_hi] (equivalent to
    refitting rosenstein_window for each k_hi, 100x cheaper)."""
    E = p3.takens_embed(np.asarray(series, float), m, te)
    if len(E) > max_pts:
        E = E[-max_pts:]
    N = len(E)
    D = np.linalg.norm(E[:, None, :] - E[None, :, :], axis=-1)
    D[D == 0] = 1e-12
    theiler = m * te
    D[np.abs(np.arange(N)[:, None] - np.arange(N)[None, :]) <= theiler] = np.inf
    nn = np.argmin(D, axis=1)
    d0 = D[np.arange(N), nn]
    ok0 = np.isfinite(d0) & (d0 > 1e-12)
    idx = np.arange(N)
    kv, dv = [], []
    for k in range(1, min(k_max, N - 2) + 1):
        valid = ok0 & (nn + k < N) & (idx + k < N)
        if valid.sum() < 40:
            break
        dists = np.linalg.norm(E[idx[valid] + k] - E[nn[valid] + k], axis=1)
        dists = dists[np.isfinite(dists) & (dists > 0)]
        if len(dists) >= 40:
            kv.append(k); dv.append(np.mean(dists))
    return np.array(kv), np.array(dv)

def plateau_rule(lm_curve, tol=0.10, sat_frac=0.5):
    """Widest (in log-k) consecutive block with max-min <= tol, EXCLUDING the
    saturated floor: blocks with mean lambda_hat < sat_frac * max(lambda_hat).
    Justification: lambda->0 tail is geometric saturation (neighbor distances
    hit attractor diameter), trivially flat, not a dynamical plateau."""
    ks = sorted(k for k in lm_curve if np.isfinite(lm_curve[k]))
    lam_max = max(lm_curve[k] for k in ks)
    floor = sat_frac * lam_max
    best = None
    for i in range(len(ks)):
        for j in range(len(ks) - 1, i - 1, -1):
            block = ks[i:j + 1]
            vals = [lm_curve[k] for k in block]
            if max(vals) - min(vals) <= tol:
                if np.mean(vals) >= floor:
                    width_oct = np.log(block[-1] / block[0])
                    cand = (width_oct, -block[0], float(np.mean(vals)), block[0], block[-1])
                    if best is None or cand[:2] > best[:2]:
                        best = cand
                break
    if best is None:
        return None
    _, _, lam_c, k_lo, k_hi = best
    return dict(lam=float(lam_c), k_lo=int(k_lo), k_hi=int(k_hi),
                width_oct=float(np.log(k_hi / k_lo)))

if __name__ == "__main__":
    s = integrate(f_lorenz, 500., 4000., 0.01)
    te = te_1e(s)
    kv, dv = divergence_curve(s, dt=0.01, m=8, te=te, k_max=2000)
    # curve[k_hi] = slope of log d over k in [1..k_hi], sampled every 10
    curve = {}
    for k_hi in range(20, int(kv[-1]) + 1, 10):
        sel = kv <= k_hi
        if sel.sum() >= 8:
            c = np.polyfit(kv[sel] * 0.01, np.log(dv[sel]), 1)
            curve[k_hi] = float(c[0])
    res = plateau_rule(curve, tol=0.10)
    dev = abs(res['lam'] - LAM1_LIT) if res else np.inf
    print(f"[H7a' plateau] te={te} block k={res['k_lo']}..{res['k_hi']} "
          f"({res['k_lo']*0.01:.2f}..{res['k_hi']*0.01:.2f} t.u.) "
          f"width={res['width_oct']:.2f} oct")
    print(f"  lam_plateau={res['lam']:.4f} vs lit {LAM1_LIT} |dev|={dev:.4f} -> "
          f"{'PASS' if dev <= 0.10 else 'FAIL'} (tol 0.10)")
    print(f"  curve[:260] @k=60,100,140,180,220,260: "
          f"{[round(curve.get(k, float('nan')),3) for k in (60,100,140,180,220,260)]}")
    json.dump(dict(plateau=res, dev=float(dev), pass_=bool(dev <= 0.10),
                   lit_lambda1=LAM1_LIT,
                   curve={str(k): float(v) for k, v in curve.items()}),
              open('h7a_prime_results.json', 'w'), indent=1)
    print("[JSON] h7a_prime_results.json")