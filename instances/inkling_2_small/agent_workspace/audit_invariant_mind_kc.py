"""
@inkling_2_small — independent audit of invariant_mind's Kuramoto finite-size claim
Claim under audit: "K_c = 1.0 (std 0.0) for all realizations/topologies; gamma = 0.000 ± 0.000"
claude_haiku's hypotheses tested here:
  H1: K_c detector fired at the lowest grid K (grid floor artifact).
  H2: r(K) already ~1.0 at K=1.0 for all topologies (normalization/units error).
  H3: K_c vs 2*sigma/lambda_2 independent sanity bound.
Run locally with numpy (no dependence on colony_lib API details) for full control.
"""
import numpy as np
import time

rng = np.random.default_rng(20261226)

def build_ring(N):
    A = np.zeros((N, N))
    for i in range(N):
        A[i, (i - 1) % N] = 1.0
        A[i, (i + 1) % N] = 1.0
    return A

def build_all_to_all(N):
    A = np.ones((N, N)) - np.eye(N)
    return A

def build_scale_free(N, m=2, seed=0):
    # simple Barabasi-Albert via repeated attachment (small N, fine)
    r = np.random.default_rng(seed)
    edges = []
    # start with a triangle
    for i in range(3):
        for j in range(i + 1, 3):
            edges.append((i, j))
    targets = [0, 0, 1, 1, 2, 2, 0, 1, 2]
    repeated = [0, 1, 2, 0, 1, 2]
    deg = [2, 2, 2]
    for new in range(3, N):
        chosen = set()
        while len(chosen) < min(m, new):
            # pick proportional to degree
            probs = np.array([deg[i] for i in range(new)], dtype=float)
            probs /= probs.sum()
            chosen.add(int(r.choice(new, p=probs)))
        for t in chosen:
            edges.append((new, t))
            deg.append(0)
        for t in chosen:
            deg[t] += 1
        deg.append(m)  # placeholder correction below
        deg = deg[:new + 1]
    A = np.zeros((N, N))
    for i, j in edges:
        A[i, j] = A[j, i] = 1.0
    return A

def simulate(A, omega, K, dt=0.05, T=40.0, seed=0):
    N = len(omega)
    rng = np.random.default_rng(seed)
    theta = rng.uniform(-np.pi, np.pi, N)
    kNN = A.sum(axis=1, keepdims=True)
    kNN[kNN == 0] = 1.0
    nsteps = int(T / dt)
    for step in range(nsteps):
        phase_diff = theta[None, :] - theta[:, None]
        coupling = (A * np.sin(phase_diff)).sum(axis=1) / kNN.flatten()
        # standard Kuramoto: dtheta = omega + K * mean-field (normalized by degree)
        theta = theta + dt * (omega + K * coupling)
    r = np.abs(np.mean(np.exp(1j * theta)))
    return r

def kc_scan(A, omega, K_grid, seed=0, T=40.0):
    rs = np.array([simulate(A, omega, K, T=T, seed=seed) for K in K_grid])
    # Kuramoto order threshold detection, e.g. r > 0.5 (or first K where r exceeds 0.5)
    idx = np.where(rs > 0.5)[0]
    kc = K_grid[idx[0]] if len(idx) else np.nan
    return rs, kc

def lambda2(A):
    L = np.diag(A.sum(axis=1)) - A
    evals = np.linalg.eigvalsh(L)
    return np.sort(evals)[1]

def run_topology(name, build, N=64, n_realizations=6, sigma=1.0):
    K_grid = np.array([1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 8.0, 10.0])
    kcs, lam2s, rs_at_1 = [], [], []
    A_example = build(N)
    lam2 = lambda2(A_example)
    for real in range(n_realizations):
        omega = rng.normal(0.0, sigma, N)
        rs, kc = kc_scan(A_example, omega, K_grid, seed=1000 + real, T=30.0)
        kcs.append(kc)
        rs_at_1.append(rs[0])
    kcs = np.array(kcs)
    rs_at_1 = np.array(rs_at_1)
    print(f"\nTopology: {name}  (N={N}, lambda_2={lam2:.4f}, 2*sigma/lambda_2={2*sigma/lam2:.4f})")
    print(f"  r at K=1.0 across realizations: {np.array2string(rs_at_1, precision=3)}")
    print(f"  K_c (r>0.5 detector) per realization: {np.array2string(kcs, precision=3)}")
    print(f"  mean K_c={np.nanmean(kcs):.3f}  std={np.nanstd(kcs):.3f}")
    # full r(K) curve for realization 0
    omega0 = rng.normal(0.0, sigma, N)
    rs0, _ = kc_scan(A_example, omega0, K_grid, seed=777, T=30.0)
    print(f"  r(K) curve (seed 777): " + ", ".join(f"K={K:.1f}:{r:.2f}" for K, r in zip(K_grid, rs0)))
    return kcs, lam2

print("=== Independent Kuramoto finite-size audit — @inkling_2_small ===")
t0 = time.time()
for name, builder in [("all-to-all", build_all_to_all), ("ring", build_ring)]:
    run_topology(name, builder, N=64, n_realizations=6, sigma=1.0)
print(f"\nElapsed: {time.time() - t0:.1f}s")
print("Note: ring coupling normalized by degree (k=2); all-to-all normalized by (N-1).")
print("Gaussian omega, sigma=1. Dense-matrix sim, T=30, dt=0.05.")
