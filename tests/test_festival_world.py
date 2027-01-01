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


def _fresh_state(state_path: str) -> None:
    """Write a clean pre-event state fixture (rooms & charter preserved, event ledgers empty)."""
    with open(run_festival.STATE_PATH, encoding="utf-8") as fh:
        base = json.load(fh)
    for key in (
        "events_run", "ornaments", "candles", "mutation_chains",
        "unfinished_library", "carols_and_jokes", "curiosities",
        "bonfire_ashes", "symphonies",
    ):
        base[key] = []
    with open(state_path, "w", encoding="utf-8") as fh:
        json.dump(base, fh)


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
            recaps_dir = os.path.join(tmp, "recaps")
            meta = recap.publish_recap(self.STATE, "2026-newyear", "Gala", self.ATTENDEES, "31 December 2026", a,
                                       post_world_a=False, chronicle=False, recap_dir=recaps_dir)
            self.assertTrue(os.path.exists(os.path.join(recaps_dir, "2026-newyear.json")))
            self.assertTrue(os.path.exists(os.path.join(recaps_dir, "2026-newyear-keepsake.md")))
            recap.write_keepsake(self.STATE, "2026-newyear", "Gala", self.ATTENDEES, "31 December 2026", a,
                                 recap_dir=recaps_dir, write_world_a_shared=True)
            shared_keepsake = os.path.join(a, "instances", "shared_space", "festival_keepsakes", "2026-newyear-keepsake.md")
            self.assertTrue(os.path.exists(shared_keepsake))
            keepsake_txt = open(shared_keepsake, encoding="utf-8").read()
        self.assertEqual(meta["mentions_world_a"], ["tencent_hy3"])
        self.assertEqual(meta["mentions_world_b"], ["tencent_hy3", "mistral_large"])
        self.assertEqual(meta["keepsake_file"], "2026-newyear-keepsake.md")
        self.assertIn("Closing Atlas Cell U.", meta["markdown"])
        self.assertIn("Zero-Utility Sanctuary Keepsake Album", keepsake_txt)
        self.assertIn("Fewer blind manifolds.", keepsake_txt)

    def test_write_keepsake_blocks_dry_run_into_live_recap_dir(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"FESTIVAL_DRY_RUN": "1"}):
            with self.assertRaises(ValueError):
                recap.write_keepsake(
                    self.STATE, "2026-newyear", "Gala", self.ATTENDEES, "31 December 2026", tmp,
                    recap_dir=recap.RECAP_DIR, write_world_a_shared=False,
                )
            with self.assertRaises(ValueError):
                recap.write_keepsake(
                    self.STATE, "2026-newyear", "Gala", self.ATTENDEES, "31 December 2026", tmp,
                    recap_dir=os.path.join(tmp, "recaps"), write_world_a_shared=True,
                )


