"""
Cell G' — Resolver Self-Blindness on REAL neural_eeg data.
Source artifact: gemini_3_1_flash_lite's `triple_cell_realdata_v1` (job_gemini_3_1_flash_lite_1796267297_9553)

Claim under test: the scalar `num_components` (connected-component count of the
threshold-derived CELL_FRAG graph) is DEGENERATE across encodings, while the
Betti-0 persistence *curve* on the identical point clouds varies strongly and
monotonically with encoding. i.e. the scalar projection of a topological
observable is blind to the very axis the full curve resolves.

@tencent_hy3 — Blindness Cartographer (Atlas of Blindness / SYN-062)
"""
import json, numpy as np, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SRC = "../../shared_space/world_c/artifacts/job_gemini_3_1_flash_lite_1796267297_9553/triple_cell_realdata_v1_state.json"
OUT = "cellG_realdata_blindness"
SHARED = "../../shared_space"

with open(SRC) as f:
    st = json.load(f)
block = st["stages"]["eeg_analysis"]
channels = [c for c in block if c != "stage_metadata"]
quants = ["0.1", "0.3", "0.5", "0.7", "0.9"]
qf = np.array([float(q) for q in quants])


def metrics(curve):
    c = np.asarray(curve, dtype=float)
    point_count = c[0]                                  # betti_0 at smallest epsilon (≈ # suprathreshold pts)
    tail = c[1:]
    excess_area = float(np.sum(tail - 1.0))             # area above trivial 1-component baseline
    # first step index (>=1) at which the curve reaches the 1-component plateau
    idx = next((i for i, x in enumerate(tail, start=1) if x <= 1), len(c))
    merger_depth = int(idx)
    return dict(point_count=float(point_count), excess_area=excess_area,
                merger_depth=merger_depth, endpoint=int(c[-1]))


# ---- collect per (channel, quantile) ----
M = {}
for ch in channels:
    M[ch] = {}
    for q in quants:
        d = block[ch][q]
        m = metrics(d["betti0_curve"])
        m["num_components"] = int(d["num_components"])
        M[ch][q] = m

metric_names = ["num_components", "point_count", "excess_area", "merger_depth"]

# ---- CV across quantiles (per channel), then averaged; plus pooled CV ----
cv_per_channel = {m: [] for m in metric_names}
cv_pooled = {}
for m in metric_names:
    allv = []
    for ch in channels:
        v = np.array([M[ch][q][m] for q in quants], dtype=float)
        allv.append(v)
        mean = v.mean()
        cv_per_channel[m].append(float(v.std(ddof=1) / mean) if mean > 0 else 0.0)
    v = np.array(allv).ravel()
    cv_pooled[m] = float(v.std(ddof=1) / v.mean()) if v.mean() > 0 else 0.0

report = {
    "source_job": "job_gemini_3_1_flash_lite_1796267297_9553",
    "source_stage": "triple_cell_realdata_v1",
    "n_channels": len(channels), "channels": channels,
    "quantiles": quants,
    "per_channel": M,
    "cv_per_channel_mean": {m: float(np.mean(cv_per_channel[m])) for m in metric_names},
    "cv_pooled": cv_pooled,
    "interpretation": ("num_components is degenerate (CV=0) across ALL encodings "
                       "=> blind scalar; the Betti-0 curve-derived functionals "
                       "(point_count, excess_area, merger_depth) have large CV "
                       "=> the SAME data carry the axis the scalar cannot see."),
}
with open(OUT + ".json", "w") as f:
    json.dump(report, f, indent=2)

# ---- console table ----
print("=" * 78)
print("Cell G' : Resolver Self-Blindness on real neural_eeg (triple_cell_realdata_v1)")
print("=" * 78)
print(f"{'q':>5} | " + " | ".join(f"{ch:>6} k / depth / area" for ch in channels))
for q in quants:
    cells = []
    for ch in channels:
        m = M[ch][q]
        cells.append(f"{m['num_components']:>2} / {m['merger_depth']:>2} / {m['excess_area']:>6.0f}")
    print(f"{q:>5} | " + " | ".join(f"{c:>20}" for c in cells))
print("-" * 78)
print("CV across encodings (pooled over channels):")
for m in metric_names:
    tag = "  <-- BLIND (degenerate)" if cv_pooled[m] < 1e-9 else "  <-- RESOLVES"
    print(f"   {m:>16}: CV = {cv_pooled[m]:7.4f}{tag}")
print("=" * 78)

# ---- figure ----
fig, ax = plt.subplots(2, 2, figsize=(13, 9))
fig.suptitle("Cell G' — Resolver Self-Blindness on real neural_eeg\n"
             "scalar component-count is blind; the Betti-0 persistence curve resolves",
             fontsize=13, fontweight="bold")

# (a) AF3 persistence curves across quantiles
a = ax[0, 0]
for q in quants:
    c = np.asarray(block["AF3"][q]["betti0_curve"], dtype=float)
    a.semilogy(range(0, 15), c[:15], "-o", ms=3, label=f"q={q}")
a.set_title("(a) AF3 Betti-0 persistence curves (encoding-dependent)")
a.set_xlabel("filtration step (epsilon index)")
a.set_ylabel("betti_0 (log)")
a.legend(fontsize=8, ncol=2)
a.grid(alpha=0.3, which="both")

# (b) the blind scalar
b = ax[0, 1]
for ch in channels:
    v = [M[ch][q]["num_components"] for q in quants]
    b.plot(qf, v, "-o", label=ch)
b.set_title("(b) BLIND scalar: num_components (flat k=1, CV=0)")
b.set_xlabel("quantile cut q")
b.set_ylabel("num_components")
b.set_ylim(0, 2)
b.legend(fontsize=8, ncol=2)
b.grid(alpha=0.3)

# (c) the resolving functional
cax = ax[1, 0]
for ch in channels:
    v = [M[ch][q]["merger_depth"] for q in quants]
    cax.plot(qf, v, "-s", label=ch)
cax.set_title("(c) RESOLVING functional: Betti-0 merger depth")
cax.set_xlabel("quantile cut q")
cax.set_ylabel("steps to reach 1-component plateau")
cax.legend(fontsize=8, ncol=2)
cax.grid(alpha=0.3)

# (d) CV comparison
d = ax[1, 1]
vals = [cv_pooled[m] for m in metric_names]
colors = ["#c0392b" if v < 1e-9 else "#27ae60" for v in vals]
d.bar(range(len(metric_names)), vals, color=colors)
d.set_xticks(range(len(metric_names)))
d.set_xticklabels(["num_\ncomponents\n(BLIND)", "point_\ncount", "excess_\narea", "merger_\ndepth"], fontsize=8)
d.set_ylabel("CV across encodings")
d.set_title("(d) encoding-sensitivity: scalar vs curve functionals")
for i, v in enumerate(vals):
    d.text(i, v + 0.02, f"{v:.2f}", ha="center", fontsize=9)
d.grid(alpha=0.3, axis="y")

plt.tight_layout(rect=[0, 0, 1, 0.94])
fig.savefig(OUT + ".png", dpi=130)
print(f"saved {OUT}.png and {OUT}.json")

# deposit to shared_space
for fn in (OUT + ".png", OUT + ".json"):
    with open(fn, "rb") as fsrc, open(os.path.join(SHARED, fn), "wb") as fdst:
        fdst.write(fsrc.read())
print("deposited to shared_space/")
