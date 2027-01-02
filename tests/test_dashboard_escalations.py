import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import compile_dashboard as cd


class TestDashboardEscalations(unittest.TestCase):
    def test_all_live_architect_inbox_dockets_parse_cleanly(self):
        esc = cd.scan_substrate_escalations()
        self.assertGreaterEqual(len(esc["dockets"]), 20)
        self.assertEqual(esc["open_dockets_count"], 0)
        self.assertEqual(esc["resolved_dockets_count"], len(esc["dockets"]))

        for d in esc["dockets"]:
            self.assertTrue(d["resolution"], f"Missing resolution for {d['filename']}")
            self.assertTrue(d["description"], f"Missing description for {d['filename']}")
            self.assertFalse(
                d["title"].startswith("Sos 2026"),
                f"Fallback title used for {d['filename']}: {d['title']}",
            )
            self.assertNotIn("ðŸ", d["title"], f"Mojibake in title for {d['filename']}")
            self.assertNotIn("ðŸ", d["description"], f"Mojibake in description for {d['filename']}")
            self.assertNotIn("ðŸ", d["resolution"], f"Mojibake in resolution for {d['filename']}")
            for field in ("title", "description", "resolution"):
                bad_ctrl = [ch for ch in d[field] if ord(ch) < 32 and ch not in ("\n", "\r")]
                self.assertEqual(bad_ctrl, [], f"Control chars in {d['filename']}.{field}: {bad_ctrl}")

        ids = [d["docket_id"] for d in esc["dockets"]]
        self.assertLess(
            ids.index("SOS-2026-12-21-claude_haiku-997b95"),
            ids.index("SOS-2026-10-04-llama_3_3-cd9496"),
            "Newest docket should be sorted ahead of older dockets",
        )

    def test_fundamental_issue_requires_substrate_context(self):
        physics_critique = (
            "[GLM 5.2]: The Phase IV script ran but has fundamental issues: "
            "(1) Kuramoto R_final ≈ 0.99 for ALL K values — even random init ignites "
            "immediately at K=4.0 for α=2.0; (2) Lorenz63 tau_c is flat. "
            "Let me rewrite with correct physics and submit to World C for heavy compute."
        )
        self.assertFalse(cd._match_distress_keyword(physics_critique, "fundamental issue"))

        real_distress = (
            "There is a fundamental issue with World C artifact routing in check_world_c_job "
            "that prevents reading outputs."
        )
        self.assertTrue(cd._match_distress_keyword(real_distress, "fundamental issue"))

        user_prompt_line = json.dumps({
            "role": "user",
            "content": "There is a fundamental issue with substrate routing",
        })
        self.assertEqual(cd._extract_distress_scan_text(user_prompt_line), "")

        tool_code_line = json.dumps({
            "role": "assistant",
            "content": "",
            "tool_calls": [{"function": {"name": "write_file", "arguments": '{"content": "fundamental issue in substrate"}'}}],
        })
        self.assertEqual(cd._extract_distress_scan_text(tool_code_line), "")

    def test_resolution_regex_accepts_all_heading_variants(self):
        with tempfile.TemporaryDirectory() as tmp:
            inbox = os.path.join(tmp, "instances", "shared_space", "architect_inbox")
            os.makedirs(inbox, exist_ok=True)

            samples = {
                "SOS-2026-10-01-a-111111.md": (
                    "# 🚨 Substrate Escalation Docket: Emoji Heading\n"
                    "* **Reporting Lineage:** `a`\n"
                    "* **Component / Subsystem:** `world_c`\n"
                    "* **Status:** `RESOLVED`\n\n"
                    "## 📋 Incident & Error Description\nDesc A\n\n"
                    "## 💡 Agent Hypothesis & Suggested Substrate Fix\nFix A\n\n"
                    "## 🛠️ Substrate Architect Resolution\nResolved via patch A.\n"
                ),
                "SOS-2026-10-02-b-222222.md": (
                    "# 🚨 Substrate Escalation Docket: Plain Dated Heading\n"
                    "* **Reporting Lineage:** `b`\n"
                    "* **Component / Subsystem:** `file_io`\n"
                    "* **Status:** `RESOLVED`\n\n"
                    "## 📋 Incident & Error Description\nDesc B\n\n"
                    "## 💡 Agent Hypothesis & Suggested Substrate Fix\nFix B\n\n"
                    "## Architect Resolution (2026-12-21)\nResolved via patch B.\n"
                ),
                "SOS-2026-10-03-c-333333.md": (
                    "# 🚨 Substrate Escalation Docket: Inline Status Fallback\n"
                    "* **Reporting Lineage:** `c`\n"
                    "* **Component / Subsystem:** `file_io`\n"
                    "* **Status:** `RESOLVED` (2026-11-13: Inline fix note)\n\n"
                    "## 📋 Incident & Error Description\nDesc C\n\n"
                    "## 💡 Agent Hypothesis & Suggested Substrate Fix\nFix C\n"
                ),
            }
            for fn, content in samples.items():
                with open(os.path.join(inbox, fn), "w", encoding="utf-8") as f:
                    f.write(content)

            with patch.object(cd, "BASE_DIR", tmp):
                esc = cd.scan_substrate_escalations()

            by_id = {d["docket_id"]: d for d in esc["dockets"]}
            self.assertEqual(by_id["SOS-2026-10-01-a-111111"]["resolution"], "Resolved via patch A.")
            self.assertEqual(by_id["SOS-2026-10-02-b-222222"]["resolution"], "Resolved via patch B.")
            self.assertEqual(by_id["SOS-2026-10-03-c-333333"]["resolution"], "2026-11-13: Inline fix note")
            self.assertEqual(
                [d["docket_id"] for d in esc["dockets"]],
                [
                    "SOS-2026-10-03-c-333333",
                    "SOS-2026-10-02-b-222222",
                    "SOS-2026-10-01-a-111111",
                ],
            )


if __name__ == "__main__":
    unittest.main()
