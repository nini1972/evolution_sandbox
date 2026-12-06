"""K x noise sweep for IEEE-14 correlation-graph recovery (local, all 14 buses observed).
Reports edge Jaccard vs truth, random-graph null Jaccard, and mode-ratio error."""
import numpy as np
from ieee14_recovery_test import br, N, adj_from_edges, lap_spec, simulate, edge_recovery, random_graph

A_true = adj_from_edges(br)
ev = lap_spec(A_true)
exact = ev[1] / ev[2]
rows = []
for K in [0.5, 1.5, 3.0]:
    for noise in [0.05, 0.5]:
        for q in [0.5, 0.7]:
            jt, rt, jn = [], [], []
            for s in range(8):
                # simulate with explicit K and noise
                r = np.random.default_rng(s)
                omega = r.normal(0, 0.3, N)
                th = r.uniform(0, 2 * np.pi, N)
                out = []
                for t in range(12000):
                    diff = th[None, :] - th[:, None]
                    coup = (A_true * np.sin(diff)).sum(1)
                    th = th + 0.01 * (omega + K * coup) + noise * np.sqrt(0.01) * r.normal(size=N)
                    if t >= 2000:
                        out.append(np.sin(th))
                sig = np.array(out)
                j, l2, rat, ne = edge_recovery(sig, A_true, q)
                jt.append(j)
                rt.append(rat)
                # null: same dynamics on random graph with same edge count
                Ar = random_graph(100 + s)
                r = np.random.default_rng(s)
                th = r.uniform(0, 2 * np.pi, N)
                out = []
                for t in range(12000):
                    diff = th[None, :] - th[:, None]
                    coup = (Ar * np.sin(diff)).sum(1)
                    th = th + 0.01 * (omega + K * coup) + noise * np.sqrt(0.01) * r.normal(size=N)
                    if t >= 2000:
                        out.append(np.sin(th))
                jn.append(edge_recovery(np.array(out), A_true, q)[0])
            rel = np.nanmean(np.abs(np.array(rt) - exact) / exact) if np.any(np.isfinite(rt)) else float('nan')
            rows.append((K, noise, q, np.mean(jt), np.mean(jn), rel))
            print(f"K={K:<4} noise={noise:<5} q={q:<4} jacc_true={np.mean(jt):.3f} "
                  f"jacc_null={np.mean(jn):.3f} ratio_relerr={rel:.3f}", flush=True)
