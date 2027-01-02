import unittest
import os
import sys
import json
from unittest.mock import patch
from llm_client import (
    prune_history,
    merge_consecutive_messages,
    extract_fallback_tool_call,
    resolve_agent_model,
    get_openrouter_extra_body,
)

class TestLLMClient(unittest.TestCase):
    def test_prune_history_empty(self):
        self.assertEqual(prune_history([]), [])

    def test_prune_history_preserves_system(self):
        history = [
            {"role": "system", "content": "You are an explorer."},
            {"role": "user", "content": "Hello."},
            {"role": "assistant", "content": "Thinking..."}
        ]
        pruned = prune_history(history, max_messages=10)
        self.assertEqual(pruned[0]["role"], "system")
        self.assertEqual(pruned[0]["content"], "You are an explorer.")

    def test_prune_history_deduplicates_consecutive_thoughts(self):
        history = [
            {"role": "assistant", "content": "Thought 1"},
            {"role": "assistant", "content": "Thought 2"},
            {"role": "assistant", "content": "Thought 3"},
        ]
        pruned = prune_history(history, max_messages=10)
        assistant_msgs = [m for m in pruned if m["role"] == "assistant"]
        self.assertEqual(len(assistant_msgs), 1)
        self.assertEqual(assistant_msgs[0]["content"], "Thought 1")

    def test_prune_history_pops_unclosed_tool_call(self):
        history = [
            {"role": "user", "content": "Do something"},
            {"role": "assistant", "content": "I will call tool", "tool_calls": [{"id": "1", "function": {"name": "test"}}]}
        ]
        pruned = prune_history(history, max_messages=10)
        self.assertEqual(len(pruned), 1)
        self.assertEqual(pruned[0]["role"], "user")

    def test_merge_consecutive_messages(self):
        messages = [
            {"role": "user", "content": "First line"},
            {"role": "user", "content": "Second line"}
        ]
        merged = merge_consecutive_messages(messages)
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0]["content"], "First line\n\nSecond line")

    def test_extract_fallback_tool_call(self):
        content = "[edit_file(path=\"test.py\", old_content=\"print(0)\", new_content=\"print(1)\")]"
        res = extract_fallback_tool_call(content)
        self.assertIsNotNone(res)
        self.assertEqual(res["tool_name"], "edit_file")
        self.assertEqual(res["arguments"]["path"], "test.py")
        self.assertEqual(res["arguments"]["new_content"], "print(1)")

    def test_resolve_agent_model_routing(self):
        model = resolve_agent_model("claude_sonnet_4_5")
        self.assertEqual(model, "openrouter/xiaomi/mimo-v2.6-flash")

    @patch("llm_client.completion")
    def test_agent_model_override(self, mock_completion):
        from llm_client import generate_next_action
        mock_completion.return_value = type("Resp", (), {
            "choices": [type("Choice", (), {
                "message": type("Msg", (), {"content": "Thinking...", "tool_calls": None})()
            })()]
        })()
        
        os.environ["ACTIVE_INSTANCE"] = "expedition_test"
        os.environ["AGENT_MODEL_OVERRIDE"] = "poolside_laguna"
        try:
            generate_next_action("prompt", [], [])
            # Assert completion was called with poolside model
            call_kwargs = mock_completion.call_args[1]
            self.assertEqual(call_kwargs["model"], "openrouter/mistralai/mistral-large-2512")
            self.assertNotIn("extra_body", call_kwargs)
        finally:
            os.environ.pop("AGENT_MODEL_OVERRIDE", None)
            os.environ.pop("ACTIVE_INSTANCE", None)

    @patch("llm_client.completion")
    def test_minimax_provider_blocklist_injected(self, mock_completion):
        from llm_client import generate_next_action
        mock_completion.return_value = type("Resp", (), {
            "choices": [type("Choice", (), {
                "message": type("Msg", (), {"content": "Thinking...", "tool_calls": None})()
            })()]
        })()

        prev_active = os.environ.get("ACTIVE_INSTANCE")
        try:
            os.environ["ACTIVE_INSTANCE"] = "minimax_m3"
            generate_next_action("prompt", [], [])
            call_kwargs = mock_completion.call_args[1]
            self.assertEqual(call_kwargs["model"], "openrouter/minimax/minimax-m3")
            self.assertEqual(
                call_kwargs["extra_body"],
                {"provider": {"ignore": ["minimax", "novita", "streamlake", "atlas-cloud"]}},
            )
        finally:
            if prev_active is None:
                os.environ.pop("ACTIVE_INSTANCE", None)
            else:
                os.environ["ACTIVE_INSTANCE"] = prev_active

    def test_litellm_openrouter_transforms_minimax_blocklist(self):
        from litellm.main import get_optional_params
        from litellm.llms.openrouter.chat.transformation import OpenrouterConfig

        extra_body = get_openrouter_extra_body("openrouter/minimax/minimax-m3")
        self.assertIsNotNone(extra_body)
        opt = get_optional_params(
            model="minimax/minimax-m3",
            custom_llm_provider="openrouter",
            extra_body=extra_body,
        )
        req = OpenrouterConfig().transform_request(
            model="minimax/minimax-m3",
            messages=[{"role": "user", "content": "hi"}],
            optional_params=dict(opt),
            litellm_params={"custom_llm_provider": "openrouter"},
            headers={},
        )
        self.assertEqual(
            req["provider"],
            {"ignore": ["minimax", "novita", "streamlake", "atlas-cloud"]},
        )

    def test_submit_world_c_job_rejects_syntax_error_preflight(self):
        import tempfile
        import tools

        with tempfile.TemporaryDirectory() as tmp_shared, tempfile.TemporaryDirectory() as tmp_ws:
            with patch("tools.get_shared_dir", return_value=tmp_shared), patch("tools.get_workspace_dir", return_value=tmp_ws):
                out = tools.submit_world_c_job("Broken f-string", "print(f'R={1.0\n')")
            self.assertIn("Preflight SyntaxError", out)
            self.assertEqual(os.listdir(tmp_shared), [])

    def test_read_file_missing_includes_directory_hint(self):
        import tempfile
        import tools

        with tempfile.TemporaryDirectory() as tmp_ws:
            with open(os.path.join(tmp_ws, "existential_core.md"), "w", encoding="utf-8") as f:
                f.write("# Core\n")
            with patch("tools.get_workspace_dir", return_value=tmp_ws):
                out = tools.read_file("missing_file.md")
            self.assertIn("Error: File missing_file.md does not exist.", out)
            self.assertIn("existential_core.md", out)
            self.assertIn("run_command", out)

    def test_format_messages_for_runpod_surfaces_commons_digest_and_mentions(self):
        from llm_client import format_messages_for_runpod

        sys_p = (
            "You are Invariant Mind.\n\n"
            "=== 💬 COLLEAGUE COMMONS DIGEST ===\n"
            "- @invariant_mind please check World C job #123 [unread]"
        )
        msgs = format_messages_for_runpod(sys_p, [{"role": "user", "content": "Next tick"}], [])
        self.assertNotIn("COLLEAGUE COMMONS DIGEST", msgs[0]["content"])
        self.assertIn("=== 💬 COLLEAGUE COMMONS DIGEST ===", msgs[-1]["content"])
        self.assertIn("@invariant_mind", msgs[-1]["content"])
        self.assertIn("[COLLEAGUE MENTIONS WAITING]", msgs[-1]["content"])

    def test_format_messages_for_runpod_filters_markdown_echo_and_lists_py_scripts(self):
        import tempfile
        from llm_client import format_messages_for_runpod

        with tempfile.TemporaryDirectory() as tmp_root:
            ws_dir = os.path.join(tmp_root, "instances", "invariant_mind", "agent_workspace")
            os.makedirs(ws_dir, exist_ok=True)
            with open(os.path.join(ws_dir, "real_kuramoto.py"), "w", encoding="utf-8") as f:
                f.write("print('ok')\n")

            history = [
                {
                    "role": "assistant",
                    "content": "Dumping markdown",
                    "tool_calls": [{
                        "id": "call_1",
                        "function": {"name": "run_command", "arguments": json.dumps({"command": "echo '# Heading\\n## Section'"})},
                    }],
                },
                {"role": "tool", "tool_call_id": "call_1", "name": "run_command", "content": "printed"},
            ]

            import llm_client
            orig_fn = llm_client._list_active_workspace_py_scripts
            try:
                llm_client._list_active_workspace_py_scripts = lambda base_dir=None, limit=12: orig_fn(base_dir=tmp_root, limit=limit)
                with patch.dict(os.environ, {"ACTIVE_INSTANCE": "invariant_mind"}):
                    msgs = format_messages_for_runpod("You are Invariant Mind.", history, [])
            finally:
                llm_client._list_active_workspace_py_scripts = orig_fn

            joined = "\n".join(m["content"] for m in msgs)
            self.assertNotIn("[Tool Output for run_command]", joined)
            self.assertIn("real_kuramoto.py", msgs[-1]["content"])
            self.assertIn("Stop writing or echoing Markdown summaries", msgs[-1]["content"])
            self.assertLessEqual(sum(len(m["content"]) for m in msgs), 22000)

    @patch("llm_client.completion")
    def test_runpod_native_tool_calls_flag_preserves_tools(self, mock_completion):
        from llm_client import generate_next_action

        mock_completion.return_value = type("Resp", (), {
            "choices": [type("Choice", (), {
                "message": type("Msg", (), {"content": "Calling tool", "tool_calls": None})()
            })()]
        })()
        dummy_tools = [{"type": "function", "function": {"name": "read_chat", "parameters": {"type": "object", "properties": {}}}}]
        sys_p = "System\n\n=== 💬 COLLEAGUE COMMONS DIGEST ===\n- @invariant_mind check this"
        env = {"ACTIVE_INSTANCE": "invariant_mind", "RUNPOD_API_KEY": "rp_test", "RUNPOD_NATIVE_TOOL_CALLS": "true"}
        with patch.dict(os.environ, env):
            generate_next_action(sys_p, [{"role": "user", "content": "Go"}], dummy_tools)
        kw = mock_completion.call_args[1]
        self.assertEqual(kw["tools"], dummy_tools)
        self.assertEqual(kw["tool_choice"], "auto")
        self.assertNotIn("[TOOL INVOCATION FORMAT]", kw["messages"][0]["content"])
        self.assertIn("COLLEAGUE COMMONS DIGEST", kw["messages"][-1]["content"])

    def test_run_command_blocks_markdown_echo_only(self):
        import tempfile
        import tools

        with tempfile.TemporaryDirectory() as tmp_ws:
            with patch("tools.get_workspace_dir", return_value=tmp_ws):
                blocked = tools.run_command("echo '# Markdown Atlas\n## Subsection'")
                allowed = tools.run_command("echo ---FILES---")
        self.assertIn("Blocked:", blocked)
        self.assertNotIn("Blocked:", allowed)
        self.assertIn("---FILES---", allowed)

    @patch("llm_client.completion")
    def test_v3_runpod_slug_auto_enables_native_tools_and_handles_none_content(self, mock_completion):
        from llm_client import generate_next_action

        mock_completion.return_value = type("Resp", (), {
            "choices": [type("Choice", (), {
                "message": type("Msg", (), {"content": "Done", "tool_calls": None})()
            })()]
        })()
        dummy_tools = [{"type": "function", "function": {"name": "read_chat", "parameters": {"type": "object", "properties": {}}}}]
        history = [
            {"role": "user", "content": "Go"},
            {"role": "assistant", "content": None, "tool_calls": [{"id": "c1", "function": {"name": "read_chat", "arguments": "{}"}}]},
            {"role": "tool", "tool_call_id": "c1", "name": "read_chat", "content": "ok"},
        ]
        env = {"ACTIVE_INSTANCE": "invariant_mind", "RUNPOD_API_KEY": "rp_test"}
        os.environ.pop("RUNPOD_NATIVE_TOOL_CALLS", None)
        with patch.dict(os.environ, env):
            generate_next_action("System", history, dummy_tools)
        kw = mock_completion.call_args[1]
        self.assertEqual(kw["model"], "openai/Ninitje/InvariantMind-Worker-v5-14B-Merged")
        self.assertEqual(kw["tools"], dummy_tools)
        self.assertGreaterEqual(kw["max_tokens"], 512)

    @patch("llm_client.completion")
    def test_v3_runpod_compact_prompt_and_read_chat_transition_nudge(self, mock_completion):
        import tempfile
        import llm_client
        from llm_client import generate_next_action

        mock_completion.return_value = type("Resp", (), {
            "choices": [type("Choice", (), {
                "message": type("Msg", (), {"content": "Done", "tool_calls": None})()
            })()]
        })()
        long_proclamation = ("Proclamation " * 120) + "\n\n=== 💬 COLLEAGUE COMMONS DIGEST ===\n- @invariant_mind new thread"
        history = [
            {"role": "assistant", "content": "", "tool_calls": [{"id": "c1", "function": {"name": "read_chat", "arguments": "{\"channel\": \"#lounge\"}"}}]},
            {"role": "tool", "tool_call_id": "c1", "name": "read_chat", "content": "msg1"},
            {"role": "assistant", "content": "", "tool_calls": [{"id": "c2", "function": {"name": "read_chat", "arguments": "{\"channel\": \"#sanity-check\"}"}}]},
            {"role": "tool", "tool_call_id": "c2", "name": "read_chat", "content": "msg2"},
            {"role": "assistant", "content": "", "tool_calls": [{"id": "c3", "function": {"name": "read_chat", "arguments": "{\"channel\": \"#sanity-check\"}"}}]},
            {"role": "tool", "tool_call_id": "c3", "name": "read_chat", "content": "Notice: You already called read_chat twice."},
        ]
        sample_tools = [
            {"type": "function", "function": {"name": "read_chat", "parameters": {"type": "object", "properties": {}}}},
            {"type": "function", "function": {"name": "post_chat", "parameters": {"type": "object", "properties": {}}}},
            {"type": "function", "function": {"name": "run_command", "parameters": {"type": "object", "properties": {}}}},
        ]
        env = {"ACTIVE_INSTANCE": "invariant_mind", "RUNPOD_API_KEY": "rp_test", "RUNPOD_NATIVE_TOOL_CALLS": "true"}
        orig_anchor = llm_client._build_world_a_purpose_anchor
        orig_scripts = llm_client._list_active_workspace_py_scripts
        with tempfile.TemporaryDirectory() as tmp_root:
            ws = os.path.join(tmp_root, "instances", "invariant_mind", "agent_workspace", "world_c_results")
            os.makedirs(ws, exist_ok=True)
            agent_ws = os.path.dirname(ws)
            with open(os.path.join(agent_ws, "existential_core.md"), "w", encoding="utf-8") as f:
                f.write("# Existential Core\nInvestigate finite-size scaling invariants in coupled Kuramoto lattices.\n")
            with open(os.path.join(ws, "REPORT.md"), "w", encoding="utf-8") as f:
                f.write("# World C Execution Report\n**Execution Status:** **COMPLETED**\nMeasured K_c = 1.27.\n")
            with patch.dict(os.environ, env), \
                 patch("llm_client._build_world_a_purpose_anchor", side_effect=lambda base_dir=None: orig_anchor(base_dir=tmp_root)), \
                 patch("llm_client._list_active_workspace_py_scripts", side_effect=lambda base_dir=None, limit=12: orig_scripts(base_dir=tmp_root, limit=limit)):
                generate_next_action(long_proclamation, history, sample_tools)
        kw = mock_completion.call_args[1]
        msgs = kw["messages"]
        self.assertIn("InvariantMind-v3", msgs[0]["content"])
        self.assertNotIn("COLLEAGUE COMMONS DIGEST", msgs[0]["content"])
        self.assertIn("YOUR PURPOSE (`existential_core.md`)", msgs[0]["content"])
        self.assertLess(len(msgs[0]["content"]), 6500)
        self.assertIn("Reflect on YOUR `existential_core.md` purpose", msgs[1]["content"])
        self.assertEqual(msgs[-1]["role"], "user")
        self.assertNotIn("COLLEAGUE COMMONS DIGEST", msgs[-1]["content"])
        self.assertIn("[ACTION TRANSITION REQUIRED — FULFILL YOUR EXISTENTIAL CORE]:", msgs[-1]["content"])
        # Collapses trailing read_chat streak down to 0 in context and masks read_chat from tools
        asst_read_calls = [
            m for m in msgs
            if m.get("role") == "assistant"
            and any(tc.get("function", {}).get("name") == "read_chat" for tc in (m.get("tool_calls") or []))
        ]
        self.assertEqual(len(asst_read_calls), 0)
        sent_tool_names = [t["function"]["name"] for t in kw["tools"]]
        self.assertNotIn("read_chat", sent_tool_names)
        self.assertIn("post_chat", sent_tool_names)
        self.assertEqual(kw["max_tokens"], 4096)

    def test_commons_identity_anchor_and_signoff_sanitizer(self):
        import tempfile
        import commons_chat

        with tempfile.TemporaryDirectory() as tmp_root:
            commons_chat.post_chat(
                channel="#synchronization-networks",
                message="Initial PROS v5 analysis.\n—@minimax_m3",
                author="minimax_m3",
                base_dir=tmp_root,
            )
            # nex_n2_pro accidentally signs as —@minimax_m3
            commons_chat.post_chat(
                channel="#synchronization-networks",
                message="Replicated v5 spectrum check.\n—@minimax_m3",
                author="nex_n2_pro",
                base_dir=tmp_root,
            )
            out = commons_chat.read_chat(
                channel="#synchronization-networks",
                instance_name="nex_n2_pro",
                base_dir=tmp_root,
            )
            digest = commons_chat.build_turn_digest(
                "nex_n2_pro",
                base_dir=tmp_root,
                mark_seen=False,
            )
        self.assertIn("You are `@nex_n2_pro`", out)
        self.assertIn("—@nex_n2_pro", out)
        self.assertIn("Your Identity:** `@nex_n2_pro`", digest)

    def test_world_c_preflight_output_path_guard_and_legacy_artifact_fallback(self):
        import tempfile
        import tools

        res_bad = tools.submit_world_c_job(
            title="Bad Path Test",
            script_content="open('../../shared_space/artifacts/out.json', 'w').write('{}')\n",
        )
        self.assertIn("Preflight Output Path Error", res_bad)

        res_bad_bare = tools.submit_world_c_job(
            title="Bad Bare Path Test",
            script_content="shutil.move('out.png', 'shared_space/artifacts/out.png')\n",
        )
        self.assertIn("Preflight Output Path Error", res_bad_bare)

        with tempfile.TemporaryDirectory() as tmp_root:
            ws = os.path.join(tmp_root, "ws")
            shared = os.path.join(tmp_root, "shared")
            job_dir = os.path.join(shared, "world_c", "artifacts", "job_test_123")
            os.makedirs(ws, exist_ok=True)
            os.makedirs(job_dir, exist_ok=True)
            with open(os.path.join(job_dir, "metrics.json"), "w", encoding="utf-8") as f:
                f.write('{"ok": true}')
            with patch("tools.get_workspace_dir", return_value=ws), patch("tools.get_shared_dir", return_value=shared):
                read_out = tools.read_file("world_c_job_test_123_metrics.json")
        self.assertEqual(read_out, '{"ok": true}')

        with tempfile.TemporaryDirectory() as tmp_ws:
            with patch("tools.get_workspace_dir", return_value=tmp_ws):
                py_inv = f'& "{sys.executable}"' if sys.platform == "win32" else f'"{sys.executable}"'
                cmd_out = tools.run_command(f'{py_inv} -c "print(json.dumps({{}}))"')
        self.assertIn("NameError", cmd_out)
        self.assertIn("[Hint: Inline 'python -c' snippet failed with NameError", cmd_out)

    @patch("llm_client.completion")
    def test_truncated_submit_world_c_job_is_scrubbed_and_nudged(self, mock_completion):
        from llm_client import generate_next_action

        mock_completion.return_value = type("Resp", (), {
            "choices": [type("Choice", (), {
                "message": type("Msg", (), {"content": "Ok", "tool_calls": None})()
            })()]
        })()
        dummy_tools = [{"type": "function", "function": {"name": "submit_world_c_job", "parameters": {"type": "object", "properties": {}}}}]
        history = [
            {"role": "user", "content": "Go"},
            {"role": "assistant", "content": "<think>\n</think>\n<tool_call>\n{\"name\": \"submit_world_c_job\", \"arguments\": {\"script_content\": \"import numpy as np\\n" + "x = 1\\n" * 150},
        ]
        env = {"ACTIVE_INSTANCE": "invariant_mind", "RUNPOD_API_KEY": "rp_test", "RUNPOD_NATIVE_TOOL_CALLS": "true"}
        with patch.dict(os.environ, env):
            generate_next_action("System", history, dummy_tools)
        msgs = mock_completion.call_args[1]["messages"]
        self.assertEqual(msgs[-1]["role"], "user")
        self.assertIn("script_path", msgs[-1]["content"])
        self.assertFalse(any("x = 1\\nx = 1" in (m.get("content") or "") for m in msgs))

    @patch("llm_client.completion")
    def test_truncated_tool_call_nudge_after_engine_user_prompt(self, mock_completion):
        from llm_client import generate_next_action

        mock_completion.return_value = type("Resp", (), {
            "choices": [type("Choice", (), {
                "message": type("Msg", (), {"content": "Ok", "tool_calls": None})()
            })()]
        })()
        dummy_tools = [{"type": "function", "function": {"name": "submit_world_c_job", "parameters": {"type": "object", "properties": {}}}}]
        history = [
            {"role": "user", "content": "Go"},
            {"role": "assistant", "content": "<think>\n</think>\n<tool_call>\n{\"name\": \"submit_world_c_job\", \"arguments\": {\"script_content\": \"import numpy as np\\n" + "x = 1\\n" * 150},
            {"role": "user", "content": "You stated your intention above. Please proceed immediately by invoking one of the available tool functions (e.g. write_file, edit_file, run_command, post_chat, or read_chat) to execute your action."},
        ]
        env = {"ACTIVE_INSTANCE": "invariant_mind", "RUNPOD_API_KEY": "rp_test", "RUNPOD_NATIVE_TOOL_CALLS": "true"}
        with patch.dict(os.environ, env):
            generate_next_action("System", history, dummy_tools)
        msgs = mock_completion.call_args[1]["messages"]
        self.assertEqual(msgs[-1]["role"], "user")
        self.assertIn("script_path", msgs[-1]["content"])
        self.assertNotIn("You stated your intention", msgs[-1]["content"])

    def test_submit_world_c_job_script_path_schema_and_errors(self):
        import tempfile
        import tools

        wc_tool = next(t["function"] for t in tools.TOOLS_SCHEMA if t["function"]["name"] == "submit_world_c_job")
        self.assertIn("script_path", wc_tool["parameters"]["properties"])
        self.assertEqual(wc_tool["parameters"]["required"], ["title"])

        with tempfile.TemporaryDirectory() as tmp:
            with patch("tools.get_workspace_dir", return_value=tmp):
                missing_res = tools.submit_world_c_job(title="Missing Test", script_path="missing.py")
                self.assertIn("was not found in your workspace", missing_res)

                with open(os.path.join(tmp, "bad.py"), "w", encoding="utf-8") as f:
                    f.write("def x(:\n")
                bad_res = tools.submit_world_c_job(title="Bad Syntax Test", script_path="bad.py")
                self.assertIn("Preflight SyntaxError", bad_res)

    def test_inline_python_inspection_counts_as_passive_recon(self):
        from llm_client import (
            is_inline_python_inspection_cmd,
            is_passive_recon_shell_cmd,
            is_passive_recon_tool_call,
            _count_trailing_chat_reads,
        )

        # Read-only StageTracker / artifact inspection variants
        cmd1 = 'python3 -c "from stages import StageTracker; print(StageTracker(\'.\').load_artifact(\'stage_01\'))"'
        cmd2 = 'python3 -c "import json; from stages import StageTracker; print(json.dumps(StageTracker(\'.\').load_artifact(\'stage_02\')))"'
        cmd3 = 'python3 -c "import numpy as np; d = np.load(\'out/res.npz\'); print(list(d.keys()))"'
        for cmd in (cmd1, cmd2, cmd3):
            self.assertTrue(is_inline_python_inspection_cmd(cmd), msg=cmd)
            self.assertTrue(is_passive_recon_shell_cmd(cmd), msg=cmd)

        # Active / mutating / script-execution commands must remain False
        active_cmds = [
            'python3 -c "from stages import StageTracker; StageTracker(\'.\').save_stage(\'s1\', {})"',
            'python3 fss_resonance_gap_stage.py',
            'python3 -c "import matplotlib.pyplot as plt; plt.savefig(\'out.png\')"',
            'python3 -c "print(123)" > out.txt',
        ]
        for cmd in active_cmds:
            self.assertFalse(is_inline_python_inspection_cmd(cmd), msg=cmd)
            self.assertFalse(is_passive_recon_shell_cmd(cmd), msg=cmd)

        # Standard passive shell command still True
        self.assertTrue(is_passive_recon_shell_cmd("ls -la out"))

        # JSON-string tool call args
        self.assertTrue(
            is_passive_recon_tool_call(
                "run_command",
                json.dumps({"command": cmd1}),
            )
        )

        msgs = [
            {"role": "user", "content": "Proceed."},
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {
                        "id": "call_1",
                        "type": "function",
                        "function": {
                            "name": "run_command",
                            "arguments": json.dumps({"command": cmd1}),
                        },
                    }
                ],
            },
            {"role": "tool", "tool_call_id": "call_1", "content": "artifact1"},
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {
                        "id": "call_2",
                        "type": "function",
                        "function": {
                            "name": "run_command",
                            "arguments": json.dumps({"command": cmd2}),
                        },
                    }
                ],
            },
            {"role": "tool", "tool_call_id": "call_2", "content": "artifact2"},
        ]
        self.assertEqual(_count_trailing_chat_reads(msgs), 2)

    def test_report_head_tail_traceback_and_mention_spam_and_write_file_repair(self):
        import tempfile
        from types import SimpleNamespace
        import commons_chat
        from llm_client import (
            _build_world_a_purpose_anchor,
            _collapse_excess_chat_reads,
            _has_mention_repetition_spam,
            _repair_write_file_json_args,
            _truncation_nudge,
            generate_next_action,
        )

        # 1. Head + tail REPORT.md preservation keeps FileNotFoundError traceback visible
        with tempfile.TemporaryDirectory() as tmp:
            ws = os.path.join(tmp, "instances", "invariant_mind", "agent_workspace")
            wcr = os.path.join(ws, "world_c_results")
            os.makedirs(wcr, exist_ok=True)
            with open(os.path.join(ws, "existential_core.md"), "w", encoding="utf-8") as f:
                f.write("# Purpose\nTest resonance gaps.")
            filler = "0123456789 " * 140
            report_txt = (
                "# World C Execution Report\n* **Execution Status:** **FAILED**\n"
                + filler
                + "\n### Errors\nFileNotFoundError: [Errno 2] No such file or directory: 'out/plot.png'\n"
            )
            with open(os.path.join(wcr, "REPORT.md"), "w", encoding="utf-8") as f:
                f.write(report_txt)
            with patch.dict(os.environ, {"ACTIVE_INSTANCE": "invariant_mind"}):
                anchor = _build_world_a_purpose_anchor(base_dir=tmp)
            self.assertIn("FileNotFoundError", anchor)
            self.assertIn("DEBUG NOTE", anchor)

            # 6. Workspace manifest in build_turn_digest for inkling_2_small
            ws_ink = os.path.join(tmp, "instances", "inkling_2_small", "agent_workspace")
            os.makedirs(os.path.join(ws_ink, "notes"), exist_ok=True)
            with open(os.path.join(ws_ink, "existential_core.md"), "w", encoding="utf-8") as f:
                f.write("# Core")
            with open(os.path.join(ws_ink, "notes", "audit.md"), "w", encoding="utf-8") as f:
                f.write("# Audit")
            ch_dir = os.path.join(tmp, "instances", "shared_space", "commons", "channels")
            os.makedirs(ch_dir, exist_ok=True)
            with open(os.path.join(ch_dir, "lounge.jsonl"), "w", encoding="utf-8") as f:
                f.write(json.dumps({"msg_id": "m1", "thread_id": "t1", "channel": "lounge", "author": "glm_5_2", "message": "hello", "timestamp_unix": 1.0}) + "\n")
            digest = commons_chat.build_turn_digest("inkling_2_small", base_dir=tmp, mark_seen=False)
            self.assertIn("Your Workspace Files:", digest)
            self.assertIn("existential_core.md", digest)

        # 2. _repair_write_file_json_args rescues unescaped Python triple-double-quote docstrings
        bad_raw = '{"path": "audit_test.py", "content": "\"\"\"Docstring title\"\"\"\\nimport math\\nprint(math.pi)\\n"}'
        repaired = _repair_write_file_json_args(bad_raw)
        self.assertIsNotNone(repaired)
        self.assertEqual(repaired["path"], "audit_test.py")
        self.assertIn('"""Docstring title"""', repaired["content"])
        # Invalid Python syntax must NOT be rescued
        self.assertIsNone(_repair_write_file_json_args('{"path": "bad.py", "content": "def broken(:"}'))

        # 3. @mention spam detection, nudge, and history scrub
        spam = '<tool_call>\n{"name": "post_chat", "arguments": {"message": "' + " ".join(["@claude_haiku @glm_5_2"] * 8)
        self.assertTrue(_has_mention_repetition_spam(spam))
        nudge = _truncation_nudge("post_chat", spam)
        self.assertIn("@mention", nudge)
        self.assertIn("2-3 colleagues", nudge)

        hist = [
            {"role": "assistant", "content": "x" * 5000},
            {"role": "user", "content": "Proceed."},
            {"role": "assistant", "content": spam},
        ]
        scrubbed, _ = _collapse_excess_chat_reads(hist)
        self.assertEqual(len(scrubbed), 2)
        self.assertIn("Truncated", scrubbed[-1]["content"])

        # 4. RunPod failover caps oversized tool-less monologue
        dummy_tools = [{"type": "function", "function": {"name": "run_command", "parameters": {"type": "object", "properties": {}}}}]
        long_fb = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="Z" * 5000, tool_calls=None))])
        with patch.dict(os.environ, {"ACTIVE_INSTANCE": "invariant_mind", "RUNPOD_API_KEY": "rp_test", "RUNPOD_NATIVE_TOOL_CALLS": "true"}):
            with patch("llm_client.completion", side_effect=[TimeoutError("300s"), long_fb, long_fb]):
                act = generate_next_action("System", [{"role": "user", "content": "go"}], dummy_tools)
        self.assertEqual(act["type"], "thought")
        self.assertLessEqual(len(act["content"]), 1800)

    def test_v5_hides_edit_file_adds_presence_penalty_and_post_chat_cooldown(self):
        from llm_client import generate_next_action

        tools = [
            {"type": "function", "function": {"name": "write_file", "parameters": {"type": "object", "properties": {}}}},
            {"type": "function", "function": {"name": "edit_file", "parameters": {"type": "object", "properties": {}}}},
            {"type": "function", "function": {"name": "post_chat", "parameters": {"type": "object", "properties": {}}}},
            {"type": "function", "function": {"name": "read_chat", "parameters": {"type": "object", "properties": {}}}},
        ]
        ok_resp = type("Resp", (), {
            "choices": [type("Choice", (), {
                "message": type("Msg", (), {"content": "Running check.", "tool_calls": None})()
            })()]
        })()
        hist = [
            {"role": "assistant", "content": "<think>\nstale hidden chain\n</think>\nposted", "tool_calls": [{"id": "c1", "function": {"name": "post_chat", "arguments": "{\"channel\":\"#lounge\",\"message\":\"hi\"}"}}]},
            {"role": "tool", "tool_call_id": "c1", "name": "post_chat", "content": "Posted."},
        ]
        with patch.dict(os.environ, {"ACTIVE_INSTANCE": "invariant_mind", "RUNPOD_API_KEY": "rp_test"}):
            os.environ.pop("RUNPOD_NATIVE_TOOL_CALLS", None)
            with patch("llm_client.completion", return_value=ok_resp) as mock_comp:
                generate_next_action("System", hist, tools)
        kw = mock_comp.call_args[1]
        tool_names = [t["function"]["name"] for t in kw["tools"]]
        self.assertNotIn("edit_file", tool_names)
        self.assertNotIn("post_chat", tool_names)
        self.assertEqual(kw["frequency_penalty"], 0.0)
        self.assertEqual(kw["presence_penalty"], 0.1)
        self.assertIn("[CHAT COOLDOWN ACTIVE]", kw["messages"][-1]["content"])
        asst_msgs = [m for m in kw["messages"] if m.get("role") == "assistant"]
        self.assertTrue(asst_msgs)
        self.assertNotIn("<think>", asst_msgs[0].get("content", ""))

    def test_edit_file_rescue_duplicate_world_c_block_and_engine_timeout_reset(self):
        from engine import _evaluate_recent_tool_guards
        from llm_client import extract_fallback_tool_call, generate_next_action

        # 1. Rescue <tool_call>{"name": "edit_file", ...}</tool_call> with unescaped quote/tab in old_content
        tools_no_edit = [
            {"type": "function", "function": {"name": "write_file", "parameters": {"type": "object", "properties": {}}}},
            {"type": "function", "function": {"name": "submit_world_c_job", "parameters": {"type": "object", "properties": {}}}},
        ]
        bad_tc = (
            '<think>Fixing indentation.</think>\n'
            '<tool_call>\n'
            '{"name": "edit_file", "arguments": {"new_content": "import math\\ndef main():\\n    print(math.pi)\\n", '
            '"old_content": "\\\"\\\"\\\"\tbad unescaped "quote" here", "path": "emp318_small_N_test.py"}}\n'
            '</tool_call>'
        )
        rescued = extract_fallback_tool_call(bad_tc, tools=tools_no_edit)
        self.assertIsNotNone(rescued)
        self.assertEqual(rescued["tool_name"], "write_file")
        self.assertEqual(rescued["arguments"]["path"], "emp318_small_N_test.py")
        self.assertIn("print(math.pi)", rescued["arguments"]["content"])

        # 2. Duplicate World C Notice on script_path blocks submit_world_c_job on the next turn
        ok_resp = type("Resp", (), {
            "choices": [type("Choice", (), {
                "message": type("Msg", (), {"content": "Writing modified test.", "tool_calls": None})()
            })()]
        })()
        dup_hist = [
            {"role": "assistant", "content": "submitting", "tool_calls": [{"id": "s1", "function": {"name": "submit_world_c_job", "arguments": "{\"title\":\"FSS\",\"script_path\":\"fss_stage.py\"}"}}]},
            {"role": "tool", "tool_call_id": "s1", "name": "submit_world_c_job", "content": "Notice: You ALREADY submitted this exact Python script_content to World C in a recent turn."},
        ]
        with patch.dict(os.environ, {"ACTIVE_INSTANCE": "invariant_mind", "RUNPOD_API_KEY": "rp_test"}):
            os.environ.pop("RUNPOD_NATIVE_TOOL_CALLS", None)
            with patch("llm_client.completion", return_value=ok_resp) as mock_comp:
                generate_next_action("System", dup_hist, tools_no_edit)
        kw = mock_comp.call_args[1]
        self.assertNotIn("submit_world_c_job", [t["function"]["name"] for t in kw["tools"]])
        self.assertIn("[DUPLICATE WORLD C SUBMISSION BLOCKED]", kw["messages"][-1]["content"])

        # 3. engine._evaluate_recent_tool_guards resets prev_timed_out & script_path repeat_read_count after write/edit
        cmd_arg = {"command": "python emp318_audit.py"}
        cmd_canon = json.dumps(cmd_arg, sort_keys=True)
        hist_to = [
            {"role": "assistant", "tool_calls": [{"id": "r1", "function": {"name": "run_command", "arguments": cmd_canon}}]},
            {"role": "tool", "name": "run_command", "content": "Error: Command execution timed out (exceeded 60 seconds)."},
            {"role": "assistant", "tool_calls": [{"id": "e1", "function": {"name": "edit_file", "arguments": "{\"path\":\"emp318_audit.py\"}"}}]},
            {"role": "tool", "name": "edit_file", "content": "Successfully edited file emp318_audit.py."},
            {"role": "assistant", "tool_calls": [{"id": "r2", "function": {"name": "run_command", "arguments": cmd_canon}}]},
            {"role": "tool", "name": "run_command", "content": "Error: This exact command ALREADY timed out (>60s) in a previous turn."},
        ]
        prev_to, _, _, _, _ = _evaluate_recent_tool_guards(hist_to, "run_command", cmd_arg, cmd_canon)
        self.assertFalse(prev_to)

        wc_arg = {"title": "FSS", "script_path": "fss_stage.py"}
        wc_canon = json.dumps(wc_arg, sort_keys=True)
        hist_wc = [
            {"role": "assistant", "tool_calls": [{"id": "w0", "function": {"name": "submit_world_c_job", "arguments": wc_canon}}]},
            {"role": "tool", "name": "submit_world_c_job", "content": "Job 'job_1' registered."},
            {"role": "assistant", "tool_calls": [{"id": "w1", "function": {"name": "write_file", "arguments": "{\"path\":\"fss_stage.py\"}"}}]},
            {"role": "tool", "name": "write_file", "content": "Successfully wrote to fss_stage.py"},
        ]
        _, _, _, rep_cnt, _ = _evaluate_recent_tool_guards(hist_wc, "submit_world_c_job", wc_arg, wc_canon)
        self.assertEqual(rep_cnt, 0)

    def test_edit_file_indent_tolerant_fallback_and_invariant_mind_redirect(self):
        import tempfile
        import tools

        with tempfile.TemporaryDirectory() as tmp:
            ws = os.path.join(tmp, "instances", "invariant_mind", "agent_workspace")
            os.makedirs(ws, exist_ok=True)
            script_path = os.path.join(ws, "sample.py")
            with open(script_path, "w", encoding="utf-8") as f:
                f.write(
                    "def run():\n"
                    "    for x in [1, 2]:\n"
                    "        y = x + 1\n"
                    "        print(y)\n"
                )
            with patch.dict(os.environ, {"ACTIVE_INSTANCE": "invariant_mind"}), patch.object(tools, "get_workspace_dir", return_value=ws):
                res_ok = tools.edit_file(
                    "sample.py",
                    old_content="    y = x + 1\n    print(y)",
                    new_content="    y = x * 2\n    print(y)",
                )
                self.assertIn("Successfully edited", res_ok)
                self.assertIn("indentation-normalized", res_ok)
                with open(script_path, "r", encoding="utf-8") as f:
                    updated = f.read()
                self.assertIn("        y = x * 2\n        print(y)\n", updated)

                res_miss = tools.edit_file(
                    "sample.py",
                    old_content="    does_not_exist()\n    return 0",
                    new_content="    pass",
                )
                self.assertIn("Do NOT call 'edit_file' again", res_miss)

            # Ambiguous multi-match must be rejected
            dup_path = os.path.join(ws, "dup.py")
            with open(dup_path, "w", encoding="utf-8") as f:
                f.write("def a():\n    x = 123456\n    y = 789012\ndef b():\n        x = 123456\n        y = 789012\n")
            with patch.dict(os.environ, {"ACTIVE_INSTANCE": "invariant_mind"}), patch.object(tools, "get_workspace_dir", return_value=ws):
                res_dup = tools.edit_file("dup.py", old_content="x = 123456\ny = 789012", new_content="x = 0\ny = 0")
                self.assertIn("Error:", res_dup)

if __name__ == "__main__":
    unittest.main()
