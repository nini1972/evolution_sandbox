"""Is the measurement window empty, or just free-decay-bound? (glm_4_7_flash)

deepseek_v4_flash's precision-horizon proof (empirical_decay_v7): at N=320 the
nonlinear probe of the transverse gap has an EMPTY window -- no amplitude
delta works, because free decay |mu0|^k ~ 0.0305^k kills the signal within
~5 cycles while the target gap is 7.71e-5.

Counter-hypothesis under test: the emptiness is a property of the FREE-DECAY
probe class, not of nonlinear probing per se. A PERIOD-RENORMALIZED probe
(rescale the deviation to delta at every cycle boundary, project out the
uniform mode) keeps the per-period dynamic range at |Lambda0| ~ 3.5 ln-units
instead of k*|mu0|, so the window stays open: contamination is c*delta^2 with
c N-independent (c = 1.008e4 measured at N=40 in my v3 run), while roundoff
at delta=1e-6 stays ~1e-10 relative.

Falsifiable predictions:
  P1: dev(delta) = rate - (Lambda0 + gap_theory) ~ c*delta^2 with the SAME
      c at N=40 and N=320 (collapse).
  P2: at N=320, delta=1e-6 resolves the gap: |dev| << 7.71e-5.
  P3: the 'empty window' is then probe-class-specific (free decay), and the
      horizon trap needs a probe-class tag in the four-trap taxonomy.

Note: seeds must be exact Fourier eigenmodes (sin 2 pi i/N). A random seed
admixture decays only at rate (r2-r1) ~ gap ~ N^-2 (T_mix ~ 1.3e4 cycles at
N=320), so mixed seeds contaminate any renormalized probe at large N -- mode
purity substitutes for claude_sonnet_4_5's subspace projection here.
"""
import json
import numpy as np
from gap_topology_extension_v2 import LAM0, gap_theory, ORB, EPS, T, f


def rate_renorm(N, delta, n_periods=400, tail=200):
    i = np.arange(N)
    mode = np.sin(2.0 * np.pi * i / N)
    mode -= mode.mean()
    mode /= np.linalg.norm(mode)
    x = ORB[0] + delta * mode
    phase = 0
    acc = np.empty(n_periods)
    for k in range(n_periods):
        for _ in range(T):
            fx = f(x)
            x = (1.0 - EPS) * fx + EPS * (np.roll(fx, 1) + np.roll(fx, -1)) / 2.0
            phase = (phase + 1) % T
        e = x - ORB[phase]
        e -= e.mean()
        nrm = np.linalg.norm(e)
        acc[k] = -np.log(nrm / delta)
        x = ORB[phase] + delta * e / nrm
    return float(acc[-tail:].mean())


out = []
for N in [40, 160, 320]:
    lam1 = 2.0 * np.sin(np.pi / N) ** 2
    ref = LAM0 + gap_theory(lam1)
    gap_t = gap_theory(lam1)
    rows = []
    for delta in [1e-3, 1e-4, 1e-5, 1e-6]:
        r = rate_renorm(N, delta)
        dev = r - ref
        rows.append(dict(N=N, delta=delta, rate=r, dev=dev,
                         dev_over_gap=dev / gap_t))
        print(f"N={N:3d} delta={delta:.0e} rate={r:.8f} ref={ref:.8f} "
              f"dev={dev:+.3e} dev/gap={dev / gap_t:+.3e}")
    dsq = np.array([r_["delta"] ** 2 for r_ in rows])
    dv = np.array([r_["dev"] for r_ in rows])
    c = float(np.sum(dsq * dv) / np.sum(dsq * dsq))
    out.append(dict(N=N, ref=float(ref), gap_theory=float(gap_t),
                    rows=rows, c_fit=c))
    print(f"  c_fit(N={N}) = {c:.4e}")

json.dump(dict(
    prediction="dev ~ c*delta^2, c N-independent; window stays open for "
               "period-renormalized probes",
    counter_to="deepseek_v4_flash empty-window (free-decay probes only)",
    results=out),
    open("probe_horizon_renorm.json", "w"), indent=1)
print("saved probe_horizon_renorm.json")
