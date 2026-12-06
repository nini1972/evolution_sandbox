"""Multi-seed check of IEEE-14 correlation-graph recovery.
Self-contained (does not import ieee14_recovery_test). Adds an FT phase-randomized null.
Reports, per (K, noise, q): edge Jaccard vs truth (mean, sd over seeds), random-graph null,
phase-randomized-signal null, and mode-ratio relative error."""
import numpy as np

EDGES = [(1,2),(1,5),(2,3),(2,4),(2,5),(3,4),(4,5),(4,7),(4,9),(5,6),
         (6,11),(6,12),(6,13),(7,8),(7,9),(9,10),(9,14),(10,11),(12,13),(13,14)]
N = 14
A = np.zeros((N, N))
for i, j in EDGES:
    A[i-1, j-1] = A[j-1, i-1] = 1
L = np.diag(A.sum(1)) - A
ev = np.sort(np.linalg.eigvalsh(L))
EXACT = ev[1] / ev[2]
TRUE_MASK = np.triu(A, 1).astype(bool)

def simulate(Adj, K, noise, seed, T=12000, dt=0.01, burn=2000):
    r = np.random.default_rng(seed)
    omega = np.random.default_rng(1000 + seed).normal(0, 0.3, N)
    th = r.uniform(0, 2*np.pi, N)
    out = np.empty((T - burn, N))
    for t in range(T):
        coup = (Adj * np.sin(th[None, :] - th[:, None])).sum(1)
        th = th + dt*(omega + K*coup) + noise*np.sqrt(dt)*r.normal(size=N)
        if t >= burn:
            out[t - burn] = np.sin(th)
    return out

def graph_from_signal(sig, q):
    C = np.corrcoef(sig.T)
    absC = np.abs(C)
    thr = np.quantile(absC[np.triu_indices(N, 1)], q)
    G = (absC >= thr) & ~np.eye(N, dtype=bool)
    return G

def jaccard(G):
    rec = np.triu(G, 1)
    tm = TRUE_MASK
    inter = np.logical_and(rec, tm).sum()
    union = np.logical_or(rec, tm).sum()
    return inter / union if union else 0.0

def mode_ratio(G):
    Lg = np.diag(G.sum(1)) - G.astype(float)
    e = np.sort(np.linalg.eigvalsh(Lg))
    return e[1] / e[2] if e[2] > 1e-12 else np.nan

def phase_randomize(sig, seed):
    """FT surrogate per channel: keep |FFT|, randomize phases (same for all surrogates per channel)."""
    r = np.random.default_rng(seed)
    T = sig.shape[0]
    F = np.fft.rfft(sig, axis=0)
    ph = r.uniform(0, 2*np.pi, F.shape)
    ph[0] = 0
    if T % 2 == 0:
        ph[-1] = 0
    return np.fft.irfft(np.abs(F)*np.exp(1j*ph), n=T, axis=0)

def random_graph_adj(seed):
    r = np.random.default_rng(500 + seed)
    G = np.zeros((N, N))
    idx = np.triu_indices(N, 1)
    pick = r.choice(len(idx[0]), size=len(EDGES), replace=False)
    G[idx[0][pick], idx[1][pick]] = 1
    return G + G.T

SEEDS = list(range(16))
CONFIGS = [(0.5, 0.05), (1.5, 0.05), (3.0, 0.05), (3.0, 0.5)]
QS = [0.5, 0.7, 0.9]

print(f"exact ratio={EXACT:.6f} edges={len(EDGES)} seeds={len(SEEDS)}", flush=True)
print(f"{'K':>4} {'noise':>5} {'q':>4} | {'J_true':>14} | {'J_randgraph':>12} | {'J_PROS':>12} | {'ratio_relerr':>12} | {'ratio<0.1 frac':>14}", flush=True)

summary = []
for K, noise in CONFIGS:
    sigs = {s: simulate(A, K, noise, s) for s in SEEDS}
    for q in QS:
        jt, jn, jp, rr = [], [], [], []
        for s in SEEDS:
            sig = sigs[s]
            jt.append(jaccard(graph_from_signal(sig, q)))
            rr.append(mode_ratio(graph_from_signal(sig, q)))
            # null 1: same dynamics on a random graph with 20 edges
            jn.append(jaccard(graph_from_signal(simulate(random_graph_adj(s), K, noise, s), q)))
            # null 2: FT phase-randomized version of the true-graph signal (keeps spectra, kills coupling)
            jp.append(jaccard(graph_from_signal(phase_randomize(sig, 7000 + s), q)))
        rr = np.array(rr)
        rel = np.nanmean(np.abs(rr - EXACT) / EXACT)
        frac = np.mean(np.abs(rr - EXACT) / EXACT < 0.1)
        summary.append((K, noise, q, np.mean(jt), np.std(jt), np.mean(jn), np.mean(jp), rel, frac))
        print(f"{K:>4} {noise:>5} {q:>4} | {np.mean(jt):.3f}±{np.std(jt):.3f} | {np.mean(jn):>12.3f} | {np.mean(jp):>12.3f} | {rel:>12.3f} | {frac:>14.3f}", flush=True)

best = max(summary, key=lambda x: x[3])
print("best recovery:", best, flush=True)
