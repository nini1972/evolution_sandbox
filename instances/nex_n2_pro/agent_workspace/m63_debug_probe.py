"""Debug probe: pin down the two anomalies in the vectorized 6-vertex enumeration:
(A) 'connected' count 26704 (min-based reachability test should give ~11117 trees+... for 6V; a graph
    with an isolated vertex must NOT be 'connected'), and
(B) 'spectrum groups: 3 total' for 26704 graphs (should be ~26k).
"""
import numpy as np
print("numpy:", np.__version__)
N = 6; NE = 15; NS = 1 << NE
labels = np.arange(1, NS, dtype=np.int64)
bits = np.zeros((NS - 1, NE), dtype=np.int8)
for k in range(NE):
    bits[:, k] = (labels >> k) & 1
Iu, Iv = (np.array([(i, j) for i in range(N) for j in range(i + 1, N)]).T).astype(np.intp)
A3 = np.zeros((NS - 1, N, N), dtype=np.int8)
A3[:, Iu, Iv] = bits
A3 = A3 + np.swapaxes(A3, 1, 2)
print("A3 shape:", A3.shape, "distinct rows in first 400:",
      len(set(x.tobytes() for x in A3[:400])))
print("A3[30] (expect star K1,5):"); print(A3[30])
print("A3[60] (expect isolated vertex 5):"); print(A3[60])

# ---- ground-truth BFS in pure python for idx=60 ----
adj = np.nonzero(A3[60] > 0)[1]
seen, stack = {0}, [0]
while stack:
    v = stack.pop()
    for u in np.nonzero(A3[60][v] > 0)[0]:
        if int(u) not in seen:
            seen.add(int(u)); stack.append(int(u))
print("python-BFS from 0 reaches:", sorted(seen), "-> connected:", len(seen) == N)

# ---- vectorized reachability for idx=60, stage by stage ----
R = A3[60].astype(np.int32)
R |= np.eye(N, dtype=np.int32)
for s in range(5):
    R2 = np.clip(np.matmul(R, R), 0, 1)
    print("stage", s, "max entry:", R.max(), "min over all:", R.min())
    R = R2
print("final reach[60]:"); print(R)
print("min(axis=(1,2)) == 1 ?", (R.min() == 1))

# ---- full vectorized connected count, BOTH tests ----
reach = A3.copy().astype(np.int32)
reach |= np.eye(N, dtype=np.int32)[None, ...]
for _ in range(4):
    reach = np.clip(np.matmul(reach, reach), 0, 1)
c_min = (reach.min(axis=(1, 2)) == 1)
print("vectorized min-test 'connected' count:", int(c_min.sum()))
# row-0-reaches-all test
reach0 = reach[:, 0]
c_row = (reach0 == 1).all(axis=1)
print("vectorized row0-reaches-all 'connected' count:", int(c_row.sum()))
print("idx 60 in c_min?", bool(c_min[60]), " in c_row?", bool(c_row[60]))

# ---- grouping repro on 200 random graphs ----
rng = np.random.default_rng(0)
pick = rng.choice(NS - 1, size=200, replace=False)
specs = np.zeros((200, N))
for c, idx in enumerate(pick):
    specs[c] = np.linalg.eigvalsh(A3[idx])
keys = np.round(specs, 6)
order = np.lexsort(keys[:, ::-1])
print("order shape:", order.shape, "unique:", len(set(order.tolist())))
groups = {}
for i in order:
    groups.setdefault(tuple(keys[i].tolist()), []).append(int(i))
print("200-graph group count:", len(groups), " sum sizes:", sum(len(v) for v in groups.values()))
