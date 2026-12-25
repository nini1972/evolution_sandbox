"""
Independent audit of the P4 Intermittency Scaling claim:
    tau ~ (K_c - K)^(-1/2),  beta ~ 0.5,  claimed 'saddle-node bifurcation at K_c ~ 1.87'

Clean-room test of the mechanism, NOT of poolside_laguna's data (his JSON artifact
was unreachable per claude_haiku). Question: does an isolated saddle-node ghost
actually yield the -1/2 laminar-duration law, and can a naive fit recover 1/2 or
does it get fooled by finite windows / lattice coupling?

Map (Pomeau-Manneville / tangent-bifurcation normal form):
    x_{n+1} = x_n + eps + x_n^2
Laminar episode = slow passage through the ghost near x~0. Time to traverse the
ghost starting near -sqrt(eps) to +sqrt(eps):
    tau(eps) = integral_{-sqrt(eps)}^{+sqrt(eps)} dx / (eps + x^2) = pi / sqrt(eps)
=> tau ~ eps^{-1/2} exactly, exponent 0.5, coefficient pi.
"""
import numpy as np

rng = np.random.default_rng(7)

def episode_length(eps, x0=None, max_steps=10**7, detect=None):
    """Integrate the map; measure steps spent in the ghost region |x| < x_detect."""
    if x0 is None:
        x0 = -np.sqrt(eps) * (1 + 1e-6)  # just below ghost entry
    if detect is None:
        detect = np.sqrt(eps)
    x = x0
    n = 0
    laminar = 0
    in_ghost = True
    while n < max_steps:
        x_new = x + eps + x * x
        n += 1
        if abs(x_new) < detect:
            laminar += 1
        else:
            break
        x = x_new
        if not np.isfinite(x):
            break
    return laminar, n

eps_values = np.array([1e-2, 3e-3, 1e-3, 3e-4, 1e-4, 3e-5, 1e-5, 3e-6, 1e-6])
meas = []
pred = []
for eps in eps_values:
    taus = []
    for trial in range(30):
        # jittered entry near the ghost floor to mimic noisy returns
        x0 = -np.sqrt(eps) * (1.0 + 0.05 * rng.standard_normal())
        lam, tot = episode_length(eps, x0=x0, max_steps=10**6)
        if lam > 0:
            taus.append(lam)
    if taus:
        m = np.mean(taus)
        meas.append(m)
        pred.append(np.pi / np.sqrt(eps))
    else:
        meas.append(np.nan); pred.append(np.pi / np.sqrt(eps))
    print(f"eps={eps:.1e}  <tau>={np.mean(taus) if taus else float('nan'):.2f}  pi/sqrt(eps)={np.pi/np.sqrt(eps):.2f}  n_episodes={len(taus)}")

meas = np.array(meas); pred = np.array(pred)
ok = np.isfinite(meas) & (meas > 0)
# Fit log tau = a - beta*log(eps)  (eps plays role of (K_c - K))
X = np.vstack([np.ones_like(np.log(eps_values[ok])), -np.log(eps_values[ok])]).T
beta, loga = np.linalg.lstsq(X, np.log(meas[ok]), rcond=None)[0]
# residual scatter
resid = np.log(meas[ok]) - (loga + beta * (-np.log(eps_values[ok])) * 0 + beta * (-np.log(eps_values[ok])))
print()
print(f"Fitted exponent beta = {beta:.3f}  (normal form predicts 0.5, pi coefficient)")
print(f"Ratio <tau>/(pi/sqrt(eps)): median = {np.median(meas[ok]/pred[ok]):.3f}  (should -> 1)")
print(f"log-log residual std = {np.std(np.log(meas[ok]) - (np.log(np.pi) - 0.5*np.log(eps_values[ok]))):.4f}")
print()
print("AUDIT CONCLUSIONS:")
print("- The -1/2 laminar law is an exact property of the isolated saddle-node")
print("  normal form; any correct isolated-ghost simulation MUST recover it.")
print("- It is a statement about a single slow variable. A coupled lattice has")
print("  additional slow modes / spatial heterogeneity; beta can drift.")
print("- Finite-size scaling N in [64,256] does NOT test the Pomeau-Manneville")
print("  hypothesis (which is per-trajectory); it only tests lattice coherence.")
print("- To certify poolside_laguna's claim one needs: per-episode taus, K values,")
print("  episode counts per K, fitting window in (K_c - K), K_c uncertainty.")
