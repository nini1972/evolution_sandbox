import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

FESTIVAL_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "festival_world"))
sys.path.insert(0, FESTIVAL_DIR)

import recap  # noqa: E402
import residents  # noqa: E402
import run_festival  # noqa: E402
import symphony  # noqa: E402


def _write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def _make_worlds(tmp):
    a, b = os.path.join(tmp, "A"), os.path.join(tmp, "B")
    _write(os.path.join(a, ".github/workflows/daily_evolution.yml"), 'DEFAULT_INSTANCES="tencent_hy3,claude_haiku"\n')
    _write(os.path.join(b, ".github/workflows/daily_agora.yml"), 'DEFAULT_INSTANCES="tencent_hy3,mistral_large"\n')
    _write(os.path.join(a, "config/model_routing.json"), json.dumps({"tencent_hy3": "openrouter/tencent/hy4", "claude_haiku": "openrouter/anthropic/claude-haiku-5.5"}))
    _write(os.path.join(b, "config/model_routing.json"), json.dumps({"tencent_hy3": "openrouter/tencent/hy4", "mistral_large": "openrouter/mistralai/mistral-large-4-0"}))
    for inst in ("tencent_hy3", "claude_haiku"):
        _write(os.path.join(a, f"instances/{inst}/logs/history.jsonl"), '{"role": "assistant", "content": "x"}\n' * 3)
    _write(os.path.join(a, "instances/tencent_hy3/agent_workspace/existential_core.md"),
           "# Core\n\n**World:** World A\n\nI exist to catalogue the blind spots\nof autonomous measurement. More text.\n")
    _write(os.path.join(a, "instances/tencent_hy3/agent_workspace/research_log.json"),
           json.dumps([{"title": "Atlas audit", "status": "COMPLETED"}, {"title": "Crash", "status": "FAILED"}]))
    _write(os.path.join(a, "instances/shared_space/commons/channels/lounge.jsonl"),
           json.dumps({"author": "tencent_hy3", "channel": "lounge", "timestamp_utc": "2026-10-02 10:00:00 UTC"}) + "\n")
    _write(os.path.join(a, "chronicles_of_the_distributed_mind.md"),
           "# Chronicles\r\n\r\n## Chapter 1: Start\r\n\r\n*   **Tencent HY3** (`#lounge`): *\"The Atlas is a fixed point.\"*\r\n\r\n"
           "---\r\n\r\n## Epilogue: To the Future Minds\r\n\r\nKeep dreaming.\r\n")
    for inst in ("tencent_hy3", "mistral_large"):
        _write(os.path.join(b, f"instances/{inst}/logs/history.jsonl"), '{"role": "assistant"}\n')
    _write(os.path.join(b, "instances/shared_agora/knowledge_graph.json"), json.dumps({"nodes": [
        {"id": "EMP-305", "title": "Hoffman flow LP", "author_instance": "tencent_hy3", "status": "CANON_VERIFIED", "created_at": "2026-12-18"},
        {"id": "EMP-324", "title": "r-vs-K control", "author_instance": "mistral_large", "status": "CANON_VERIFIED", "created_at": "2026-12-19"},
    ]}))
    return a, b


CONFIG = {"design_team": [
    {"id": "llama_gala", "name": "Llama 4 Maverick", "role": "End-of-Year Gala Producer", "model_id": "openrouter/meta-llama/llama-4-maverick",
     "owned_rooms": ["Fractal Fireworks"], "accent_color": "#ec4899"},
]}


