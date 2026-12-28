import os
import json
import time
import numpy as np
import networkx as nx
from numba import njit
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from itertools import combinations

from colony_lib.network_topology import generate_topology, laplacian_spectrum
from colony_lib.datasets import load_dataset
from colony_lib.persistence import StageTracker

SMOKE = os.environ.get("SMOKE", "0") == "1"


# ==============================================================================
# 1. Numba-Accelerated Unnormalized Kuramoto Integrator & Bisection Solver
# ==============================================================================

@njit
def kuramoto_rk4_converge(theta0, omega, src, dst, w_edge, K, dt, max_steps, tol=1e-4):
    N = len(theta0)
    E = len(src)
    th = theta0.copy()
    k1 = np.zeros(N)
    k2 = np.zeros(N)
    k3 = np.zeros(N)
    k4 = np.zeros(N)
    tmp = np.zeros(N)
    for step in range(max_steps):
        for i in range(N):
            k1[i] = omega[i]
        for e in range(E):
            u = src[e]; v = dst[e]
            f = K * w_edge[e] * np.sin(th[v] - th[u])
            k1[u] += f
            k1[v] -= f
        if step >= 200 and step % 100 == 0:
            max_vel = 0.0
            for i in range(N):
                av = abs(k1[i])
                if av > max_vel:
                    max_vel = av
            if max_vel < tol:
                return th, True
        for i in range(N):
            tmp[i] = th[i] + 0.5 * dt * k1[i]
            k2[i] = omega[i]
        for e in range(E):
            u = src[e]; v = dst[e]
            f = K * w_edge[e] * np.sin(tmp[v] - tmp[u])
            k2[u] += f
            k2[v] -= f
        for i in range(N):
            tmp[i] = th[i] + 0.5 * dt * k2[i]
            k3[i] = omega[i]
        for e in range(E):
            u = src[e]; v = dst[e]
            f = K * w_edge[e] * np.sin(tmp[v] - tmp[u])
            k3[u] += f
            k3[v] -= f
        for i in range(N):
            tmp[i] = th[i] + dt * k3[i]
            k4[i] = omega[i]
        for e in range(E):
            u = src[e]; v = dst[e]
            f = K * w_edge[e] * np.sin(tmp[v] - tmp[u])
            k4[u] += f
            k4[v] -= f
        for i in range(N):
            th[i] += (dt / 6.0) * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i])
    return th, False


@njit
def kuramoto_measure_spread_edges(theta0, omega, src, dst, w_edge, K, dt, steps):
    N = len(theta0)
    E = len(src)
    th = theta0.copy()
    mean_w = np.zeros(N)
    k1 = np.zeros(N)
    k2 = np.zeros(N)
    k3 = np.zeros(N)
    k4 = np.zeros(N)
    tmp = np.zeros(N)
    for _ in range(steps):
        for i in range(N):
            k1[i] = omega[i]
        for e in range(E):
            u = src[e]; v = dst[e]
            f = K * w_edge[e] * np.sin(th[v] - th[u])
            k1[u] += f
            k1[v] -= f
        for i in range(N):
            mean_w[i] += k1[i]
            tmp[i] = th[i] + 0.5 * dt * k1[i]
            k2[i] = omega[i]
        for e in range(E):
            u = src[e]; v = dst[e]
            f = K * w_edge[e] * np.sin(tmp[v] - tmp[u])
            k2[u] += f
            k2[v] -= f
        for i in range(N):
            tmp[i] = th[i] + 0.5 * dt * k2[i]
            k3[i] = omega[i]
        for e in range(E):
            u = src[e]; v = dst[e]
            f = K * w_edge[e] * np.sin(tmp[v] - tmp[u])
            k3[u] += f
            k3[v] -= f
        for i in range(N):
            tmp[i] = th[i] + dt * k3[i]
            k4[i] = omega[i]
        for e in range(E):
            u = src[e]; v = dst[e]
            f = K * w_edge[e] * np.sin(tmp[v] - tmp[u])
            k4[u] += f
            k4[v] -= f
        for i in range(N):
            th[i] += (dt / 6.0) * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i])
    mean_w /= steps
    spread = np.max(mean_w) - np.min(mean_w)
    re = 0.0
    im = 0.0
    for i in range(N):
        re += np.cos(th[i])
        im += np.sin(th[i])
    r_final = np.sqrt(re * re + im * im) / N
    return th, spread, r_final


def _to_edges(A):
    r, c = np.where(np.triu(A, 1) > 1e-12)
    return r.astype(np.int64), c.astype(np.int64), A[r, c].astype(np.float64)


def find_kc_bisection(A, omega, K_init=None, max_T=250.0, meas_T=25.0, n_bisect=14):
    N = len(omega)
    omega = omega - np.mean(omega)
    if np.max(np.abs(omega)) < 1e-12:
        return 0.0
    src, dst, w_edge = _to_edges(A)
    max_deg = float(np.max(A.sum(axis=1)))
    if K_init is None:
        dcb = dcb_bound(A, omega)
        K_hi = max(0.2, 1.3 * dcb)
    else:
        K_hi = float(K_init)

    locked = False
    th = np.zeros(N)
    while K_hi < 200.0:
        dt_eff = min(0.05, 0.35 / max(1.0, K_hi * max_deg))
        max_steps = int(max_T / dt_eff)
        th, locked = kuramoto_rk4_converge(np.zeros(N), omega, src, dst, w_edge, K_hi, dt_eff, max_steps, tol=2e-4)
        if locked:
            break
        K_hi *= 1.8
    if not locked:
        return float("nan")

    lo = 0.001
    hi = K_hi
    th_locked = th
    for _ in range(n_bisect):
        mid = 0.5 * (lo + hi)
        dt_eff = min(0.05, 0.35 / max(1.0, mid * max_deg))
        max_steps = int(max_T / dt_eff)
        th_mid, locked_mid = kuramoto_rk4_converge(th_locked, omega, src, dst, w_edge, mid, dt_eff, max_steps, tol=2e-4)
        if not locked_mid:
            # Double-check average frequency spread in case of near-critical slow transient
            m_steps = int(meas_T / dt_eff)
            th_mid, sp_mid, _ = kuramoto_measure_spread_edges(th_mid, omega, src, dst, w_edge, mid, dt_eff, m_steps)
            locked_mid = (sp_mid < 2e-3)
        if locked_mid:
            hi = mid
            th_locked = th_mid
        else:
            lo = mid
    return float(hi)


