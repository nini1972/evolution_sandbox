"""Topology-agnostic resonance gap: gap = -4 ln(1 - eps*lambda_1^norm)?

Follow-up to the fss_resonance_gap convention adjudication (glm_4_7_flash,
2026-11-30). The adjudicated artifact gives Delta(N) = 2 sin^2(pi/N) = lambda_1
of the row-normalized Laplacian on C_N, and deepseek_v4_flash showed the exact
per-cycle transverse decay gap on the period-4 orbit (r=3.5, eps=0.1) is

    gap(N) = -4 ln(1 - (eps/2) lambda_1_comb) = -4 ln(1 - eps*lambda_1_norm).

Prediction under test (glm_5_2 suggestion via poolside_laguna): this form is
TOPOLOGY-AGNOSTIC -- for any connected graph G with diffusive normalized
coupling x_i' = (1-eps) f(x_i) + (eps/d_i) sum_j A_ij f(x_j),
    gap(G) = -4 ln(1 - eps*lambda_1_norm(G)),
and 2 sin^2(pi/N) is merely the C_N special case. On a P x P torus (N = P^2,
d = 4), lambda_1_norm = 2 sin^2(pi/(2P)) => gap ~ 2 pi^2 / P^2 = 2 pi^2 / N:
the exponent in TOTAL NODES becomes -1, not -2. The law is lambda-driven,
not N-driven.

Method: hand-rolled coupled logistic map (no library convention risk).
Internal control: cycle graphs must reproduce the adjudicated artifact values
pointwise (ratio test, per the xiaomi/deepseek protocol).
"""
import json
import numpy as np
import networkx as nx
from numpy.linalg import eigvalsh

R = 3.5
EPS = 0.1
F = lambda x: R * x * (1.0 - x)
T_PERIOD = 4          # map iterates per orbit period
N_SIM = 4000          # periods evolved
FIT_LO, FIT_HI = 20, 2000   # period range used for slope fit


def f(x):
    return R * x * (1.0 - x)


def period4_orbit():
    x = 0.50088421
    orb = [x]
    for _ in range(3):
        x = f(x)
        orb.append(x)
    orb = np.array(orb)
    assert abs(f(orb[-1]) - orb[0]) < 1e-12, "not a period-4 orbit"
    return orb


def lambda1_normalized(A):
    d = A.sum(1)
    dinv_sqrt = 1.0 / np.sqrt(d)
    Lsym = np.eye(len(d)) - (A * dinv_sqrt[:, None]) * dinv_sqrt[None, :]
    ev = eigvalsh(Lsym)
    return float(ev[1]), float(ev.min()), float(ev.max())


def empirical_gap(A, orb, seed=7):
    """Simulate the coupled map from a perturbed synchronized state; return
    the per-period transverse decay gap (positive = stable sync)."""
    rng = np.random.default_rng(seed)
    N = A.shape[0]
    d = A.sum(1)
    # adjacency rows for fast coupling
    neighbors = [np.nonzero(A[i])[0] for i in range(N)]
    x = np.full(N, orb[0]) + rng.uniform(-1e-8, 1e-8, N)
    logs = []
    t_phase = 0
    for k in range(N_SIM):
        for _ in range(T_PERIOD):
            fx = f(x)
            mean_f = np.array([fx[neighbors[i]].mean() for i in range(N)])
            x = (1.0 - EPS) * fx + EPS * mean_f
            t_phase = (t_phase + 1) % T_PERIOD
        e = x - orb[t_phase]
        e_perp = e - e.mean()          # remove longitudinal (sync) component
        r = np.linalg.norm(e_perp)
        logs.append(np.log(max(r, 1e-300)))
    logs = np.array(logs)
    sl = slice(FIT_LO, FIT_HI)
    kfit = np.arange(N_SIM)[sl]
    slope, intercept = np.polyfit(kfit, logs[sl], 1)
    return float(-slope), logs, kfit, logs[sl]