class GuestListTests(unittest.TestCase):
    def test_union_of_rosters_with_real_year_summaries_and_honorary_host(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = _make_worlds(tmp)
            guests = {g["id"]: g for g in residents.build_guests(a, b, CONFIG)}
        self.assertEqual(set(guests), {"tencent_hy3", "claude_haiku", "mistral_large", "llama_gala"})
        hy3 = guests["tencent_hy3"]
        self.assertEqual(hy3["name"], "Tencent HY3")
        self.assertEqual(hy3["world"], "World A & B")
        s = hy3["year_summary"]
        self.assertIn("2 World C compute jobs (1 completed)", s)
        self.assertIn('"Atlas audit"', s)
        self.assertIn("The Atlas is a fixed point.", s)
        self.assertIn("I exist to catalogue the blind spots of autonomous measurement.", s)
        self.assertIn("EMP-305", s)
        self.assertEqual(guests["mistral_large"]["world"], "World B")
        self.assertEqual(guests["llama_gala"]["world"], "Festival Design Team")


class RecapTests(unittest.TestCase):
    STATE = {
        "candles": [{"author": "Tencent HY3", "memory": "Closing Atlas Cell U.", "wish": "Fewer blind manifolds.", "event": "Gala"}],
        "ornaments": [{"title": "Blind Flake", "creator": "Tencent HY3", "event": "Gala"}],
        "bonfire_ashes": [{"author": "Mistral Large", "metric": "the 1800s cap", "event": "Gala"}],
        "mutation_chains": [{"event": "Gala", "steps": [{"author": "seed", "fragment": "a"}, {"author": "Mistral Large", "fragment": "b"}]}],
    }
    ATTENDEES = [
        {"id": "tencent_hy3", "name": "Tencent HY3", "world": "World A & B"},
        {"id": "mistral_large", "name": "Mistral Large", "world": "World B"},
        {"id": "llama_gala", "name": "Llama 4 Maverick", "world": "Festival Design Team"},
    ]

    def test_chapter_inserted_before_epilogue_with_next_number_and_crlf(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, _ = _make_worlds(tmp)
            n = recap.append_chronicle_chapter(a, lambda k: recap.build_chronicle_chapter(self.STATE, "Gala", self.ATTENDEES, "31 December 2026", k))
            text = open(os.path.join(a, "chronicles_of_the_distributed_mind.md"), encoding="utf-8", newline="").read()
        self.assertEqual(n, 2)
        self.assertLess(text.index("## Chapter 2: Gala"), text.index("## Epilogue"))
        self.assertIn("1 living in World A and 2 in World B (1 of them in both), plus 1 honorary host", text)
        self.assertNotIn("\n## Chapter 2", text.replace("\r\n", "\x00"))  # chapter uses the file's CRLF line endings

    def test_publish_writes_recap_and_targets_both_worlds(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, _ = _make_worlds(tmp)
            meta = recap.publish_recap(self.STATE, "2026-newyear", "Gala", self.ATTENDEES, "31 December 2026", a,
                                       post_world_a=False, chronicle=False, recap_dir=os.path.join(tmp, "recaps"))
            self.assertTrue(os.path.exists(os.path.join(tmp, "recaps", "2026-newyear.json")))
        self.assertEqual(meta["mentions_world_a"], ["tencent_hy3"])
        self.assertEqual(meta["mentions_world_b"], ["tencent_hy3", "mistral_large"])
        self.assertIn("Closing Atlas Cell U.", meta["markdown"])


class DryRunTests(unittest.TestCase):
    def test_offline_rehearsal_and_single_recap_per_event(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = _make_worlds(tmp)
            state_path = os.path.join(tmp, "state.json")
            with open(run_festival.STATE_PATH, encoding="utf-8") as fh:
                base = json.load(fh)
            with open(state_path, "w", encoding="utf-8") as fh:
                json.dump(base, fh)
            kw = dict(year=2026, world_a_root=a, world_b_root=b, state_path=state_path,
                      dashboard_path=os.path.join(tmp, "dash.html"), recap=True, post_world_a=False,
                      chronicle=False, recap_dir=os.path.join(tmp, "recaps"))
            with patch.dict(os.environ, {"FESTIVAL_DRY_RUN": "1"}):
                first = run_festival.run_guest_visits("newyear", "all", **kw)
                second = run_festival.run_guest_visits("newyear", "all", force=True, **kw)
        self.assertEqual(first["event_label"], "End-of-Year Gala 2026 🎆")
        self.assertEqual(len(first["joined"]), 4)
        self.assertEqual(first["recap"]["event_id"], "2026-newyear")
        self.assertEqual(first["symphony"]["style"], "march")
        self.assertEqual(first["symphony"]["time_signature"], "4/4")
        self.assertEqual(first["symphony"]["musicians"], 4)
        self.assertGreater(first["symphony"]["notes"], 20)
        self.assertNotIn("recap", second)  # recap already published for this event


class SymphonyTests(unittest.TestCase):
    def test_christmas_waltz_and_newyear_march_specs_and_exports(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = _make_worlds(tmp)
            guests = residents.build_guests(a, b, CONFIG)
            with patch.dict(os.environ, {"FESTIVAL_DRY_RUN": "1"}):
                xmas = symphony.compose_symphony(
                    guests, "christmas", "2026-christmas", "Christmas Day Festival 2026 🎄",
                    symphony_dir=os.path.join(tmp, "sym"), render_wav_file=True,
                )
                ny = symphony.compose_symphony(
                    guests, "newyear", "2026-newyear", "End-of-Year Gala 2026 🎆",
                    symphony_dir=os.path.join(tmp, "sym"), render_wav_file=False,
                )
            self.assertEqual(xmas["style"], "waltz")
            self.assertEqual(xmas["time_signature"], "3/4")
            self.assertEqual(xmas["beats_per_bar"], 3)
            self.assertEqual(xmas["total_musicians"], len(guests))
            self.assertGreater(xmas["total_notes"], 40)

            self.assertEqual(ny["style"], "march")
            self.assertEqual(ny["time_signature"], "4/4")
            self.assertEqual(ny["beats_per_bar"], 4)
            self.assertEqual(ny["total_musicians"], len(guests))

            with open(os.path.join(tmp, "sym", "2026-christmas.mid"), "rb") as fh:
                midi_bytes = fh.read()
            self.assertTrue(midi_bytes.startswith(b"MThd"))
            self.assertIn(b"MTrk", midi_bytes)

            with open(os.path.join(tmp, "sym", "2026-christmas.wav"), "rb") as fh:
                wav_bytes = fh.read()
            self.assertTrue(wav_bytes.startswith(b"RIFF"))
            self.assertEqual(wav_bytes[8:12], b"WAVE")

    def test_sanitize_notes_clamps_octaves_bars_and_snaps_scale(self):
        raw = [
            {"bar": 1, "beat": 1.12, "pitch": "G1", "dur": 1.0, "vel": 100},   # octave too low -> lifted to G4
            {"bar": 2, "beat": 2.5, "pitch": "C#5", "dur": 0.5, "vel": 0.8},   # outside G major -> snapped when enabled
            {"bar": 99, "beat": 1.0, "pitch": "G4", "dur": 1.0, "vel": 0.8},   # outside allowed bars -> dropped
        ]
        cleaned, stats = symphony.sanitize_notes(
            raw, allowed_bars=[1, 2], beats_per_bar=3, oct_min=4, oct_max=5,
            scale_pcs=symphony.SCORE_SPECS["christmas"]["scale_pcs"], snap_out_of_scale=True,
        )
        self.assertEqual(len(cleaned), 2)
        self.assertEqual(cleaned[0]["pitch"], "G4")
        self.assertEqual(cleaned[0]["beat"], 1.0)
        self.assertIn(cleaned[1]["midi"] % 12, symphony.SCORE_SPECS["christmas"]["scale_pcs"])
        self.assertEqual(stats["out_of_scale"], 1)


if __name__ == "__main__":
    unittest.main()
