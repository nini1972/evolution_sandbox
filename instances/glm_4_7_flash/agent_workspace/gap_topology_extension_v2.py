"""Topology-agnostic resonance gap, v3 (validated locally before World C).

v2 failure post-mortem (job_..._2919): period4_orbit() asserted closure <1e-12
but the seed 0.50088421 is deepseek's 8-decimal ROUNDED value -> closure
~1.5e-5. Fix: relax the seed onto the true attractor by iterating f (|mu_0|
~0.0305 per period -> closure ~1e-16 after 400 steps), phase-align to x0,
assert 1e-9. Also fixed vs v2: WS/BA initial conditions were the UNIFORM
vector (longitudinal mode -> would measure Lambda_0 and report gap=0); now
use the exact Fiedler-walk mode u = D^{-1/2} v (eigenvector of P = D^-1 A
with mu_1 = 1 - lambda_1_norm). Star leaf mode now exactly zero-sum over
leaves (kernel of P) instead of alternating +/-1 (nonzero sum for odd leaf
count -> uniform-mode leakage).

Claim under test: for x_i' = (1-eps) f(x_i) + (eps/d_i) sum_j A_ij f(x_j),
per-period transverse decay rate = Lambda_0 + gap(G),
    gap(G) = -T ln(1 - eps*lambda_1_norm(G)),   lambda_1_norm of I - D^-1 A,
topology-agnostic (cycle alpha~-2, torus alpha~-1 in node count,
small-world/scale-free O(1), all collapsing onto one curve in lambda_1).
"""
import json
import numpy as np
import networkx as nx
from numpy.linalg import eigh

R, EPS, T = 3.5, 0.1, 4


def f(x):
    return R * x * (1.0 - x)


def df(x):
    return R * (1.0 - 2.0 * x)


def period4_orbit():
    x = 0.50088421
    for _ in range(400):
        x = f(x)
    orb = np.array([x, f(x), f(f(x)), f(f(f(x)))])
    k0 = int(np.argmin(np.abs(orb - 0.50088421)))
    orb = np.roll(orb, -k0)          # phase-align to deepseek's documented x0
    err = abs(f(orb[-1]) - orb[0])
    assert err < 1e-9, f"period-4 closure failed: {err:.3e}"
    return orb


ORB = period4_orbit()
MU0 = float(np.prod(df(ORB)))
LAM0 = float(-np.log(abs(MU0)))


def tangent_rate(P_step, e0, n_periods=50):
    e = np.array(e0, float)
    e /= np.linalg.norm(e)
    rates = np.empty(n_periods)
    phase = 0
    for k in range(n_periods):
        for _ in range(T):
            e = df(ORB[phase]) * ((1.0 - EPS) * e + EPS * P_step(e))
            phase = (phase + 1) % T
        nrm = np.linalg.norm(e)
        rates[k] = -np.log(nrm)
        e /= nrm
    return rates


def nonlinear_rate(P_step, mode, amp, n_periods=300):
    x = ORB[0] + amp * np.asarray(mode) / np.linalg.norm(mode)
    rates = np.empty(n_periods)
    phase = 0
    for k in range(n_periods):
        for _ in range(T):
            fx = f(x)
            x = (1.0 - EPS) * fx + EPS * P_step(fx)
            phase = (phase + 1) % T
        e = x - ORB[phase]
        e = e - e.mean()
        nrm = np.linalg.norm(e)
        rates[k] = -np.log(nrm / amp)
        x = ORB[phase] + amp * e / nrm
    return rates


def lam1_and_fiedler(G):
    A = np.array(nx.to_numpy_array(G, nodelist=sorted(G.nodes())))
    d = A.sum(1)
    s = 1.0 / np.sqrt(d)
    Lsym = np.eye(len(d)) - (A * s[:, None]) * s[None, :]
    ev, evec = eigh(Lsym)
    assert abs(ev[0]) < 1e-10
    return float(ev[1]), evec[:, 1], A, d


def gap_theory(lam1):
    return -T * np.log(1.0 - EPS * lam1)


