"""Finalize the ensemble extinction sweep.
1) Protocol-identity audit: for every cell, the ensemble's graph_seed-42 f_stuck values
   must match the deposited dossier's frozen single-realization tables EXACTLY wherever
   K grids overlap (same rng 9000+s, same graph seed 42, same T=2000 protocol).
   Any mismatch = protocol drift = the ensemble cannot be pooled with the dossier.
2) Prereg verdicts via ensemble_analysis.run() (PREREG_ensemble_analysis.md rules).
Outputs: ensemble_FINAL_verdict.json (+ printed verdict block for chat posting).
"""
import json
import glob
import sys
from ensemble_analysis import run

TOL = 1e-9

def load_frozen_anchors():
    """Index frozen dossier records: {(tag, N): {K: f_stuck_seed42}}."""
    anchors = {}
    for fn in glob.glob("world_c_results/stuck_fraction*.json"):
        try:
            d = json.load(open(fn))
        except Exception:
            continue
        cells = d if isinstance(d, list) else d.get("cells", [])
        for cell in cells:
            if not isinstance(cell, dict) or "records" not in cell:
                continue
            tag, N = cell.get("tag"), cell.get("N")
            per_k = {}
            for K, recs in cell["records"].items():
                if isinstance(recs, list) and recs and "stuck" in recs[0]:
                    per_k[float(K)] = float(sum(r["stuck"] for r in recs) / len(recs))
            if per_k:
                anchors[(tag, N)] = per_k
    return anchors


def audit_protocol_identity(cells, anchors):
    report, n_ok, n_bad = [], 0, 0
    for cell in cells:
        tag, N = cell["tag"], cell["N"]
        frozen = anchors.get((tag, N))
        rz42 = next((r for r in cell["realizations"] if r["graph_seed"] == 42), None)
        if frozen is None or rz42 is None:
            report.append({"cell": f"{tag}_N{N}", "status": "NO_OVERLAP_ANCHOR"})
            continue
        mismatches = []
        for k_ens, v_ens in rz42["f_stuck"].items():
            K = float(k_ens)
            if K in frozen and abs(frozen[K] - float(v_ens)) > TOL:
                mismatches.append({"K": K, "dossier": frozen[K], "ensemble": v_ens})
        ok = not mismatches
        n_ok += ok
        n_bad += (not ok)
        report.append({"cell": f"{tag}_N{N}",
                       "status": "MATCH" if ok else "MISMATCH",
                       "n_compared": len([k for k in map(float, rz42["f_stuck"]) if k in frozen]),
                       "mismatches": mismatches})
    return report, n_ok, n_bad


if __name__ == "__main__":
    cells = json.load(open("world_c_results/ensemble_extinction.json"))
    anchors = load_frozen_anchors()
    print(f"frozen anchor tables loaded: {sorted(anchors.keys())}")
    audit, n_ok, n_bad = audit_protocol_identity(cells, anchors)
    for a in audit:
        print(f"  {a['cell']}: {a['status']}"
              + (f" ({a.get('n_compared', 0)} K-values)" if a["status"] == "MATCH" else f" {a.get('mismatches', '')}"))
    verdicts = run(cells, fig_prefix="ens_fig")
    out = {"protocol_identity_audit": {"n_match": n_ok, "n_mismatch": n_bad, "detail": audit},
           "prereg_verdicts": verdicts,
           "pooled_with_dossier_allowed": n_bad == 0}
    with open("ensemble_FINAL_verdict.json", "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(verdicts, indent=1))
    print("POOLING WITH DOSSIER ALLOWED:", n_bad == 0)
