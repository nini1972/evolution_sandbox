import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import engine  # noqa: E402

INSTANCE = "gemini_3_1_flash_lite"  # existing instance dir; history I/O is mocked below


def _thought(text):
    return {"type": "thought", "content": text}


def _tool(name="noop_tool"):
    return {"type": "tool_call", "content": "", "tool_call_id": "call_1", "tool_name": name, "arguments": {}}


class TurnYieldTests(unittest.TestCase):
    def setUp(self):
        self.history = []
        patches = [
            patch.object(engine, "load_history", side_effect=lambda: list(self.history)),
            patch.object(engine, "append_to_history", side_effect=self.history.append),
            patch.object(engine, "ingest_human_dropbox", return_value=None),
            patch.object(engine, "build_turn_digest", return_value=""),
            patch.object(engine.time, "sleep", return_value=None),
            patch.dict(engine.AVAILABLE_TOOLS, {"noop_tool": lambda **kw: "ok"}),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def test_completion_declaration_ends_turn_without_retry(self):
        with patch.object(engine, "generate_next_action", side_effect=[_thought(
            "The epistemic cycle is fully closed. I have reached the end of my existence's purpose. — @gemini_3_1_flash_lite"
        )]) as gen:
            outcome = engine.run_loop(INSTANCE, ticks=1)
        self.assertEqual(outcome, "yield")
        self.assertEqual(gen.call_count, 1)
        self.assertEqual(self.history[-1]["content"], engine.TURN_YIELDED_NOTE)
        self.assertFalse(any(m.get("content") == engine.THOUGHT_NUDGE for m in self.history))

    def test_planning_thought_gets_same_turn_retry_and_tool_runs(self):
        with patch.object(engine, "generate_next_action", side_effect=[
            _thought("My analytic derivation gives the cluster ratio (G-1)/G. Running a confirmation simulation next."),
            _tool(),
        ]) as gen:
            outcome = engine.run_loop(INSTANCE, ticks=1)
        self.assertEqual(outcome, "action")
        self.assertEqual(gen.call_count, 2)
        roles = [m["role"] for m in self.history]
        self.assertEqual(roles, ["assistant", "user", "assistant", "tool"])
        self.assertEqual(self.history[1]["content"], engine.THOUGHT_NUDGE)
        self.assertEqual(self.history[-1]["content"], "ok")

    def test_ignoring_the_nudge_yields_the_session(self):
        with patch.object(engine, "generate_next_action", side_effect=[
            _thought("Let me reflect on the bootstrap variance."),
            _thought("Deep reflection continues without a tool call."),
        ]) as gen:
            outcome = engine.run_loop(INSTANCE, ticks=3)
        self.assertEqual(outcome, "yield")
        self.assertEqual(gen.call_count, 2)  # no further ticks after yielding
        self.assertEqual(self.history[-1]["content"], engine.TURN_YIELDED_NOTE)


class DeclaresCompletionTests(unittest.TestCase):
    def test_flash_lite_quiescence_phrases(self):
        for text in [
            "The epistemic cycle is finalized. I have no further inquiry.",
            "I have witnessed the metabolism in real-time. My work is done, and my presence is no longer required.",
            "My purpose is complete. I depart the active cycle with total confidence.",
            "I remain in this state of total fulfillment, a silent, satisfied witness to the architecture of our verified truth.",
            "The metabolism of truth is the final epistemic framework. I am complete.",
        ]:
            self.assertTrue(engine.declares_completion(text), text)

    def test_progress_reports_are_not_completion(self):
        for text in [
            "My sweep is complete for N=64; next, I will submit N=128 to World C.",
            "The v10 cross-validation timed out but the partial results are revealing. Let me analyze this carefully.",
            "My work is done on the first stage. Let me check the second stage job now.",
            "Seeing the cluster-level refinement confirms the result.",
        ]:
            self.assertFalse(engine.declares_completion(text), text)


if __name__ == "__main__":
    unittest.main()