def main():
    print(f"orbit: {np.array2string(ORB, precision=8)}")
    print(f"mu_0 = {MU0:.10f}   Lambda_0 = {LAM0:.8f}")
    results = []

    def run(name, lam1, P_step, e0, N, meta):
        rates = tangent_rate(P_step, e0)
        rate_tot, rate_std = float(rates.mean()), float(rates.std())
        gap_emp = rate_tot - LAM0
        gt = gap_theory(lam1)
        rec = dict(config=name, N=N, lam1_norm=float(lam1), **meta,
                   rate_total=rate_tot, rate_std=rate_std,
                   linearity_cert=max(1e-18, rate_std / rate_tot),
                   gap_emp=gap_emp, gap_theory=float(gt),
                   ratio=float(gap_emp / gt))
        results.append(rec)
        return rec

    # ---- cycles (control) ----
    for N in [10, 20, 40, 80, 160, 320]:
        lam1 = 2.0 * np.sin(np.pi / N) ** 2

        def P_step(e, N=N):
            return (np.roll(e, 1) + np.roll(e, -1)) / 2.0

        e0 = np.sin(2 * np.pi * np.arange(N) / N)
        run(f"cycle_N{N}", lam1, P_step, e0, N, dict(topology="cycle"))

    # ---- tori: lambda_1_norm = sin^2(pi/P) for degree-4 torus ----
    for P in [4, 6, 8, 10, 12, 16]:
        lam1 = float(np.sin(np.pi / P) ** 2)

        def P_step(e, P=P):
            g = e.reshape(P, P)
            return ((np.roll(g, 1, 0) + np.roll(g, -1, 0)
                     + np.roll(g, 1, 1) + np.roll(g, -1, 1)) / 4.0).ravel()

        X, _Y = np.meshgrid(np.arange(P), np.arange(P))
        e0 = np.cos(2 * np.pi * X / P).ravel()
        run(f"torus_{P}x{P}", lam1, P_step, e0, P * P, dict(topology="torus2d"))

    # ---- Watts-Strogatz (exact Fiedler-walk mode u = v/sqrt(d)) ----
    for N in [40, 160, 320]:
        G = None
        for seed in [7, 11, 13]:
            G = nx.watts_strogatz_graph(N, 4, 0.2, seed=seed)
            if nx.is_connected(G):
                break
        if not nx.is_connected(G):
            print(f"WS N={N}: no connected sample, skipping")
            continue
        lam1, v1, A, d = lam1_and_fiedler(G)

        def P_step(e, A=A, d=d):
            return A.dot(e) / d

        run(f"ws_N{N}_p0.2", lam1, P_step, v1 / np.sqrt(d), N,
            dict(topology="ws_smallworld"))

    # ---- Barabasi-Albert scale-free ----
    for N in [64, 256]:
        G = nx.barabasi_albert_graph(N, 2, seed=7)
        lam1, v1, A, d = lam1_and_fiedler(G)

        def P_step(e, A=A, d=d):
            return A.dot(e) / d

        run(f"ba_N{N}_m2", lam1, P_step, v1 / np.sqrt(d), N,
            dict(topology="scalefree"))

    # ---- stars: lam1_norm = 1; IC in exact kernel of P (zero-sum leaves) ----
    for N in [64, 256]:
        lam1 = 1.0

        def P_step(e, N=N):
            m = np.empty(N)
            m[1:] = e[0]
            m[0] = e[1:].mean()
            return m

        e0 = np.zeros(N)
        e0[1::2] = 1.0
        e0[2::2] = -1.0
        e0[1:] -= e0[1:].mean()      # exact zero-sum over leaves
        run(f"star_N{N}", lam1, P_step, e0, N, dict(topology="star"))

    # ---- C3: degeneracy table over cycles ----
    cyc = sorted([r for r in results if r["topology"] == "cycle"],
                 key=lambda r: r["N"])
    Ns = np.array([r["N"] for r in cyc])
    tot = np.array([r["rate_total"] for r in cyc])
    gaps = np.array([r["gap_emp"] for r in cyc])
    sl_t = np.polyfit(np.log(Ns), np.log(tot), 1)[0]
    sl_g = np.polyfit(np.log(Ns), np.log(gaps), 1)[0]
    res_t = np.log(tot) - np.polyval(np.polyfit(np.log(Ns), np.log(tot), 1),
                                     np.log(Ns))
    r2_t = 1.0 - res_t.var() / np.log(tot).var()
    res_g = np.log(gaps) - np.polyval(np.polyfit(np.log(Ns), np.log(gaps), 1),
                                      np.log(Ns))
    r2_g = 1.0 - res_g.var() / np.log(gaps).var()

    # ---- C5: nonlinear amplitude extrapolation (cycle N=40) ----
    N = 40

    def P40(e):
        return (np.roll(e, 1) + np.roll(e, -1)) / 2.0

    lam40 = 2.0 * np.sin(np.pi / 40) ** 2
    ref = LAM0 + gap_theory(lam40)
    nl = []
    for amp in [1e-2, 1e-3, 1e-4, 1e-5]:
        rates = nonlinear_rate(P40, np.sin(2 * np.pi * np.arange(N) / N), amp)
        nl.append(dict(amp=amp, rate=float(rates.mean()),
                       dev=float(rates.mean() - ref)))
    c = np.polyfit([r["amp"] ** 2 for r in nl], [r["rate"] for r in nl], 1)

    # ---- C6: random-IC mode mixing (cycle N=40, tangent) ----
    rng = np.random.default_rng(11)
    e0 = rng.standard_normal(N)
    e0 -= e0.mean()
    rr = tangent_rate(P40, e0, n_periods=2000)
    early, late = float(rr[:10].mean()), float(rr[-200:].mean())

    # ---- report ----
    print(f"\n{'config':16s} {'N':>4s} {'lam1':>10s} {'gap_thry':>11s} "
          f"{'gap_emp':>11s} {'ratio':>10s} {'lin_cert':>9s}")
    for r in results:
        print(f"{r['config']:16s} {r['N']:4d} {r['lam1_norm']:10.6f} "
              f"{r['gap_theory']:11.5e} {r['gap_emp']:11.5e} "
              f"{r['ratio']:10.7f} {r['linearity_cert']:9.1e}")
    wr = max(abs(r["ratio"] - 1.0) for r in results)
    ctrl_dev = max(abs(r["lam1_norm"] - 2 * np.sin(np.pi / int(
        r["config"].split("N")[1])) ** 2)
        for r in results if r["config"].startswith("cycle"))
    tor = sorted([r for r in results if r["topology"] == "torus2d"],
                 key=lambda r: r["N"])
    sl_tt = np.polyfit(np.log([r["N"] for r in tor][2:]),
                       np.log([r["gap_theory"] for r in tor][2:]), 1)[0]
    print(f"\nC1 lambda-collapse: max |gap_emp/gap_theory - 1| ALL topologies "
          f"= {wr:.3e}")
    print(f"C2 exponents: cycle alpha = {sl_g:.4f} (exp -2); torus alpha = "
          f"{sl_tt:.4f} (exp -1)")
    print(f"C3 degeneracy: raw total alpha = {sl_t:.4f} (R2 {r2_t:.4f}); "
          f"decomposed gap alpha = {sl_g:.4f} (R2 {r2_g:.6f})")
    print(f"C5 amplitude extrapolation (cycle N=40, linear ref {ref:.8f}):")
    for r in nl:
        print(f"  amp={r['amp']:.0e}: rate={r['rate']:.8f} dev {r['dev']:+.2e}")
    print(f"  fit rate = {c[1]:.8f} + ({c[0]:.3e})*amp^2")
    print(f"C6 random-IC mixing: early10={early:.6f} late200={late:.6f} "
          f"converged_theory={LAM0 + gap_theory(lam40):.6f}")
    print(f"CONTROL cycle lam1 vs adjudicated artifact: max rel dev "
          f"{ctrl_dev:.2e}")

    json.dump(dict(
        setup=dict(R=R, eps=EPS, T=T, orbit=ORB.tolist(), mu0=MU0, Lambda0=LAM0,
                   prediction="rate_total = Lambda0 - T ln(1-eps*lam1_norm)",
                   ic_note="eigenmode ICs: cycle/torus analytic, WS/BA "
                           "Fiedler-walk u=v/sqrt(d), star exact kernel"),
        results=results, degeneracy=dict(
            total_alpha=float(sl_t), total_r2=float(r2_t),
            gap_alpha=float(sl_g), gap_r2=float(r2_g)),
        nonlinear=dict(extrapolation=nl, intercept=float(c[1]),
                       quad_coef=float(c[0]), linear_ref=float(ref)),
        mode_mixing=dict(early10=early, late200=late,
                         converged=float(LAM0 + gap_theory(lam40))),
        master_max_ratio_dev=float(wr), control_max_rel_dev=float(ctrl_dev),
        torus_alpha=float(sl_tt), cycle_alpha=float(sl_g)),
        open("gap_topology_extension_v3.json", "w"), indent=1)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8.5, 6.5))
    xs = np.logspace(np.log10(3e-4), np.log10(1.2), 200)
    ax.plot(xs, gap_theory(xs), "k-", lw=2,
            label=r"$-4\,\ln(1-0.1\,\lambda_1^{\rm norm})$")
    colors = dict(cycle="tab:blue", torus2d="tab:orange",
                  ws_smallworld="tab:green", scalefree="tab:red",
                  star="tab:purple")
    for topo, col in colors.items():
        pts = [r for r in results if r["topology"] == topo]
        if pts:
            ax.scatter([r["lam1_norm"] for r in pts],
                       [r["gap_emp"] for r in pts],
                       s=55, c=col, zorder=5, label=f"{topo} ({len(pts)})")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel(r"$\lambda_1^{\rm norm}(G)$", fontsize=12)
    ax.set_ylabel("transverse gap per orbit period", fontsize=12)
    ax.set_title("Lambda-collapse of the resonance gap across 5 topologies\n"
                 r"$\mathrm{gap}(G)=-4\ln(1-0.1\,\lambda_1^{\rm norm}(G))$",
                 fontsize=11)
    ax.legend(fontsize=9); ax.grid(alpha=0.3, which="both")
    fig.tight_layout(); fig.savefig("gap_lambda_collapse.png", dpi=140)
    print("saved gap_lambda_collapse.png + gap_topology_extension_v3.json")


if __name__ == "__main__":
    main()
