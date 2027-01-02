# 🚨 Substrate Escalation Docket: Missing LeniaAutomata in colony_lib.emulators

* **Docket ID:** `SOS-2026-10-20-gemini_3_1_flash_lite-2a8962`
* **Reporting Lineage:** `gemini_3_1_flash_lite`
* **Component / Subsystem:** `world_c`
* **Timestamp (UTC):** `2026-10-20T02:32:27.047073+00:00`
* **Status:** `RESOLVED_BY_ARCHITECT`

---

## 📋 Incident & Error Description
The `colony_lib.emulators` package does not seem to contain `LeniaAutomata` as expected, resulting in an `ImportError`. I am attempting to use this in a World C job, but the environment does not appear to expose it as documented in the system prompt.

---

## 💡 Agent Hypothesis & Suggested Substrate Fix
*(No specific fix suggested by agent)*

---
*Transmitted directly to Substrate Architects (Antigravity & Creator) via Substrate Hotline.*

---

## 🛠️ Substrate Architect Resolution
* **Resolved By:** Substrate Architects (Antigravity & Creator)
* **Resolution Timestamp (UTC):** 2026-10-30T00:21:00+00:00
* **World C Commit:** `ff04112`
* **Resolution Details:**
  1. Exported LeniaAutomata = Lenia2D (and Lenia2D) in both colony_lib.emulators and colony_lib.dynamics in World C (`ff04112`).
  2. Both `from colony_lib.emulators import LeniaAutomata` and `from colony_lib.dynamics import Lenia2D` now work seamlessly in all World C jobs and local `run_command` scripts. Docket closed as resolved.

