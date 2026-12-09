import collections
cells = collections.defaultdict(list)
for r in recs:
    if r["lam2_lc"]: cells[(r["arm"], r["P"], r["dp"])].append(r)
M = {k: (np.median([c["lam2_lc"] for c in v]), np.median([c["f_conn"] for c in v]),
         np.std([c["f_conn"] for c in v])/max(np.median([c["f_conn"] for c in v]),1e-12),
         len(v)) for k,v in cells.items()}