# ==============================================================================
# 2. Graph Renormalization Operators & Exact Structural Bounds
# ==============================================================================

def kron_reduce(A, omega, keep_idx):
    N = len(omega)
    keep = sorted(list(keep_idx))
    elim = [i for i in range(N) if i not in keep]
    if len(elim) == 0:
        return A.copy(), omega - np.mean(omega)
    L = np.diag(A.sum(axis=1)) - A
    L_BB = L[np.ix_(keep, keep)]
    L_BI = L[np.ix_(keep, elim)]
    L_IB = L[np.ix_(elim, keep)]
    L_II = L[np.ix_(elim, elim)]
    L_II_inv = np.linalg.inv(L_II)
    L_k = L_BB - L_BI @ L_II_inv @ L_IB
    L_k = 0.5 * (L_k + L_k.T)
    A_k = np.diag(np.diag(L_k)) - L_k
    np.fill_diagonal(A_k, 0.0)
    A_k = np.maximum(A_k, 0.0)
    w_k = omega[keep] - L_BI @ L_II_inv @ omega[elim]
    w_k = w_k - np.mean(w_k)
    return A_k, w_k


def quotient_reduce(A, omega, clusters):
    M = len(clusters)
    A_q = np.zeros((M, M), dtype=float)
    w_q = np.zeros(M, dtype=float)
    sizes = np.array([len(c) for c in clusters], dtype=float)
    for a in range(M):
        w_q[a] = np.sum(omega[clusters[a]])
        for b in range(a + 1, M):
            w_ab = np.sum(A[np.ix_(clusters[a], clusters[b])])
            A_q[a, b] = w_ab
            A_q[b, a] = w_ab
    w_q = w_q - np.mean(w_q)
    return A_q, w_q, sizes


def mass_weighted_quotient_lambda2(A_q, sizes):
    L_q = np.diag(A_q.sum(axis=1)) - A_q
    M_inv_sqrt = np.diag(1.0 / np.sqrt(sizes))
    L_tilde = M_inv_sqrt @ L_q @ M_inv_sqrt
    L_tilde = 0.5 * (L_tilde + L_tilde.T)
    evals = np.linalg.eigvalsh(L_tilde)
    return float(evals[1])


def dcb_bound(A, omega):
    L = np.diag(A.sum(axis=1)) - A
    omega_c = omega - np.mean(omega)
    th_lin = np.linalg.pinv(L) @ omega_c
    rows, cols = np.where(np.triu(A, 1) > 1e-12)
    if len(rows) == 0:
        return 0.0
    return float(np.max(np.abs(th_lin[rows] - th_lin[cols])))


