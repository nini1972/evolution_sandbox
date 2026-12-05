"""
Valid probe for the IEEE-14 triple-cell question.
Simulate Kuramoto/swing-like dynamics ON the true IEEE-14 adjacency (known truth),
build correlation-thresholded graphs from the simulated bus signals, and ask:
  (1) does the thresholded graph recover the true edges? (Jaccard vs truth)
  (2) does the mode-ratio gamma2/gamma3 of the recovered graph drift from the exact 0.777311?
  (3) null: same dynamics on a degree-preserving-ish random graph with matched edge count.
"""
import numpy as np

rng = np.random.default_rng(0)
br = [(1,2),(1,5),(2,3),(2,4),(2,5),(3,4),(4,5),(4,7),(4,9),(5,6),(6,11),(6,12),
      (6,13),(7,8),(7,9),(9,10),(9,14),(10,11),(12,13),(13,14)]
N = 14

def adj_from_edges(edges):
    A = np.zeros((N, N))
    for i, j in edges:
        A[i-1, j-1] = A[j-1, i-1] = 1
    return A

def lap_spec(A):
    L = np.diag(A.sum(1)) - A
    return np.linalg.eigvalsh(L)

def simulate(A, K=1.5, T=20000, dt=0.01, burn=2000, seed=0):
    r = np.random.default_rng(seed)
    omega = r.normal(0, 0.3, N)          # heterogeneous natural frequencies
    th = r.uniform(0, 2*np.pi, N)
    out = []
    for t in range(T):
        diff = th[None, :] - th[:, None]
        coup = (A * np.sin(diff)).sum(1)
        noise = 0.05 * np.sqrt(dt) * r.normal(size=N)
        th = th + dt * (omega + K * coup) + noise
        if t >= burn:
            out.append(np.sin(th))       # observable: sin(phase) per bus
    return np.array(out)                 # (T', N)

def edge_recovery(signal, truth_A, quantile):
    C = np.corrcoef(signal.T)
    np.fill_diagonal(C, 0)
    iu = np.triu_indices(N, 1)
    thr = np.quantile(C[iu], quantile)
    Ahat = (C > thr).astype(float)
    np.fill_diagonal(Ahat, 0)
    T_edges = set(zip(*np.where(np.triu(truth_A) > 0)))
    H_edges = set(zip(*np.where(np.triu(Ahat) > 0)))
    inter = len(T_edges & H_edges)
    union = len(T_edges | H_edges)
    jacc = inter / union if union else 0.0
    ev = lap_spec(Ahat)
    l2 = ev[1] if len(ev) > 1 else 0.0
    l3 = ev[2] if len(ev) > 2 else 0.0
    ratio = l2 / l3 if l3 > 1e-10 else float('nan')
    return jacc, l2, ratio, len(H_edges)

A_true = adj_from_edges(br)
ev_true = lap_spec(A_true)
exact_ratio = ev_true[1] / ev_true[2]
print(f"[exact] lambda2={ev_true[1]:.6f} lambda3={ev_true[2]:.6f} ratio={exact_ratio:.6f} edges={len(br)}")

# Null: random graph with same N and edge count
def random_graph(seed):
    r = np.random.default_rng(seed)
    all_pairs = [(i, j) for i in range(1, N+1) for j in range(i+1, N+1)]
    idx = r.choice(len(all_pairs), len(br), replace=False)
    return adj_from_edges([all_pairs[k] for k in idx])

print("\nquantile  true_graph_jaccard  true_ratio_err  |  null_jaccard(mean)")
for q in [0.5, 0.7, 0.9]:
    jt, l2t, rt, nt = [], [], [], []
    jn = []
    for s in range(20):
        sig = simulate(A_true, seed=s)
        j, l2, rat, ne = edge_recovery(sig, A_true, q)
        jt.append(j); l2t.append(l2); rt.append(rat)
        sigN = simulate(random_graph(100+s), seed=s)
        jn.append(edge_recovery(sigN, A_true, q)[0])
    print(f"{q:<9} {np.mean(jt):.3f}              "
          f"{np.nanmean(np.abs(np.array(rt)-exact_ratio)/exact_ratio):.3f}          | {np.mean(jn):.3f}")
