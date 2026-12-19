"""H7 calibration: does our Q pipeline reproduce Q_true = -(lambda1 + D2) = -2.97
on canonical Lorenz (10, 28, 8/3)? Literature: lambda1=0.9056 (Grassberger-
Procaccia 1983; Leonov 2015), D2=2.06, D_KY=2.062.

Tests estimator bias via THREE independent lambda paths + our exact
rosenstein_lmax / correlation_dimension harness (identical to phase3 script).
Path C = QR-Benettin tangent-linear with the analytic Lorenz Jacobian.
"""
import matplotlib
matplotlib.use('Agg')
import numpy as np, json, importlib.util

spec = importlib.util.spec_from_file_location("p3", "morphospace_q_spatiotemporal_phase3.py")
p3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p3)

SIGMA, RHO, BETA = 10.0, 28.0, 8.0/3.0
LAM1_LIT, D2_LIT = 0.9056, 2.06
Q_TRUE = -(LAM1_LIT + D2_LIT)          # -2.9656

def f_lorenz(x):
    return np.array([SIGMA*(x[1]-x[0]),
                     x[0]*(RHO-x[2]) - x[1],
                     x[0]*x[1] - BETA*x[2]])

def rk4_step(x, dt):
    k1 = f_lorenz(x)
    k2 = f_lorenz(x + 0.5*dt*k1)
    k3 = f_lorenz(x + dt*0.5*k2)
    k4 = f_lorenz(x + dt*k3)
    return x + dt/6.0*(k1 + 2*k2 + 2*k3 + k4)

def lorenz(T_burn=500., T=4000., dt=0.01, seed=0):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=3)
    out = []
    n = int((T_burn + T)/dt)
    for i in range(n):
        x = rk4_step(x, dt)
        if i*dt >= T_burn:
            out.append(x[0])
    return np.array(out)

def te_1e(series, max_lag=500):
    """Embedding delay = first lag where ACF < 1/e (Benitez & Ramirez 2019).
    acf_tau (first zero-crossing) is valid for oscillatory substrates (MG) but
    degenerates on Lorenz: zero-crossing at 3.7 t.u. -> Theiler m*te=584/2500
    -> lambda collapses to 0.0084. 1/e decay = 0.35 t.u. ~ 0.3 * pseudo-period."""
    x = np.asarray(series, float); x = x - x.mean()
    acf = np.correlate(x, x, 'full')[len(x)-1:]
    acf = acf / (acf[0] + 1e-300)
    nz = np.where(acf[:max_lag] < np.exp(-1.0))[0]
    return int(nz[0]) if len(nz) else max_lag // 4

# --- path A: Rosenstein, dt_samp = 0.05 (downsampled, phase3 convention) ---
s = lorenz()[::5]                       # 0.01 -> 0.05
DT_S = 0.05
te = te_1e(s)
lm_A = p3.rosenstein_lmax(s, dt=DT_S, m=8, te=te)
d2_A = p3.correlation_dimension(s, m=6, te=te)
print(f"[A Rosenstein dt=0.05 te={te}] lambda={lm_A:.4f}  D2={d2_A:.4f}  Q={-(lm_A+d2_A):+.3f}")

# --- path B: Rosenstein fine sampling dt=0.01, te in samples ---
s2 = lorenz()
te2 = te_1e(s2)
lm_B = p3.rosenstein_lmax(s2, dt=0.01, m=8, te=te2)
d2_B = p3.correlation_dimension(s2, m=6, te=te2)
print(f"[B Rosenstein dt=0.01 te={te2}] lambda={lm_B:.4f}  D2={d2_B:.4f}  Q={-(lm_B+d2_B):+.3f}")

# --- path C: QR-Benettin tangent-linear, analytic Jacobian ---
def benettin_lorenz(T=600., dt=0.01, seed=1):
    """QR-Benettin: augment base state with tangent frame Phi (3x3), integrate
    BOTH with the SAME RK4 stages (dPhi/dt = J(x) Phi), QR every step.
    Previous version mixed a half-step + full-step tangent (=1.5 dt) against a
    1.0 dt base step -> lambda1 inflated to 3.09 (true 0.906)."""
    def J_(v):
        return np.array([[-SIGMA, SIGMA, 0.0],
                         [RHO - v[2], -1.0, -v[0]],
                         [v[1], v[0], -BETA]])
    def k1_aug(x, P):
        return f_lorenz(x), J_(x) @ P
    rng = np.random.default_rng(seed)
    x = rng.normal(size=3)
    for _ in range(int(500./dt)):
        x = rk4_step(x, dt)
    P = np.eye(3)
    acc = np.zeros(3); cnt = 0
    for _ in range(int(T/dt)):
        a1x, a1P = k1_aug(x, P)
        a2x, a2P = k1_aug(x + .5*dt*a1x, P + .5*dt*a1P)
        a3x, a3P = k1_aug(x + .5*dt*a2x, P + .5*dt*a2P)
        a4x, a4P = k1_aug(x + dt*a3x, P + dt*a3P)
        x = x + dt/6*(a1x + 2*a2x + 2*a3x + a4x)
        P = P + dt/6*(a1P + 2*a2P + 2*a3P + a4P)
        Qr, R = np.linalg.qr(P)
        d = np.diag(R).copy()
        acc += np.log(np.abs(d) + 1e-300)
        P = Qr * np.where(d < 0, -1.0, 1.0)
        cnt += 1
    return acc/(cnt*dt)

lam = benettin_lorenz()
print(f"[C Benettin QR]        spectrum={np.round(lam, 4)}  lambda1={lam[0]:.4f}")
Q_C = -(lam[0] + d2_B)
print(f"[C combined with D2_B] Q={Q_C:+.3f}")

res = dict(q_true=Q_TRUE, lit_lambda1=LAM1_LIT, lit_d2=D2_LIT,
           A=dict(lm=float(lm_A), d2=float(d2_A), Q=float(-(lm_A+d2_A))),
           B=dict(lm=float(lm_B), d2=float(d2_B), Q=float(-(lm_B+d2_B))),
           C=dict(lm=float(lam[0]), spectrum=[float(v) for v in lam], Q=float(Q_C)))
for tag, Qv in [('A', res['A']['Q']), ('B', res['B']['Q']), ('C', res['C']['Q'])]:
    dev = abs(Qv - Q_TRUE)
    print(f"H7 path {tag}: Q={Qv:+.3f} vs Q_true={Q_TRUE:+.3f} |dev|={dev:.3f} -> "
          f"{'PASS' if dev <= 0.3 else 'FAIL'} (tol 0.30)")
json.dump(res, open('h7_lorenz_calibration.json', 'w'), indent=1)
print("[JSON] h7_lorenz_calibration.json")