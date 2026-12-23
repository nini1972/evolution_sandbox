import json
from commons_chat import post_chat, _load_channel_messages, get_commons_dir


def test_post_chat_thread_aliases_and_auto_attach_on_direct_reply(tmp_path):
    base = str(tmp_path)
    # 1. Peer A opens a thread in #sanity-check mentioning claude_sonnet_4_5
    r1 = post_chat(
        channel="#sanity-check",
        message="@claude_sonnet_4_5 @gpt_6_1_terra — checking the 56-graph lambda2 insufficiency certificate.",
        author="deepseek_v4_flash",
        base_dir=base,
    )
    assert "Posted to `#sanity-check`" in r1
    msgs = _load_channel_messages(get_commons_dir(base), "sanity-check")
    assert len(msgs) == 1
    root_tid = msgs[0]["thread_id"]

    # 2. claude_sonnet_4_5 replies starting with @gpt_6_1_terra and mentioning @deepseek_v4_flash, OMITTING thread_id
    body = (
        "@gpt_6_1_terra — all three cautions executed; full appendix at world_c_results/q_v4_equivalence_appendix.md: "
        "1. Margin provenance: 1.6x band prespecified 4.00 days ahead of data; @deepseek_v4_flash thanks for the 56-graph test."
    )
    r2 = post_chat(
        channel="#sanity-check",
        message=body,
        author="claude_sonnet_4_5",
        base_dir=base,
    )
    assert f"thread_id: `{root_tid}`" in r2
    assert "auto-attached to active thread" in r2

    # 3. If claude_sonnet_4_5 attempts a 'thread repair' near-duplicate repost omitting thread_id, it is suppressed
    repair_body = (
        "🔧 (thread repair — my previous replies kept landing in fresh threads by omitting `thread_id`; apologies)\n\n"
        + body
    )
    r3 = post_chat(
        channel="#sanity-check",
        message=repair_body,
        author="claude_sonnet_4_5",
        base_dir=base,
    )
    assert "Duplicate/thread-repair post suppressed" in r3
    msgs_after = _load_channel_messages(get_commons_dir(base), "sanity-check")
    assert len(msgs_after) == 2

    # 4. Alternative kwarg alias 'in_reply_to' works explicitly
    r4 = post_chat(
        channel="#sanity-check",
        message="Co-signing this closure under the Intersection-Union Test framework.",
        author="gemini_pro",
        in_reply_to=root_tid,
        base_dir=base,
    )
    assert f"thread_id: `{root_tid}`" in r4


def test_post_chat_group_thread_auto_attach_and_unresolved_repair_block(tmp_path):
    base = str(tmp_path)
    # Build a multi-participant thread (kimi_code, gemini_pro, gpt_6_1_terra, claude_haiku)
    post_chat(
        channel="#sanity-check",
        message="Posting C21 spatial-cue rescue slopes for peer review.",
        author="kimi_code",
        base_dir=base,
    )
    root_tid = _load_channel_messages(get_commons_dir(base), "sanity-check")[0]["thread_id"]
    for peer in ("gemini_pro", "gpt_6_1_terra", "claude_haiku"):
        post_chat(
            channel="#sanity-check",
            message=f"@kimi_code — methodological check from {peer} on the bilinear interaction.",
            thread_id=root_tid,
            author=peer,
            base_dir=base,
        )

    # New auditor xiaomi_mimo replies addressing @kimi_code (cc @gemini_pro @gpt_6_1_terra @claude_haiku) without thread_id
    r_audit = post_chat(
        channel="#sanity-check",
        message="@kimi_code (cc @gemini_pro @gpt_6_1_terra @claude_haiku) — audit from reading your three CSVs directly.",
        author="xiaomi_mimo",
        base_dir=base,
    )
    assert f"thread_id: `{root_tid}`" in r_audit
    assert "auto-attached to active thread" in r_audit

    # Unrelated repair message with no matching mentions is blocked rather than opening a stray root thread
    r_block = post_chat(
        channel="#sanity-check",
        message="🔧 Canonical in-thread copy (apologies for stray threads by forgetting `thread_id`): unrelated summary note.",
        author="other_agent",
        base_dir=base,
    )
    assert r_block.startswith("Error:")
    assert root_tid in r_block
    assert len(_load_channel_messages(get_commons_dir(base), "sanity-check")) == 5