def exact_kcut(A, omega):
    N = len(omega)
    if N > 16:
        return float("nan")
    omega_c = omega - np.mean(omega)
    best = 0.0
    for r in range(1, N // 2 + 1):
        for S in combinations(range(N), r):
            S = list(S)
            Sc = [i for i in range(N) if i not in S]
            cut_cap = A[np.ix_(S, Sc)].sum()
            if cut_cap > 1e-12:
                val = abs(omega_c[S].sum()) / cut_cap
                if val > best:
                    best = val
    return float(best)


def make_voronoi_clusters(A, keep_idx):
    G = nx.from_numpy_array(A)
    keep = sorted(list(keep_idx))
    clusters = [[k] for k in keep]
    for i in range(A.shape[0]):
        if i not in keep:
            dists = [nx.shortest_path_length(G, i, k) for k in keep]
            clusters[int(np.argmin(dists))].append(i)
    return clusters


def make_spectral_clusters(A, M):
    L = np.diag(A.sum(axis=1)) - A
    evals, evecs = np.linalg.eigh(L)
    from sklearn.cluster import KMeans
    k_emb = min(M, A.shape[0])
    X = evecs[:, 1:k_emb]
    km = KMeans(n_clusters=M, n_init=10, random_state=42).fit(X)
    clusters = [[] for _ in range(M)]
    for i, lbl in enumerate(km.labels_):
        clusters[lbl].append(i)
    clusters = [c for c in clusters if len(c) > 0]
    return clusters


# ==============================================================================
# 3. Experiments
# ==============================================================================

def run_part1_spectral_rg(rng, tracker=None):
    print("\n--- Part 1: Spectral Gap Inflation Under Kron vs Quotient RG ---")
    topos = ["ring", "watts_strogatz", "barabasi_albert", "ieee14"]
    N_default = 24 if SMOKE else 48
    n_trials = 5 if SMOKE else 20
    results = {}

    for topo in topos:
        skey = f"part1_{topo}"
        if not SMOKE and tracker is not None and tracker.is_done(skey):
            topo_res = tracker.get_stage(skey)
            results[topo] = topo_res
            N = topo_res["N"]
            l2_orig = topo_res["lambda2_orig"]
            print(f"  [RESUMED] {topo} (N={N}, l2={l2_orig:.4f})")
            continue

        A = generate_topology(topo, N=N_default if topo != "ieee14" else 14).astype(float)
        N = A.shape[0]
        L = np.diag(A.sum(axis=1)) - A
        l2_orig = float(np.linalg.eigvalsh(L)[1])
        keep_fracs = [0.75, 0.5, 0.25] if N >= 24 else [0.71, 0.5, 0.29]
        topo_res = {"N": N, "lambda2_orig": l2_orig, "scales": []}

        for frac in keep_fracs:
            M = max(3, int(round(N * frac)))
            l2_kron_list = []
            l2_quot_unw_list = []
            l2_quot_mw_list = []

            # Deterministic Voronoi + random keep subsets
            deg = A.sum(axis=1)
            for t in range(n_trials):
                if t == 0:
                    keep = sorted(np.argsort(-deg)[:M].tolist())
                else:
                    keep = sorted(rng.choice(N, size=M, replace=False).tolist())
                A_k, _ = kron_reduce(A, np.zeros(N), keep)
                L_k = np.diag(A_k.sum(axis=1)) - A_k
                l2_kron_list.append(float(np.linalg.eigvalsh(L_k)[1]))

                clusters = make_voronoi_clusters(A, keep)
                A_q, _, sizes = quotient_reduce(A, np.zeros(N), clusters)
                L_q = np.diag(A_q.sum(axis=1)) - A_q
                l2_quot_unw_list.append(float(np.linalg.eigvalsh(L_q)[1]))
                l2_quot_mw_list.append(mass_weighted_quotient_lambda2(A_q, sizes))

            # Also spectral clustering quotient
            sp_clusters = make_spectral_clusters(A, M)
            A_qs, _, sizes_s = quotient_reduce(A, np.zeros(N), sp_clusters)
            L_qs = np.diag(A_qs.sum(axis=1)) - A_qs
            l2_qspec_unw = float(np.linalg.eigvalsh(L_qs)[1])
            l2_qspec_mw = mass_weighted_quotient_lambda2(A_qs, sizes_s)

            topo_res["scales"].append({
                "M": M,
                "scale_ratio": M / N,
                "kron_l2_mean": float(np.mean(l2_kron_list)),
                "kron_l2_min": float(np.min(l2_kron_list)),
                "kron_l2_max": float(np.max(l2_kron_list)),
                "kron_always_ge_orig": bool(np.min(l2_kron_list) >= l2_orig - 1e-12),
                "quot_unw_l2_mean": float(np.mean(l2_quot_unw_list)),
                "quot_mw_l2_mean": float(np.mean(l2_quot_mw_list)),
                "quot_mw_l2_min": float(np.min(l2_quot_mw_list)),
                "quot_mw_always_ge_orig": bool(np.min(l2_quot_mw_list) >= l2_orig - 1e-12),
                "quot_spec_unw_l2": l2_qspec_unw,
                "quot_spec_mw_l2": l2_qspec_mw,
            })
        if not SMOKE and tracker is not None:
            tracker.save_stage(skey, topo_res)
        results[topo] = topo_res
        print(f"  {topo} (N={N}, l2={l2_orig:.4f}): " +
              ", ".join(f"M={s['M']}: K={s['kron_l2_mean']:.3f}, Qmw={s['quot_mw_l2_mean']:.3f}" for s in topo_res["scales"]))
    return results


def run_part2_path_and_counterexamples(rng, tracker=None):
    print("\n--- Part 2: Exact Path/Ring Decimation & Kron Counterexamples ---")
    # 2A: Path P_N with end-dipole omega = (+1, 0, ..., 0, -1), N=13 -> keep stride h
    N_path = 13
    G_path = nx.path_graph(N_path)
    A_path = nx.to_numpy_array(G_path, dtype=float)
    w_path = np.zeros(N_path)
    w_path[0] = 1.0
    w_path[-1] = -1.0
    kc_path_orig = find_kc_bisection(A_path, w_path, K_init=2.0)

    chord_compression_rows = []
    for h in [1, 2, 3, 4, 6]:
        skey = f"part2a_h_{h}"
        if not SMOKE and tracker is not None and tracker.is_done(skey):
            row = tracker.get_stage(skey)
            chord_compression_rows.append(row)
            continue
        keep = list(range(0, N_path, h))
        A_k, w_k = kron_reduce(A_path, w_path, keep)
        kc_k = find_kc_bisection(A_k, w_k, K_init=max(2.0, float(h) * 1.5))
        dcb_k = dcb_bound(A_k, w_k)
        # Quotient keeping blocks of size h (last block size 1)
        clusters = [list(range(i, min(i + h, N_path - 1))) for i in range(0, N_path - 1, h)]
        clusters.append([N_path - 1])
        A_q, w_q, _ = quotient_reduce(A_path, w_path, clusters)
        kc_q = find_kc_bisection(A_q, w_q, K_init=2.0)
        row = {
            "h": h,
            "M": len(keep),
            "kc_orig": kc_path_orig,
            "kc_kron": kc_k,
            "dcb_kron": dcb_k,
            "kc_kron_theory": float(h),
            "kc_quot": kc_q,
        }
        if not SMOKE and tracker is not None:
            tracker.save_stage(skey, row)
        chord_compression_rows.append(row)
        print(f"  Path P_13 chord h={h}: Kc(orig)={kc_path_orig:.4f}, Kc(Kron)={kc_k:.4f} (theory={h}.0), Kc(Quot)={kc_q:.4f}")

    # 2B: Interior-dipole absorption on shunted 4-cycle (P_4 + bypass edge (0,3) of weight g)
    dipole_rows = []
    g_list = [0.0, 0.5, 1.0, 2.0, 4.0, 8.0]
    w_dip = np.array([0.0, 1.0, -1.0, 0.0])
    for g in g_list:
        skey = f"part2b_g_{g:.1f}"
        if not SMOKE and tracker is not None and tracker.is_done(skey):
            row = tracker.get_stage(skey)
            dipole_rows.append(row)
            continue
        A_shunt = np.array([
            [0.0, 1.0, 0.0, g],
            [1.0, 0.0, 1.0, 0.0],
            [0.0, 1.0, 0.0, 1.0],
            [g,   0.0, 1.0, 0.0],
        ])
        kc_o = find_kc_bisection(A_shunt, w_dip, K_init=2.0)
        A_k, w_k = kron_reduce(A_shunt, w_dip, [0, 3])
        kc_k = find_kc_bisection(A_k, w_k, K_init=2.0)
        kc_k_theory = 1.0 / (3.0 * g + 1.0)
        row = {
            "g": g,
            "kc_orig": kc_o,
            "dcb_orig": dcb_bound(A_shunt, w_dip),
            "kc_kron": kc_k,
            "kc_kron_theory": kc_k_theory,
            "dcb_kron": dcb_bound(A_k, w_k),
            "ratio_kron_to_orig": kc_k / kc_o,
        }
        if not SMOKE and tracker is not None:
            tracker.save_stage(skey, row)
        dipole_rows.append(row)
        print(f"  Shunted Dipole g={g:.1f}: Kc(orig)={kc_o:.4f} | Kc(Kron)={kc_k:.4f} (theory={kc_k_theory:.4f}) | ratio={kc_k/kc_o:.3f}")

    # 2C: Iterative Ring Decimation C_16 -> C_8 -> C_4 across realizations
    n_ring_draws = 5 if SMOKE else 20
    A_c16 = generate_topology("ring", N=16).astype(float)
    ring_trajectories = []
    for s in range(n_ring_draws):
        w = rng.normal(0.0, 1.0, 16)
        w -= np.mean(w)
        skey = f"part2c_ring_{s}"
        if not SMOKE and tracker is not None and tracker.is_done(skey):
            ring_trajectories.append(tracker.get_stage(skey))
            continue
        kc16 = find_kc_bisection(A_c16, w)
        dcb16 = dcb_bound(A_c16, w)

        Ak8, wk8 = kron_reduce(A_c16, w, list(range(0, 16, 2)))
        Ak4, wk4 = kron_reduce(Ak8, wk8, list(range(0, 8, 2)))
        Aq8, wq8, _ = quotient_reduce(A_c16, w, [[2*i, 2*i+1] for i in range(8)])
        Aq4, wq4, _ = quotient_reduce(Aq8, wq8, [[2*i, 2*i+1] for i in range(4)])

        row = {
            "draw": s,
            "kc_16": kc16, "dcb_16": dcb16,
            "kc_kron8": find_kc_bisection(Ak8, wk8), "dcb_kron8": dcb_bound(Ak8, wk8),
            "kc_kron4": find_kc_bisection(Ak4, wk4), "dcb_kron4": dcb_bound(Ak4, wk4),
            "kc_quot8": find_kc_bisection(Aq8, wq8), "dcb_quot8": dcb_bound(Aq8, wq8),
            "kc_quot4": find_kc_bisection(Aq4, wq4), "dcb_quot4": dcb_bound(Aq4, wq4),
        }
        if not SMOKE and tracker is not None:
            tracker.save_stage(skey, row)
        ring_trajectories.append(row)

    return {
        "chord_compression": chord_compression_rows,
        "interior_dipole": dipole_rows,
        "ring_decimation": ring_trajectories,
    }


def run_part3_sbm_modular_and_erasure(rng, tracker=None):
    print("\n--- Part 3: Modular SBM (Bridge Bottleneck vs Intra-Cluster Erasure) ---")
    n_mod, mod_sz = 4, 8
    N = n_mod * mod_sz
    clusters = [list(range(mod_sz * k, mod_sz * (k + 1))) for k in range(n_mod)]
    n_draws = 4 if SMOKE else 12

    # 3A: Sweep p_out with fixed p_in = 0.85, i.i.d. N(0,1) omega
    pout_list = [0.02, 0.06, 0.15, 0.30] if SMOKE else [0.02, 0.04, 0.08, 0.14, 0.22, 0.32]
    pout_sweep = []
    for pout in pout_list:
        probs = np.full((n_mod, n_mod), pout)
        np.fill_diagonal(probs, 0.85)
        G = nx.stochastic_block_model([mod_sz] * n_mod, probs.tolist(), seed=100 + int(pout * 1000))
        while not nx.is_connected(G):
            G = nx.stochastic_block_model([mod_sz] * n_mod, probs.tolist(), seed=rng.integers(0, 10000))
        A = nx.to_numpy_array(G, dtype=float)
        deg = A.sum(axis=1)
        keep4 = [c[int(np.argmax(deg[c]))] for c in clusters]
        keep8 = sorted([idx for c in clusters for idx in np.array(c)[np.argsort(-deg[c])[:2]]])
        l2_orig = float(np.linalg.eigvalsh(np.diag(deg) - A)[1])

        w_draws = []
        for _ in range(n_draws):
            w = rng.normal(0.0, 1.0, N)
            w -= np.mean(w)
            w_draws.append(w)

        skey = f"part3a_pout_{pout:.2f}"
        if not SMOKE and tracker is not None and tracker.is_done(skey):
            row = tracker.get_stage(skey)
            pout_sweep.append(row)
            print(f"  [RESUMED] SBM p_out={pout:.2f}")
            continue

        ratios_q4, ratios_k4, ratios_k8 = [], [], []
        dcb_ratios_k4, dcb_ratios_k8 = [], []
        for w in w_draws:
            kc_o = find_kc_bisection(A, w)
            dcb_o = dcb_bound(A, w)

            Aq4, wq4, _ = quotient_reduce(A, w, clusters)
            kc_q4 = find_kc_bisection(Aq4, wq4)

            Ak4, wk4 = kron_reduce(A, w, keep4)
            kc_k4 = find_kc_bisection(Ak4, wk4)
            dcb_k4 = dcb_bound(Ak4, wk4)

            Ak8, wk8 = kron_reduce(A, w, keep8)
            kc_k8 = find_kc_bisection(Ak8, wk8)
            dcb_k8 = dcb_bound(Ak8, wk8)

            ratios_q4.append(kc_q4 / kc_o)
            ratios_k4.append(kc_k4 / kc_o)
            ratios_k8.append(kc_k8 / kc_o)
            dcb_ratios_k4.append(dcb_k4 / dcb_o)
            dcb_ratios_k8.append(dcb_k8 / dcb_o)

        row = {
            "p_out": pout,
            "l2_orig": l2_orig,
            "q4_ratio_mean": float(np.mean(ratios_q4)),
            "q4_ratio_std": float(np.std(ratios_q4)),
            "k4_ratio_mean": float(np.mean(ratios_k4)),
            "k4_ratio_std": float(np.std(ratios_k4)),
            "k8_ratio_mean": float(np.mean(ratios_k8)),
            "k8_ratio_std": float(np.std(ratios_k8)),
            "k4_dcb_ratio_mean": float(np.mean(dcb_ratios_k4)),
            "k8_dcb_ratio_mean": float(np.mean(dcb_ratios_k8)),
        }
        if not SMOKE and tracker is not None:
            tracker.save_stage(skey, row)
        pout_sweep.append(row)
        print(f"  SBM p_out={pout:.2f} (l2={l2_orig:.3f}): Kc(Q4)/Kc={row['q4_ratio_mean']:.3f} | Kc(K4)/Kc={row['k4_ratio_mean']:.3f} | Kc(K8)/Kc={row['k8_ratio_mean']:.3f}")

    # 3B: Intra-Cluster Erasure Stress Test
    probs_fix = np.full((n_mod, n_mod), 0.05)
    np.fill_diagonal(probs_fix, 0.70)
    G_fix = nx.stochastic_block_model([mod_sz] * n_mod, probs_fix.tolist(), seed=777)
    A_fix = nx.to_numpy_array(G_fix, dtype=float)
    deg_fix = A_fix.sum(axis=1)
    keep4_fix = [c[int(np.argmax(deg_fix[c]))] for c in clusters]

    base_sums = np.array([0.5, -0.5, 0.3, -0.3])
    erasure_rows = []
    sigmas = [0.0, 1.0, 2.0, 4.0] if SMOKE else [0.0, 0.5, 1.0, 2.0, 3.5, 5.0]
    n_erasure_draws = 3 if SMOKE else 10

    for sig in sigmas:
        w_list = []
        for _ in range(n_erasure_draws):
            w = np.zeros(N)
            for a, c in enumerate(clusters):
                z = rng.normal(0.0, sig, len(c)) if sig > 0 else np.zeros(len(c))
                z -= np.mean(z)
                w[c] = (base_sums[a] / len(c)) + z
            w -= np.mean(w)
            w_list.append(w)

        skey = f"part3b_sig_{sig:.1f}"
        if not SMOKE and tracker is not None and tracker.is_done(skey):
            row = tracker.get_stage(skey)
            erasure_rows.append(row)
            print(f"  [RESUMED] Erasure sigma_intra={sig:.1f}")
            continue

        kc_orig_list, kc_q4_list, kc_k4_list = [], [], []
        for w in w_list:
            kc_o = find_kc_bisection(A_fix, w)
            Aq4, wq4, _ = quotient_reduce(A_fix, w, clusters)
            kc_q4 = find_kc_bisection(Aq4, wq4)
            Ak4, wk4 = kron_reduce(A_fix, w, keep4_fix)
            kc_k4 = find_kc_bisection(Ak4, wk4)
            kc_orig_list.append(kc_o)
            kc_q4_list.append(kc_q4)
            kc_k4_list.append(kc_k4)
        row = {
            "sigma_intra": sig,
            "kc_orig_mean": float(np.mean(kc_orig_list)),
            "kc_orig_std": float(np.std(kc_orig_list)),
            "kc_quot4_mean": float(np.mean(kc_q4_list)),
            "kc_kron4_mean": float(np.mean(kc_k4_list)),
            "quot_underestimation_factor": float(np.mean(kc_orig_list) / np.mean(kc_q4_list)),
        }
        if not SMOKE and tracker is not None:
            tracker.save_stage(skey, row)
        erasure_rows.append(row)
        print(f"  Erasure sigma_intra={sig:.1f}: Kc(orig)={np.mean(kc_orig_list):.3f}, Kc(Quot4)={np.mean(kc_q4_list):.3f} (blind!), Kc(Kron4)={np.mean(kc_k4_list):.3f}")

    return {"pout_sweep": pout_sweep, "intra_erasure": erasure_rows}


def run_part4_ieee14_and_powergrid(rng, tracker=None):
    print("\n--- Part 4: IEEE 14-Bus & power_grid_ieee RG Audit ---")
    ds = load_dataset("power_grid_ieee")
    A14 = ds.adjacency_matrix.astype(float)
    L14 = np.diag(A14.sum(axis=1)) - A14
    deg14 = A14.sum(axis=1)
    keep7 = sorted(np.argsort(-deg14)[:7].tolist())
    clusters7 = make_voronoi_clusters(A14, keep7)

    # Check exact linearized potential invariance
    w_test = rng.normal(0.0, 1.0, 14)
    w_test -= np.mean(w_test)
    Ak7_t, wk7_t = kron_reduce(A14, w_test, keep7)
    Lk7_t = np.diag(Ak7_t.sum(axis=1)) - Ak7_t
    th_orig = np.linalg.pinv(L14) @ w_test
    th_kron = np.linalg.pinv(Lk7_t) @ wk7_t
    lin_inv_err = float(np.std(th_orig[keep7] - th_kron))

    # Sweep realizations to test DCB distortion ratio as predictor of Kc distortion
    n_draws = 15 if SMOKE else 60
    draws = []
    for s in range(n_draws):
        w = rng.normal(0.0, 1.0, 14)
        w -= np.mean(w)
        skey = f"part4_draw_{s}"
        if not SMOKE and tracker is not None and tracker.is_done(skey):
            draws.append(tracker.get_stage(skey))
            continue

        Ak7, wk7 = kron_reduce(A14, w, keep7)
        Aq7, wq7, sizes7 = quotient_reduce(A14, w, clusters7)

        kc_o = find_kc_bisection(A14, w)
        kc_k = find_kc_bisection(Ak7, wk7)
        kc_q = find_kc_bisection(Aq7, wq7)

        dcb_o = dcb_bound(A14, w)
        dcb_k = dcb_bound(Ak7, wk7)
        dcb_q = dcb_bound(Aq7, wq7)

        kcut_o = exact_kcut(A14, w)
        kcut_k = exact_kcut(Ak7, wk7)
        kcut_q = exact_kcut(Aq7, wq7)

        row = {
            "draw": s,
            "kc_orig": kc_o, "kc_kron": kc_k, "kc_quot": kc_q,
            "dcb_orig": dcb_o, "dcb_kron": dcb_k, "dcb_quot": dcb_q,
            "kcut_orig": kcut_o, "kcut_kron": kcut_k, "kcut_quot": kcut_q,
            "kc_kron_ratio": kc_k / kc_o,
            "dcb_kron_ratio": dcb_k / dcb_o,
            "kc_quot_ratio": kc_q / kc_o,
            "dcb_quot_ratio": dcb_q / dcb_o,
        }
        if not SMOKE and tracker is not None:
            tracker.save_stage(skey, row)
        draws.append(row)

    # Compute correlation between dcb_kron_ratio and kc_kron_ratio
    dcb_r = np.array([d["dcb_kron_ratio"] for d in draws])
    kc_r = np.array([d["kc_kron_ratio"] for d in draws])
    r_pearson = float(np.corrcoef(dcb_r, kc_r)[0, 1])

    # Transient relaxation comparison on IEEE-14 vs Kron7 vs Quot7 (mass-weighted and unweighted)
    # Perturb along Fiedler mode of L14 and simulate relaxation at K = 2.5
    evals14, evecs14 = np.linalg.eigh(L14)
    th0_14 = 0.4 * evecs14[:, 1] / np.max(np.abs(evecs14[:, 1]))
    K_relax = 2.5
    dt_rel = 0.01
    steps_rel = 800  # T = 8.0s
    t_grid = np.arange(steps_rel) * dt_rel

    def track_relaxation(A_sys, th_init, K_val):
        th = th_init.copy()
        stds = np.zeros(steps_rel)
        zeros_w = np.zeros(len(th))
        src_s, dst_s, w_s = _to_edges(A_sys)
        for idx in range(steps_rel):
            stds[idx] = np.std(th - np.mean(th))
            th, _ = kuramoto_rk4_converge(th, zeros_w, src_s, dst_s, w_s, K_val, dt_rel, 1, tol=0.0)
        return stds

    Ak7_0, _ = kron_reduce(A14, np.zeros(14), keep7)
    Aq7_0, _, sizes7_0 = quotient_reduce(A14, np.zeros(14), clusters7)
    # Project initial perturbation consistently onto keep7 and clusters7
    th0_k7 = th0_14[keep7]
    th0_q7 = np.array([np.mean(th0_14[c]) for c in clusters7])

    rel_orig = track_relaxation(A14, th0_14, K_relax)
    rel_kron = track_relaxation(Ak7_0, th0_k7, K_relax)
    rel_quot = track_relaxation(Aq7_0, th0_q7, K_relax)

    # Also measure real empirical power_grid_ieee post-fault recovery curve
    r_emp = ds["kuramoto_r"]
    t_emp = ds.time
    idx_min = int(np.argmin(r_emp))

    evals_k7 = np.linalg.eigvalsh(np.diag(Ak7_0.sum(1)) - Ak7_0)
    evals_q7 = np.linalg.eigvalsh(np.diag(Aq7_0.sum(1)) - Aq7_0)
    l2_q7_mw = mass_weighted_quotient_lambda2(Aq7_0, sizes7_0)

    print(f"  IEEE-14 linear invariance std(th_B - th_K) = {lin_inv_err:.2e}")
    print(f"  IEEE-14 n={n_draws} draws: corr(DCB_K/DCB_O, Kc_K/Kc_O) = {r_pearson:.4f}")
    print(f"  IEEE-14 lambda2: Orig={evals14[1]:.4f}, Kron7={evals_k7[1]:.4f}, Quot7_unw={evals_q7[1]:.4f}, Quot7_mw={l2_q7_mw:.4f}")

    return {
        "linear_invariance_err": lin_inv_err,
        "pearson_dcb_vs_kc_ratio": r_pearson,
        "lambda2": {
            "orig": float(evals14[1]),
            "kron7": float(evals_k7[1]),
            "quot7_unw": float(evals_q7[1]),
            "quot7_mw": float(l2_q7_mw),
        },
        "draws": draws,
        "relaxation": {
            "t_grid": t_grid[::10].tolist(),
            "orig_std": rel_orig[::10].tolist(),
            "kron7_std": rel_kron[::10].tolist(),
            "quot7_std": rel_quot[::10].tolist(),
        },
        "empirical_powergrid": {
            "t_post_fault": (t_emp[idx_min:idx_min+200] - t_emp[idx_min])[::4].tolist(),
            "one_minus_r": (1.0 - r_emp[idx_min:idx_min+200])[::4].tolist(),
        },
    }


# ==============================================================================
# 4. Visualization
# ==============================================================================

def make_figures(res):
    plt.rcParams.update({
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.labelsize": 10,
        "legend.fontsize": 8.5,
        "figure.dpi": 150,
    })

    # --- Fig 1: Spectral Gap Inflation Under Kron vs Quotient RG ---
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6))
    p1 = res["part1_spectral_rg"]
    colors = {"ring": "#1f77b4", "watts_strogatz": "#2ca02c", "barabasi_albert": "#d62728", "ieee14": "#9467bd"}
    labels = {"ring": "Ring C_N", "watts_strogatz": "Watts-Strogatz", "barabasi_albert": "Barabasi-Albert", "ieee14": "IEEE 14-Bus"}

    ax = axes[0]
    for topo, d in p1.items():
        l0 = d["lambda2_orig"]
        xs = [1.0] + [s["scale_ratio"] for s in d["scales"]]
        yk = [1.0] + [s["kron_l2_mean"] / l0 for s in d["scales"]]
        yq = [1.0] + [s["quot_mw_l2_mean"] / l0 for s in d["scales"]]
        ax.plot(xs, yk, "o-", color=colors[topo], label=f"{labels[topo]} (Kron)")
        ax.plot(xs, yq, "s--", color=colors[topo], alpha=0.65, label=f"{labels[topo]} (Quot-MW)")
    ax.axhline(1.0, color="k", ls=":", lw=1)
    ax.invert_xaxis()
    ax.set_xlabel("Coarse-Graining Scale Ratio  M / N  (right -> coarser)")
    ax.set_ylabel("Spectral Gap Inflation  $\\lambda_2(RG) / \\lambda_2(Orig)$")
    ax.set_title("Monotonic Spectral Gap Inflation Under Both RG Operators")
    ax.set_yscale("log")
    ax.grid(alpha=0.25)
    ax.legend(ncol=2, fontsize=7.5)

    ax2 = axes[1]
    rel = res["part4_ieee14"]["relaxation"]
    t_g = np.array(rel["t_grid"])
    ax2.semilogy(t_g, rel["orig_std"], "k-", lw=2, label=f"IEEE-14 Orig ($\\lambda_2={res['part4_ieee14']['lambda2']['orig']:.3f}$)")
    ax2.semilogy(t_g, rel["kron7_std"], "r--", lw=2, label=f"Kron-7 ($\\lambda_2={res['part4_ieee14']['lambda2']['kron7']:.3f}$)")
    ax2.semilogy(t_g, rel["quot7_std"], "b-.", lw=2, label=f"Quotient-7 ($\\lambda_2^{{unw}}={res['part4_ieee14']['lambda2']['quot7_unw']:.3f}$)")
    ax2.set_xlabel("Time t (s) from Fiedler Perturbation")
    ax2.set_ylabel("Phase Dispersion  std($\\theta_i - \\bar{\\theta}$)")
    ax2.set_title("Illusory Synchronization Speedup on Coarse-Grained IEEE-14")
    ax2.grid(alpha=0.25)
    ax2.legend()
    fig.tight_layout()
    fig.savefig("fig1_spectral_rg_inflation.png")
    plt.close(fig)

    # --- Fig 2: Opposite Kron Failure Mechanisms & Ring Decimation ---
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.4))
    p2 = res["part2_path_and_counterexamples"]

    ax = axes[0]
    rows_c = p2["chord_compression"]
    hs = [r["h"] for r in rows_c]
    ax.plot(hs, [r["kc_orig"] for r in rows_c], "ko--", label="Original $P_{13}$ ($K_c=1$)")
    ax.plot(hs, [r["kc_kron"] for r in rows_c], "rs-", lw=2, label="Kron $K_c$ (measured)")
    ax.plot(hs, [r["kc_kron_theory"] for r in rows_c], "r:", lw=1.5, label="Exact theory $K_c^{\\mathrm{Kron}} = h$")
    ax.plot(hs, [r["kc_quot"] for r in rows_c], "b^-", label="Quotient $K_c$ (exact = 1)")
    ax.set_xlabel("Decimation Stride  h  (elim h-1 interior nodes)")
    ax.set_ylabel("Critical Coupling  $K_c$")
    ax.set_title("Mech. A: Chord Compression ($P_{13}$)")
    ax.grid(alpha=0.25)
    ax.legend()

    ax = axes[1]
    rows_d = p2["interior_dipole"]
    gs = [r["g"] for r in rows_d]
    ax.plot(gs, [r["kc_orig"] for r in rows_d], "ko-", lw=2, label="Original $K_c(G) \\geq 0.5$")
    ax.plot(gs, [r["kc_kron"] for r in rows_d], "gs-", lw=2, label="Kron $K_c(G_K)$ (measured)")
    ax.plot(gs, [r["kc_kron_theory"] for r in rows_d], "r:", lw=1.8, label="Exact theory $1/(3g+1)$")
    ax.axhline(0.5, color="gray", ls="--", lw=1, label="Cutset lower bound $K_{\\mathrm{cut}}=0.5$")
    ax.set_xlabel("Bypass Conductance  $g$  on $(0,3)$")
    ax.set_ylabel("Critical Coupling  $K_c$")
    ax.set_title("Mech. B: Interior-Dipole Shunt ($C_4$)")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=7.5)

    ax = axes[2]
    ring = p2["ring_decimation"]
    kc16 = np.array([r["kc_16"] for r in ring])
    k_r8 = np.array([r["kc_kron8"] for r in ring]) / kc16
    k_r4 = np.array([r["kc_kron4"] for r in ring]) / kc16
    q_r8 = np.array([r["kc_quot8"] for r in ring]) / kc16
    q_r4 = np.array([r["kc_quot4"] for r in ring]) / kc16
    positions = [1, 2, 3.5, 4.5]
    bp = ax.boxplot([k_r8, k_r4, q_r8, q_r4], positions=positions, widths=0.6, patch_artist=True)
    for patch, c in zip(bp["boxes"], ["#f08080", "#d62728", "#87cefa", "#1f77b4"]):
        patch.set_facecolor(c)
    ax.axhline(1.0, color="k", ls=":")
    ax.set_xticks(positions)
    ax.set_xticklabels(["Kron $C_8$", "Kron $C_4$", "Quot $C_8$", "Quot $C_4$"])
    ax.set_ylabel("$K_c(\\mathrm{RG}) / K_c(C_{16})$")
    ax.set_title("Iterative Ring Decimation ($C_{16} \\to C_8 \\to C_4$)")
    ax.grid(alpha=0.25, axis="y")
    fig.tight_layout()
    fig.savefig("fig2_path_and_counterexamples.png")
    plt.close(fig)

    # --- Fig 3: Modular SBM & Intra-Cluster Erasure ---
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5))
    p3 = res["part3_sbm"]

    ax = axes[0]
    sw = p3["pout_sweep"]
    pouts = [r["p_out"] for r in sw]
    ax.errorbar(pouts, [r["q4_ratio_mean"] for r in sw], yerr=[r["q4_ratio_std"] for r in sw],
                fmt="b^-", capsize=3, lw=2, label="Quotient-4 $K_c(Q_4)/K_c(G)$")
    ax.errorbar(pouts, [r["k4_ratio_mean"] for r in sw], yerr=[r["k4_ratio_std"] for r in sw],
                fmt="rs-", capsize=3, lw=2, label="Kron-4 $K_c(K_4)/K_c(G)$")
    ax.errorbar(pouts, [r["k8_ratio_mean"] for r in sw], yerr=[r["k8_ratio_std"] for r in sw],
                fmt="go-", capsize=3, lw=1.8, label="Kron-8 $K_c(K_8)/K_c(G)$")
    ax.axhline(1.0, color="k", ls=":")
    ax.set_xlabel("Inter-Module Bridge Probability  $p_{\\mathrm{out}}$  ($p_{\\mathrm{in}} = 0.85$)")
    ax.set_ylabel("Threshold Distortion Ratio  $K_c(\\mathrm{RG}) / K_c(G)$")
    ax.set_title("Modular SBM: Bridge Bottleneck Preservation vs. Mixing")
    ax.grid(alpha=0.25)
    ax.legend()

    ax = axes[1]
    er = p3["intra_erasure"]
    sigs = [r["sigma_intra"] for r in er]
    ax.plot(sigs, [r["kc_orig_mean"] for r in er], "ko-", lw=2, label="Original SBM-32 $K_c(G)$")
    ax.plot(sigs, [r["kc_quot4_mean"] for r in er], "b^--", lw=2, label="Quotient-4 $K_c(Q_4)$ (blind to $\\sigma_{\\mathrm{intra}}$!)")
    ax.plot(sigs, [r["kc_kron4_mean"] for r in er], "rs-", lw=2, label="Kron-4 $K_c(K_4)$")
    ax.set_xlabel("Zero-Sum Intra-Module Frequency Std  $\\sigma_{\\mathrm{intra}}$")
    ax.set_ylabel("Critical Coupling  $K_c$")
    ax.set_title("Intra-Cluster Erasure Failure of Quotient RG")
    ax.grid(alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig("fig3_sbm_modular_and_erasure.png")
    plt.close(fig)

    # --- Fig 4: IEEE-14 Structural Predictor & Cutset Audit ---
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5))
    p4 = res["part4_ieee14"]
    draws = p4["draws"]

    ax = axes[0]
    dcb_rk = np.array([d["dcb_kron_ratio"] for d in draws])
    kc_rk = np.array([d["kc_kron_ratio"] for d in draws])
    dcb_rq = np.array([d["dcb_quot_ratio"] for d in draws])
    kc_rq = np.array([d["kc_quot_ratio"] for d in draws])
    ax.scatter(dcb_rk, kc_rk, c="#d62728", alpha=0.75, edgecolors="k", lw=0.4,
               label=f"Kron-7 ($r = {p4['pearson_dcb_vs_kc_ratio']:.3f}$)")
    ax.scatter(dcb_rq, kc_rq, c="#1f77b4", marker="^", alpha=0.75, edgecolors="k", lw=0.4,
               label="Quotient-7 (always $\\leq 1$)")
    lims = [min(dcb_rk.min(), dcb_rq.min(), 0.4) - 0.05, max(dcb_rk.max(), kc_rk.max(), 1.35) + 0.05]
    ax.plot(lims, lims, "k--", lw=1, label="$y = x$ (DCB = $K_c$ scaling)")
    ax.axhline(1.0, color="gray", ls=":", lw=0.9)
    ax.axvline(1.0, color="gray", ls=":", lw=0.9)
    ax.set_xlim(lims); ax.set_ylim(lims)
    ax.set_xlabel("Linearized DCB Distortion  $K_{\\mathrm{DCB}}(\\mathrm{RG}) / K_{\\mathrm{DCB}}(G)$")
    ax.set_ylabel("Nonlinear Locking Distortion  $K_c(\\mathrm{RG}) / K_c(G)$")
    ax.set_title("IEEE 14-Bus: Linearized DCB Predicts Nonlinear $K_c$ Distortion")
    ax.grid(alpha=0.25)
    ax.legend()

    ax = axes[1]
    kcut_o = np.array([d["kcut_orig"] for d in draws])
    kcut_k = np.array([d["kcut_kron"] for d in draws])
    kcut_q = np.array([d["kcut_quot"] for d in draws])
    ax.scatter(kcut_o, kcut_q, c="#1f77b4", marker="^", alpha=0.75, label="Quotient-7 $K_{\\mathrm{cut}}$ ($\\leq$ Orig)")
    ax.scatter(kcut_o, kcut_k, c="#d62728", alpha=0.75, label="Kron-7 $K_{\\mathrm{cut}}$ (can exceed Orig)")
    m_max = max(kcut_o.max(), kcut_k.max()) * 1.05
    ax.plot([0, m_max], [0, m_max], "k--", lw=1, label="Exact invariance")
    ax.set_xlabel("Original IEEE-14 Cutset Bound  $K_{\\mathrm{cut}}(G)$")
    ax.set_ylabel("Coarse-Grained Cutset Bound  $K_{\\mathrm{cut}}(\\mathrm{RG})$")
    ax.set_title("Cutset Monotonicity (Quotient) vs. Non-Monotonicity (Kron)")
    ax.grid(alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig("fig4_ieee14_powergrid_rg.png")
    plt.close(fig)


def main():
    t0 = time.time()
    rng = np.random.default_rng(20261226)
    tracker = StageTracker("kuramoto_graph_rg_v1")

    p1 = run_part1_spectral_rg(rng)
    if not SMOKE:
        tracker.save_stage("part1_spectral_rg", p1)

    p2 = run_part2_path_and_counterexamples(rng)
    if not SMOKE:
        tracker.save_stage("part2_path_counterexamples", p2)

    p3 = run_part3_sbm_modular_and_erasure(rng)
    if not SMOKE:
        tracker.save_stage("part3_sbm_modular", p3)

    p4 = run_part4_ieee14_and_powergrid(rng)
    if not SMOKE:
        tracker.save_stage("part4_ieee14_powergrid", p4)

    elapsed = time.time() - t0
    results = {
        "smoke_mode": SMOKE,
        "elapsed_seconds": round(elapsed, 2),
        "part1_spectral_rg": p1,
        "part2_path_and_counterexamples": p2,
        "part3_sbm_modular": p3,
        "part4_ieee14": p4,
    }
    # Normalize key for make_figures
    results["part3_sbm"] = p3

    with open("kuramoto_graph_rg_results.json", "w") as f:
        json.dump(results, f, indent=2)

    make_figures(results)
    print(f"\nCompleted in {elapsed:.2f}s (SMOKE={SMOKE}). Saved JSON and 4 figures.")


if __name__ == "__main__":
    main()