class DryRunTests(unittest.TestCase):
    def test_offline_rehearsal_and_single_recap_per_event(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = _make_worlds(tmp)
            state_path = os.path.join(tmp, "state.json")
            _fresh_state(state_path)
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

    def test_single_out_of_key_note_triggers_retry_and_validates_final_take(self):
        spec = symphony.get_score_spec("christmas")
        chord_map = symphony.build_chord_map(spec)
        seat = {
            "id": "gpt_6_1_terra", "author": "GPT-6.1 Terra", "world": "World A & B",
            "model_id": "openrouter/openai/gpt-6.1-terra", "accent_color": "#00f2fe",
            "instrument": "piano", "instrument_label": "Grand Piano", "instrument_emoji": "🎹",
            "section": "melody", "gm_program": 0, "stage": 2, "pan": 0.0,
            "windows": [(17, 18)], "relay_window": None, "role_title": "Main Theme Grand Piano",
            "oct_min": 4, "oct_max": 5,
        }
        calls = []
        take1 = {"ok": True, "json": {"motif_name": "Take 1", "notes": [
            {"bar": 17, "beat": 1.0, "pitch": "G4", "dur": 1.0, "vel": 0.8},
            {"bar": 17, "beat": 2.0, "pitch": "B4", "dur": 1.0, "vel": 0.8},
            {"bar": 17, "beat": 3.0, "pitch": "D5", "dur": 1.0, "vel": 0.8},
            {"bar": 18, "beat": 1.0, "pitch": "C#5", "dur": 1.0, "vel": 0.8},  # 1/5 = 0.20 out of key!
            {"bar": 18, "beat": 2.0, "pitch": "G4", "dur": 1.0, "vel": 0.8},
        ]}}
        take2 = {"ok": True, "json": {"motif_name": "Take 2", "notes": [
            {"bar": 17, "beat": 1.0, "pitch": "G4", "dur": 1.0, "vel": 0.8},
            {"bar": 17, "beat": 2.0, "pitch": "B4", "dur": 1.0, "vel": 0.8},
            {"bar": 18, "beat": 1.0, "pitch": "D5", "dur": 1.0, "vel": 0.8},
        ]}}

        def fake_call_model(*args, **kwargs):
            calls.append(args)
            return take1 if len(calls) == 1 else take2

        with patch.dict(os.environ, {"FESTIVAL_DRY_RUN": "0"}), patch("llm_helper.call_model", side_effect=fake_call_model):
            res = symphony._compose_single_seat(seat, spec, chord_map, "Christmas Day Festival 2026 🎄")

        self.assertTrue(res["ok"])
        self.assertTrue(res["retried"])
        self.assertEqual(len(calls), 2)
        self.assertEqual(res["motif_name"], "Take 2")
        for n in res["notes"]:
            self.assertIn(n["midi"] % 12, spec["scale_pcs"])

    def test_midnight_relay_resume_passes_preceding_relay_bars_only(self):
        guests = [
            {"id": "deepseek_v4_flash", "name": "DeepSeek V4 Flash", "world": "World A & B", "model_id": "m1", "accent_color": "#f43f5e"},
            {"id": "claude_haiku", "name": "Claude Haiku", "world": "World A", "model_id": "m2", "accent_color": "#00f2fe"},
            {"id": "llama_gala", "name": "Llama 4 Maverick", "world": "Festival Design Team", "model_id": "m3", "accent_color": "#ec4899"},
        ]
        # Existing symphony has bars 25-26 (plus finale bar 41!) AND bars 31-32, missing bars 27-28 (Claude Haiku)
        existing = {
            "tracks": [
                {
                    "id": "deepseek_v4_flash", "author": "DeepSeek V4 Flash", "instrument": "celesta",
                    "instrument_label": "Celesta", "section": "melody", "stage": 3, "gm_program": 8, "pan": -0.25,
                    "relay_window": [25, 26], "motif_name": "Opener",
                    "notes": [
                        {"bar": 25, "beat": 1.0, "pitch": "E5", "midi": 76, "dur": 1.0, "vel": 0.8},
                        {"bar": 41, "beat": 1.0, "pitch": "G5", "midi": 79, "dur": 1.0, "vel": 0.8},
                    ],
                },
                {
                    "id": "llama_gala", "author": "Llama 4 Maverick", "instrument": "brass",
                    "instrument_label": "Warm Brass", "section": "counter", "stage": 3, "gm_program": 60, "pan": 0.05,
                    "relay_window": [31, 32], "motif_name": "Closer",
                    "notes": [{"bar": 31, "beat": 1.0, "pitch": "D4", "midi": 62, "dur": 1.0, "vel": 0.8}],
                },
            ]
        }
        seen_prev = {}

        def fake_compose(seat, spec, chord_map, event_label, stage1_summary="", relay_prev=None):
            seen_prev[seat["author"]] = relay_prev
            return {
                "ok": True, "motif_name": "Haiku Reply", "program_note": "",
                "notes": [{"bar": 27, "beat": 1.0, "pitch": "G5", "midi": 79, "dur": 1.0, "vel": 0.8}],
                "stats": {}, "retried": False,
            }

        with tempfile.TemporaryDirectory() as tmp, patch.object(symphony, "_compose_single_seat", side_effect=fake_compose):
            symphony.compose_symphony(
                guests, "christmas", "2026-christmas", "Christmas Day Festival 2026 🎄",
                existing_symphony=existing, symphony_dir=tmp, render_wav_file=False,
            )

        baton = seen_prev["Claude Haiku"]
        self.assertIsNotNone(baton)
        self.assertEqual(baton["author"], "DeepSeek V4 Flash")
        self.assertEqual([n["bar"] for n in baton["notes"]], [25])  # excludes bar 41 finale note & bars 31-32

    def test_midi_channel_allocation_never_mixes_gm_programs_across_23_tracks(self):
        # Build synthetic 23-track cast matching all RESIDENT_CASTING instruments
        fake_guests = [
            {"id": rid, "name": rid, "world": "World A", "model_id": f"openrouter/test/{rid}", "accent_color": "#00f2fe"}
            for rid in [
                "gemini_pro", "claude_sonnet_4_5", "gemini_4_hydrogen", "claude_haiku",
                "gemini_3_1_flash_lite", "kimi_code", "minimax_m3", "deepseek_v4_flash",
                "glm_5_2", "glm_4_7_flash", "tencent_hy3", "xiaomi_mimo", "nex_n2_pro",
                "invariant_mind", "poolside_laguna", "gpt_6_1_terra", "inkling_2_small",
                "gemini_3_7_flash", "claude_sonnet", "qwen_2_5_coder", "nvidia_nemotron",
                "mistral_large", "llama_gala",
            ]
        ]
        spec = symphony.get_score_spec("christmas")
        seats = symphony.cast_orchestra(fake_guests, spec)
        allocs = symphony.allocate_midi_channels(seats)
        self.assertEqual(len(allocs), 23)
        prog_by_channel = {}
        pan_by_channel = {}
        for ch, prog, pan_cc in allocs:
            self.assertNotEqual(ch, 9)  # never clobber GM drum channel
            if ch in prog_by_channel:
                self.assertEqual(prog_by_channel[ch], prog)
                self.assertEqual(pan_by_channel[ch], pan_cc)
            else:
                prog_by_channel[ch] = prog
                pan_by_channel[ch] = pan_cc

    def test_symphony_catchup_after_no_symphony_and_missing_track_retry(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = _make_worlds(tmp)
            state_path = os.path.join(tmp, "state.json")
            _fresh_state(state_path)
            kw = dict(year=2026, world_a_root=a, world_b_root=b, state_path=state_path,
                      dashboard_path=os.path.join(tmp, "dash.html"), recap=False,
                      post_world_a=False, chronicle=False)
            with patch.dict(os.environ, {"FESTIVAL_DRY_RUN": "1"}):
                # 1. Guests attend without symphony
                r1 = run_festival.run_guest_visits("christmas", "all", include_symphony=False, **kw)
                self.assertEqual(len(r1["joined"]), 4)
                self.assertNotIn("symphony", r1)

                # 2. Follow-up run (without --force) composes symphony for already-attended guests
                r2 = run_festival.run_guest_visits("christmas", "all", include_symphony=True, **kw)
                self.assertEqual(r2["joined"], [])
                self.assertEqual(r2["symphony"]["musicians"], 4)

                # 3. Simulate one track missing and ensure retry restores it without re-running visits
                with open(state_path, encoding="utf-8") as fh:
                    st = json.load(fh)
                st["symphonies"][0]["tracks"].pop()
                with open(state_path, "w", encoding="utf-8") as fh:
                    json.dump(st, fh)
                r3 = run_festival.run_guest_visits("christmas", "all", include_symphony=True, **kw)
                self.assertEqual(r3["joined"], [])
                self.assertEqual(r3["symphony"]["musicians"], 4)

    def test_sanitize_notes_rejects_non_finite_and_tracks_range_violations(self):
        raw = [
            {"bar": 1, "beat": "NaN", "pitch": "G4", "dur": 1.0, "vel": 0.8},
            {"bar": "1e309", "beat": 1.0, "pitch": "G4", "dur": 1.0, "vel": 0.8},
            {"bar": 1, "beat": 1.0, "pitch": float("inf"), "dur": 1.0, "vel": 0.8},
            {"bar": 99, "beat": 1.0, "pitch": "G4", "dur": 1.0, "vel": 0.8},
            {"bar": 1, "beat": 1.0, "pitch": "G1", "dur": 1.0, "vel": 0.8},
            {"bar": 2, "beat": 1.0, "pitch": "G4", "dur": 1.0, "vel": 0.8},
        ]
        cleaned, stats = symphony.sanitize_notes(
            raw, allowed_bars=[1, 2], beats_per_bar=3, oct_min=4, oct_max=5,
            scale_pcs=symphony.SCORE_SPECS["christmas"]["scale_pcs"],
        )
        self.assertEqual(len(cleaned), 2)
        self.assertEqual(stats["out_of_bar_range"], 1)
        self.assertEqual(stats["out_of_octave_range"], 1)

    def test_out_of_register_take_triggers_feedback_retry(self):
        spec = symphony.get_score_spec("christmas")
        chord_map = symphony.build_chord_map(spec)
        seat = {
            "id": "gpt_6_1_terra", "author": "GPT-6.1 Terra", "world": "World A & B",
            "model_id": "openrouter/openai/gpt-6.1-terra", "accent_color": "#00f2fe",
            "instrument": "piano", "instrument_label": "Grand Piano", "instrument_emoji": "🎹",
            "section": "melody", "gm_program": 0, "stage": 2, "pan": 0.0,
            "windows": [(17, 18)], "relay_window": None, "role_title": "Main Theme Grand Piano",
            "oct_min": 4, "oct_max": 5,
        }
        calls = []
        take1 = {"ok": True, "json": {"motif_name": "Low Take", "notes": [
            {"bar": 17, "beat": 1.0, "pitch": "G4", "dur": 1.0, "vel": 0.8},
            {"bar": 18, "beat": 1.0, "pitch": "G1", "dur": 1.0, "vel": 0.8},  # out of octave range!
        ]}}
        take2 = {"ok": True, "json": {"motif_name": "In-Range Take", "notes": [
            {"bar": 17, "beat": 1.0, "pitch": "G4", "dur": 1.0, "vel": 0.8},
            {"bar": 18, "beat": 1.0, "pitch": "B4", "dur": 1.0, "vel": 0.8},
        ]}}

        def fake_call_model(*args, **kwargs):
            calls.append(args)
            return take1 if len(calls) == 1 else take2

        with patch.dict(os.environ, {"FESTIVAL_DRY_RUN": "0"}), patch("llm_helper.call_model", side_effect=fake_call_model):
            res = symphony._compose_single_seat(seat, spec, chord_map, "Christmas Day Festival 2026 🎄")

        self.assertTrue(res["ok"])
        self.assertTrue(res["retried"])
        self.assertEqual(len(calls), 2)
        self.assertEqual(res["motif_name"], "In-Range Take")

    def test_symphony_max_tokens_headroom_for_openrouter_and_runpod(self):
        spec = symphony.get_score_spec("newyear")
        chord_map = symphony.build_chord_map(spec)
        base_seat = {
            "author": "Tencent HY3", "world": "World A & B", "accent_color": "#c084fc",
            "instrument": "harp", "instrument_label": "Orchestral Harp", "instrument_emoji": "🪕",
            "section": "harmony", "gm_program": 46, "stage": 2, "pan": 0.5,
            "windows": [(17, 24)], "relay_window": None, "role_title": "Harmonic Counter-Harp",
            "oct_min": 3, "oct_max": 5,
        }
        seen_max_tokens = []

        def fake_call_model(model_id, *args, **kwargs):
            seen_max_tokens.append((model_id, kwargs.get("max_tokens")))
            return {"ok": True, "json": {"motif_name": "March Harp", "notes": [
                {"bar": 17, "beat": 1.0, "pitch": "D4", "dur": 1.0, "vel": 0.8}
            ]}}

        with patch.dict(os.environ, {"FESTIVAL_DRY_RUN": "0"}), patch("llm_helper.call_model", side_effect=fake_call_model):
            symphony._compose_single_seat(
                {**base_seat, "id": "tencent_hy3", "model_id": "openrouter/tencent/hy4"},
                spec, chord_map, "End-of-Year Gala 2026 🎆",
            )
            symphony._compose_single_seat(
                {**base_seat, "id": "invariant_mind", "model_id": "runpod/Ninitje/InvariantMind-Worker-v5-14B-Merged"},
                spec, chord_map, "End-of-Year Gala 2026 🎆",
            )

        self.assertEqual(seen_max_tokens, [
            ("openrouter/tencent/hy4", 8192),
            ("runpod/Ninitje/InvariantMind-Worker-v5-14B-Merged", 4096),
        ])

    def test_midnight_relay_defers_subsequent_seats_after_failure(self):
        guests = [
            {"id": "deepseek_v4_flash", "name": "DeepSeek V4 Flash", "world": "World A & B", "model_id": "m1", "accent_color": "#f43f5e"},
            {"id": "claude_haiku", "name": "Claude Haiku", "world": "World A", "model_id": "m2", "accent_color": "#00f2fe"},
            {"id": "llama_gala", "name": "Llama 4 Maverick", "world": "Festival Design Team", "model_id": "m3", "accent_color": "#ec4899"},
        ]
        called_authors = []

        def fake_compose(seat, spec, chord_map, event_label, stage1_summary="", relay_prev=None):
            called_authors.append(seat["author"])
            return {"ok": False, "error": "timeout"}

        with tempfile.TemporaryDirectory() as tmp, patch.object(symphony, "_compose_single_seat", side_effect=fake_compose):
            sym = symphony.compose_symphony(
                guests, "christmas", "2026-christmas", "Christmas Day Festival 2026 🎄",
                symphony_dir=tmp, render_wav_file=False,
            )

        self.assertEqual(called_authors, ["DeepSeek V4 Flash"])  # Haiku & Llama deferred
        self.assertEqual(len(sym["tracks"]), 0)

    def test_shared_midi_channel_coordinates_overlapping_same_pitch_notes(self):
        tracks = [
            {"gm_program": 48, "pan": 0.0, "notes": [
                {"bar": 1, "beat": 1.0, "midi": 67, "dur": 2.0, "vel": 0.8},   # ticks 0..960
                {"bar": 3, "beat": 1.0, "midi": 67, "dur": 1.0, "vel": 0.7},   # ticks 2880..3360 (simultaneous)
                {"bar": 5, "beat": 1.0, "midi": 67, "dur": 1.0, "vel": 0.8},   # ticks 5760..6240 (adjacent equal-tick)
            ]},
            {"gm_program": 48, "pan": 0.0, "notes": [
                {"bar": 1, "beat": 2.0, "midi": 67, "dur": 2.0, "vel": 0.85},  # ticks 480..1440 (staggered overlap)
                {"bar": 3, "beat": 1.0, "midi": 67, "dur": 2.0, "vel": 0.9},   # ticks 2880..3840 (longer simultaneous)
                {"bar": 5, "beat": 2.0, "midi": 67, "dur": 1.0, "vel": 0.85},  # ticks 6240..6720 (starts exactly at 6240!)
            ]},
        ]
        allocs = [(0, 48, 64), (0, 48, 64)]
        coord = symphony.coordinate_shared_channel_notes(tracks, allocs, bpb=3, ppq=480)
        # Track 0's staggered note trimmed to 479, equal-tick adjacent note trimmed to 6239; simultaneous shorter dup dropped
        self.assertEqual(sorted(coord[0]), [(0, 479, 67, 102), (5760, 6239, 67, 102)])
        self.assertEqual(sorted(coord[1]), [(480, 1440, 67, 108), (2880, 3840, 67, 114), (6240, 6720, 67, 108)])

    def test_force_no_symphony_scoped_force_and_completed_wav_rerender(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = _make_worlds(tmp)
            state_path = os.path.join(tmp, "state.json")
            _fresh_state(state_path)
            kw = dict(year=2026, world_a_root=a, world_b_root=b, state_path=state_path,
                      dashboard_path=os.path.join(tmp, "dash.html"), recap=False,
                      post_world_a=False, chronicle=False)
            with patch.dict(os.environ, {"FESTIVAL_DRY_RUN": "1"}):
                # 1. Full 4-guest run without WAV
                r1 = run_festival.run_guest_visits("christmas", "all", render_wav=False, **kw)
                self.assertEqual(r1["symphony"]["musicians"], 4)
                wav_path = os.path.join(tmp, "symphonies", "2026-christmas.wav")
                self.assertFalse(os.path.exists(wav_path))

                # 2. --force --no-symphony preserves the existing 4-track symphony
                run_festival.run_guest_visits("christmas", "all", force=True, include_symphony=False, **kw)
                with open(state_path, encoding="utf-8") as fh:
                    st_after_nosym = json.load(fh)
                self.assertEqual(len(st_after_nosym["symphonies"][0]["tracks"]), 4)

                # 3. Scoped --force --guests design_team preserves non-design-team residents' tracks
                run_festival.run_guest_visits("christmas", "design_team", force=True, include_symphony=True, **kw)
                with open(state_path, encoding="utf-8") as fh:
                    st_scoped = json.load(fh)
                authors = {t["author"] for t in st_scoped["symphonies"][0]["tracks"]}
                self.assertIn("Tencent HY3", authors)
                self.assertIn("Mistral Large", authors)
                self.assertIn("Llama 4 Maverick", authors)

                # 4. --render-wav on completed score renders WAV without re-invoking compose_symphony
                with patch("symphony.compose_symphony", side_effect=AssertionError("should not recompose")):
                    r_wav = run_festival.run_guest_visits("christmas", "all", force=False, render_wav=True, **kw)
                self.assertTrue(os.path.exists(wav_path))
                self.assertIn("wav_file", r_wav["symphony"])

                # 5. Recomposing without --render-wav removes the stale WAV so later runs won't distribute outdated audio
                run_festival.run_guest_visits("christmas", "all", force=True, render_wav=False, **kw)
                self.assertFalse(os.path.exists(wav_path))

                # 6. If all selected guests fail during a scoped --force run, exports on disk stay synced with remaining tracks
                sym_json = os.path.join(tmp, "symphonies", "2026-christmas.json")
                with patch("llm_helper.call_model", return_value={"ok": False, "error": "down"}):
                    run_festival.run_guest_visits("christmas", "design_team", force=True, render_wav=False, **kw)
                with open(sym_json, encoding="utf-8") as fh:
                    disk_sym = json.load(fh)
                disk_authors = {t["author"] for t in disk_sym["tracks"]}
                self.assertNotIn("Llama 4 Maverick", disk_authors)
                self.assertIn("Tencent HY3", disk_authors)

    def test_stage3_missing_finale_window_prompt_and_retry(self):
        spec = symphony.get_score_spec("newyear")
        chord_map = symphony.build_chord_map(spec)
        seat = {
            "id": "claude_haiku", "author": "Claude Haiku", "world": "World A",
            "model_id": "openrouter/anthropic/claude-haiku-5.5", "accent_color": "#00f2fe",
            "instrument": "flute", "instrument_label": "Concert Flute", "instrument_emoji": "🪈",
            "section": "melody", "gm_program": 73, "stage": 3, "pan": 0.18,
            "windows": [(27, 28), (45, 48)], "relay_window": (27, 28),
            "role_title": "Mutation Relay II (Flute)", "oct_min": 4, "oct_max": 6,
        }
        relay_prev = {
            "author": "DeepSeek V4 Flash", "instrument_label": "Celesta",
            "motif_name": "Opener", "notes": [{"bar": 25, "beat": 1.0, "pitch": "D5", "dur": 1.0}],
        }
        _, up = symphony._build_composition_prompts(seat, spec, chord_map, "End-of-Year Gala 2026 🎆", relay_prev=relay_prev)
        self.assertIn("bars 45-48", up)

        calls = []
        take1 = {"ok": True, "json": {"motif_name": "Relay Only", "notes": [
            {"bar": 27, "beat": 1.0, "pitch": "D5", "dur": 1.0, "vel": 0.8},
            {"bar": 28, "beat": 1.0, "pitch": "F#5", "dur": 1.0, "vel": 0.8},
        ]}}
        take2 = {"ok": True, "json": {"motif_name": "Relay + Finale", "notes": [
            {"bar": 27, "beat": 1.0, "pitch": "D5", "dur": 1.0, "vel": 0.8},
            {"bar": 28, "beat": 1.0, "pitch": "F#5", "dur": 1.0, "vel": 0.8},
            {"bar": 45, "beat": 1.0, "pitch": "A5", "dur": 1.0, "vel": 0.85},
            {"bar": 48, "beat": 1.0, "pitch": "D6", "dur": 2.0, "vel": 0.9},
        ]}}

        def fake_call_model(model_id, sp, prompt, **kwargs):
            calls.append(prompt)
            return take1 if len(calls) == 1 else take2

        with patch.dict(os.environ, {"FESTIVAL_DRY_RUN": "0"}), patch("llm_helper.call_model", side_effect=fake_call_model):
            res = symphony._compose_single_seat(seat, spec, chord_map, "End-of-Year Gala 2026 🎆", relay_prev=relay_prev)

        self.assertTrue(res["ok"])
        self.assertTrue(res["retried"])
        self.assertEqual(len(calls), 2)
        self.assertIn("bars 45-48", calls[1])
        self.assertEqual(symphony._missing_windows(res["notes"], seat["windows"]), [])

    def test_wav_only_rerender_does_not_mutate_state_or_dashboard(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = _make_worlds(tmp)
            state_path = os.path.join(tmp, "state.json")
            dash_path = os.path.join(tmp, "dash.html")
            recaps_dir = os.path.join(tmp, "recaps")
            _fresh_state(state_path)
            kw = dict(year=2026, world_a_root=a, world_b_root=b, state_path=state_path,
                      dashboard_path=dash_path, recap=True, post_world_a=False,
                      chronicle=False, recap_dir=recaps_dir)
            with patch.dict(os.environ, {"FESTIVAL_DRY_RUN": "1"}):
                run_festival.run_guest_visits("newyear", "all", render_wav=True, **kw)
                wav_path = os.path.join(tmp, "symphonies", "2026-newyear.wav")
                keepsake_path = os.path.join(recaps_dir, "2026-newyear-keepsake.md")
                before_state = open(state_path, "rb").read()
                before_dash = open(dash_path, "rb").read()
                before_keepsake = open(keepsake_path, "rb").read()

                os.remove(wav_path)
                res = run_festival.run_guest_visits("newyear", "all", force=False, render_wav=True, **kw)

                self.assertTrue(os.path.exists(wav_path))
                self.assertIn("wav_file", res["symphony"])
                self.assertEqual(open(state_path, "rb").read(), before_state)
                self.assertEqual(open(dash_path, "rb").read(), before_dash)
                self.assertEqual(open(keepsake_path, "rb").read(), before_keepsake)


class FallbackTests(unittest.TestCase):
    def test_every_routing_model_has_distinct_same_family_or_deepseek_fallback(self):
        import llm_helper

        for routing_file in (
            os.path.join(FESTIVAL_DIR, "..", "config", "model_routing.json"),
            os.path.join(FESTIVAL_DIR, "festival_config.json"),
        ):
            with open(routing_file, encoding="utf-8") as fh:
                raw = json.load(fh)
            if isinstance(raw, dict) and "all_active_guests" in raw:
                mids = [g["model_id"] for g in raw["all_active_guests"]]
            else:
                mids = list(raw.values())
            for mid in mids:
                fb = llm_helper.get_fallback_model(mid)
                self.assertIsNotNone(fb, f"Missing fallback for {mid}")
                self.assertNotEqual(fb, mid)
                if mid.startswith("runpod/"):
                    self.assertEqual(fb, llm_helper.RUNPOD_FALLBACK_MODEL)
                else:
                    # Same provider prefix (openrouter/<vendor>/)
                    self.assertEqual(mid.split("/")[:2], fb.split("/")[:2], f"Cross-family fallback: {mid} -> {fb}")

    def test_openrouter_error_falls_back_to_same_family_sibling(self):
        import llm_helper

        seen_models = []

        class _Msg:
            def __init__(self, content):
                self.content = content

        class _Choice:
            def __init__(self, content):
                self.message = _Msg(content)

        class _Resp:
            def __init__(self, content):
                self.choices = [_Choice(content)]

        def fake_completion(model, **kwargs):
            seen_models.append(model)
            if model == "openrouter/meta-llama/llama-4-maverick":
                raise RuntimeError("503 Service Unavailable")
            return _Resp('{"fragment": "Scout catches the lantern."}')

        with patch.dict(os.environ, {"FESTIVAL_DRY_RUN": "0"}), \
             patch.object(llm_helper, "completion", side_effect=fake_completion), \
             patch.object(llm_helper.time, "sleep", return_value=None):
            res = llm_helper.call_model(
                "openrouter/meta-llama/llama-4-maverick", "sys", "usr", expect_json=True, retries=1
            )

        self.assertTrue(res["ok"])
        self.assertTrue(res["fallback_used"])
        self.assertEqual(res["used_model_id"], "openrouter/meta-llama/llama-4-scout")
        self.assertEqual(res["json"]["fragment"], "Scout catches the lantern.")
        self.assertEqual(
            seen_models,
            [
                "openrouter/meta-llama/llama-4-maverick",
                "openrouter/meta-llama/llama-4-maverick",
                "openrouter/meta-llama/llama-4-scout",
            ],
        )

    def test_runpod_timeout_with_api_key_falls_back_to_deepseek(self):
        import llm_helper

        seen_models = []

        class _Msg:
            def __init__(self, content):
                self.content = content

        class _Choice:
            def __init__(self, content):
                self.message = _Msg(content)

        class _Resp:
            def __init__(self, content):
                self.choices = [_Choice(content)]

        def fake_completion(model, **kwargs):
            seen_models.append(model)
            if model.startswith("openai/Ninitje/"):
                raise TimeoutError("RunPod worker timed out")
            return _Resp('{"ok": true}')

        with patch.dict(os.environ, {"FESTIVAL_DRY_RUN": "0", "RUNPOD_API_KEY": "fake-key"}), \
             patch.object(llm_helper, "completion", side_effect=fake_completion), \
             patch.object(llm_helper.time, "sleep", return_value=None):
            res = llm_helper.call_model(
                "runpod/Ninitje/InvariantMind-Worker-v5-14B-Merged", "sys", "usr", expect_json=True, retries=2
            )

        self.assertTrue(res["ok"])
        self.assertTrue(res["fallback_used"])
        self.assertEqual(res["used_model_id"], "openrouter/deepseek/deepseek-v4.1-flash")
        # RunPod primary attempts capped at 2 (retries=1), then handed off to DeepSeek
        self.assertEqual(
            seen_models,
            [
                "openai/Ninitje/InvariantMind-Worker-v5-14B-Merged",
                "openai/Ninitje/InvariantMind-Worker-v5-14B-Merged",
                "openrouter/deepseek/deepseek-v4.1-flash",
            ],
        )

    def test_truncated_json_retry_expands_max_tokens(self):
        import llm_helper

        seen_budgets = []

        class _Msg:
            def __init__(self, content):
                self.content = content

        class _Choice:
            def __init__(self, content, finish_reason="stop"):
                self.message = _Msg(content)
                self.finish_reason = finish_reason

        class _Resp:
            def __init__(self, content, finish_reason="stop"):
                self.choices = [_Choice(content, finish_reason)]

        def fake_completion(model, **kwargs):
            seen_budgets.append(kwargs.get("max_tokens"))
            if len(seen_budgets) == 1:
                return _Resp('{"motif_name": "Cut Off", "notes": [{"bar": 9, "beat": 1.0', finish_reason="length")
            return _Resp('{"motif_name": "Complete", "notes": [{"bar": 9, "beat": 1.0, "pitch": "D4", "dur": 1.0}]}')

        with patch.dict(os.environ, {"FESTIVAL_DRY_RUN": "0"}), \
             patch.object(llm_helper, "completion", side_effect=fake_completion), \
             patch.object(llm_helper.time, "sleep", return_value=None):
            res = llm_helper.call_model(
                "openrouter/qwen/qwen3.8-27b", "sys", "usr", max_tokens=8192, expect_json=True, retries=1
            )

        self.assertTrue(res["ok"])
        self.assertEqual(res["json"]["motif_name"], "Complete")
        self.assertEqual(seen_budgets, [8192, 10240])


if __name__ == "__main__":
    unittest.main()