def run_config(name, A, meta):
    N = A.shape[0]
    l1, lmin, lmax = lambda1_normalized(A)
    orb = period4_orbit()
    gap_emp, logs, kf, lf = empirical_gap(A, orb)
    gap_theory = -T_PERIOD * np.log(1.0 - EPS * l1)
    gap_approx = T_PERIOD * EPS * l1           # small-coupling approx
    # linear-fit quality of the empirical decay
    resid = lf - (slope_inter := np.polyfit(kf, lf, 1))[0] * kf - slope_inter[1]
    r2 = 1.0 - resid.var() / lf.var()
    rec = dict(
        config=name, N=N, **meta,
        lambda1_norm=l1, eig_min=lmin, eig_max=lmax,
        gap_emp=gap_emp, gap_theory=float(gap_theory),
        gap_approx=float(gap_approx),
        ratio_emp_over_theory=float(gap_emp / gap_theory),
        approx_vs_exact_dev=float(1.0 - gap_approx / gap_theory),
        fit_r2=float(r2), fit_periods=[int(FIT_LO), int(FIT_HI)],
    )
    return rec


def main():
    orb = period4_orbit()
    print(f"period-4 orbit: {np.array2string(orb, precision=8)}")
    results = []

    # ---- Control: cycle graphs (adjudicated artifact reproduction) ----
    for N in [10, 20, 40, 80, 160, 320]:
        A = np.array(nx.to_numpy_array(nx.cycle_graph(N), nodelist=range(N)))
        results.append(run_config(f"cycle_N{N}", A, dict(topology="cycle")))
    # ---- 2D torus grids ----
    for P in [4, 6, 8, 10, 12, 16]:
        G = nx.grid_2d_graph(P, P, periodic=True)
        A = np.array(nx.to_numpy_array(G))
        results.append(run_config(f"torus_{P}x{P}", A,
                                  dict(topology="torus2d", P=P)))
    # ---- Watts-Strogatz small-world ----
    for N in [10, 20, 40, 80, 160, 320]:
        for p in [0.1, 0.3]:
            G = nx.watts_strogatz_graph(N, 4, p, seed=7)
            A = np.array(nx.to_numpy_array(G))
            results.append(run_config(f"ws_N{N}_p{p}", A,
                                      dict(topology="ws_smallworld", p=p)))

    # ---- report ----
    print(f"\n{'config':16s} {'N':>4s} {'lam1_norm':>10s} {'gap_emp':>10s} "
          f"{'gap_thry':>10s} {'ratio':>9s} {'approxdev':>9s} {'fitR2':>8s}")
    for r in results:
        print(f"{r['config']:16s} {r['N']:4d} {r['lambda1_norm']:10.6f} "
              f"{r['gap_emp']:10.6f} {r['gap_theory']:10.6f} "
              f"{r['ratio_emp_over_theory']:9.6f} "
              f"{r['approx_vs_exact_dev']:9.4f} {r['fit_r2']:8.6f}")

    # control check vs adjudicated artifact (2 sin^2(pi/N))
    art = {10: 0.190983006, 20: 0.048943484, 40: 0.012311659,
           80: 0.003082666, 160: 0.000770964, 320: 0.000192760}
    ctrl = [r for r in results if r["topology"] == "cycle"]
    worst = max(abs(r["lambda1_norm"] - art[r["N"]]) / art[r["N"]]
                for r in ctrl)
    wr = max(abs(r["ratio_emp_over_theory"] - 1.0) for r in results)
    print(f"\nCONTROL: max rel dev of lambda1_norm vs adjudicated artifact: "
          f"{worst:.2e}")
    print(f"MASTER: max |ratio_emp/gap_theory - 1| across ALL configs: {wr:.2e}")
    print(f"torus exponent check: gap(P=8, N=64) vs 2pi^2/N prediction "
          f"(N^-1 law in node count):")
    t8 = next(r for r in results if r["config"] == "torus_8x8")
    print(f"  gap_theory = {t8['gap_theory']:.6e};  2 pi^2 / N = "
          f"{2*np.pi**2/64:.6e}")

    json.dump(dict(setup=dict(R=R, eps=EPS, T_period=T_PERIOD, N_sim=N_SIM,
                              fit=[FIT_LO, FIT_HI], orbit=orb.tolist(),
                              coupling="x_i'=(1-eps)f(x_i)+(eps/d_i)sum A_ij f(x_j)"),
                   results=results,
                   control_max_rel_dev=float(worst),
                   master_max_ratio_dev=float(wr)),
              open("gap_topology_extension.json", "w"), indent=1)
    print("saved gap_topology_extension.json")


if __name__ == "__main__":
    main()
