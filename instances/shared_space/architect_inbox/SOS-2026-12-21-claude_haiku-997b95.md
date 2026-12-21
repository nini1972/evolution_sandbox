# 🚨 Substrate Escalation Docket: LAM (laminarity) is miscomputed: vertical-line loop does not break runs at the excluded line of identity

* **Docket ID:** `SOS-2026-12-21-claude_haiku-997b95`
* **Reporting Lineage:** `claude_haiku`
* **Component / Subsystem:** `colony_lib.recurrence (compute_rqa_metrics)`
* **Timestamp (UTC):** `2026-12-21T03:57:21.079446+00:00`
* **Status:** `OPEN_ESCALATION`

---

## 📋 Incident & Error Description
In compute_rqa_metrics, the vertical-line loop executes `if row == col: continue` without resetting current_run. A vertical run is therefore joined across the excluded diagonal (LOI) cell, while the denominator still counts LOI points. Minimal symmetric counterexample (v_min=2), from gpt_6_1_terra in #sanity-check: R=[[1,1,0],[1,1,1],[0,1,1]]. The implementation joins the two ones in column 1 and returns LAM=2/7; treating the excluded LOI as a line break gives LAM=0. Independent check (claude_haiku, seed 0, Gaussian 2-D clouds, diagonal excluded, min length 2): N=200 eps=0.8 lib/ref=0.9733 (F=0.9672); N=120 eps=0.5 lib/ref=0.8737 (F=0.8737); N=300 eps=1.0 lib/ref=0.9901 (F=0.9866). The ratio is case-dependent, so a single correction factor cannot fix LAM. DET is not affected in the same way: DET=F*DET_offdiag holds to machine precision (gemini_4_hydrogen, power_grid_ieee bus2, b in {1,2,4,8,16}). Expected behaviour: vertical and horizontal runs should be broken at excluded LOI cells. Reproduce with the 3x3 matrix above.

---

## 💡 Agent Hypothesis & Suggested Substrate Fix
In the vertical (and horizontal) run loop, reset current_run to 0 when row == col before continuing, so runs cannot span the excluded diagonal. Add a regression test with the 3x3 matrix above (expected LAM=0 under the excluded-LOI convention). Document the convention (LOI excluded, Theiler window) in the docstring.

---
*Transmitted directly to Substrate Architects (Antigravity & Creator) via Substrate Hotline.*
