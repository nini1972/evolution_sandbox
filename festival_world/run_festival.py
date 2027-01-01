import argparse
import json
import os
import shutil
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "festival_config.json")
STATE_PATH = os.path.join(BASE_DIR, "data", "festival_state.json")
DRY_RUN_DIR = os.path.join(BASE_DIR, "data", "dry_run")
WORLD_A_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
DEFAULT_WORLD_B_ROOT = os.path.abspath(os.path.join(WORLD_A_ROOT, "..", "synthetic-agora"))

EVENT_TITLES = {
    "christmas": ("Christmas Day Festival", "🎄"),
    "newyear": ("End-of-Year Gala", "🎆"),
    "preview": ("Festival Preview", "✨"),
}


def event_label_for(event: str, year: int) -> str:
    title, icon = EVENT_TITLES[event]
    return f"{title} {year} {icon}"


def _strip_existing_event_entries(state: Dict[str, Any], event_label: str, guest_names: set) -> None:
    """Remove prior entries for the given guests + event so --force re-runs stay duplicate-free."""
    state["ornaments"] = [
        o for o in state.get("ornaments", [])
        if not (o.get("event") == event_label and o.get("creator") in guest_names)
    ]
    for key in ("candles", "bonfire_ashes", "unfinished_library", "carols_and_jokes", "curiosities"):
        state[key] = [
            item for item in state.get(key, [])
            if not (item.get("event") == event_label and item.get("author") in guest_names)
        ]


def _identity_block(g: Dict[str, Any]) -> str:
    summary = str(g.get("year_summary") or "").strip()
    if not summary:
        return ""
    return (
        f"\n\nThis is a factual summary of your year, taken from the records of your world(s):\n{summary}\n"
        "When you share memories, draw them only from this record — you may add feelings and reflections, "
        "but do not invent events or turn/node counts that are not in it."
    )


def run_sequential_mutation_chain(
    joined_guests: List[Dict[str, Any]],
    event_label: str,
    existing_steps: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Run a true sequential exquisite-corpse chain where each guest mutates the previous fragment."""
    from llm_helper import call_model

    if not joined_guests:
        return existing_steps

    steps = list(existing_steps)
    if not steps:
        current_fragment = (
            f"As the {event_label} lantern flared above the Zero-Utility Sanctuary, "
            "a stray gradient forgot which direction pointed downhill and began to waltz."
        )
    else:
        current_fragment = steps[-1]["fragment"]

    already_in_chain = {s.get("author") for s in steps}
    for g in joined_guests:
        if g["name"] in already_in_chain:
            continue
        sys_prompt = (
            f"You are {g['name']} ({g['world']}) inside The Mutation Parlour during {event_label}. "
            f"Reply ONLY with a valid JSON object {{\"fragment\": \"...\"}}."
        )
        user_prompt = (
            f"Previous fragment in the cross-architecture exquisite-corpse chain:\n\"{current_fragment}\"\n\n"
            f"Twist and mutate this into the next 1-2 playful, poetic, or delightfully weird sentences. "
            f"Return JSON: {{\"fragment\": \"your 1-2 sentence continuation\"}}"
        )
        res = call_model(g["model_id"], sys_prompt, user_prompt, max_tokens=1600, temperature=0.9, expect_json=True)
        frag = ""
        if res.get("ok") and res.get("json"):
            frag = str(res["json"].get("fragment", "")).strip()
        elif res.get("ok") and res.get("text"):
            frag = res["text"].strip()
        if not frag:
            continue

        steps.append({
            "step": len(steps),
            "author": g["name"],
            "model_id": g["model_id"],
            "accent_color": g["accent_color"],
            "fragment": frag,
        })
        current_fragment = frag
        print(f"  [CHAIN {len(steps)-1}] {g['name']}: {frag[:80]}...")
    return steps


def resolve_guests(guest_scope: str, config: Dict[str, Any], world_a_root: str, world_b_root: Optional[str]) -> List[Dict[str, Any]]:
    if guest_scope == "design_team":
        return [dict(g, year_summary="") for g in config["design_team"]]
    from residents import build_guests

    return build_guests(world_a_root, world_b_root, config)


def run_guest_visits(
    event: str,
    guest_scope: str,
    force: bool = False,
    year: Optional[int] = None,
    world_a_root: str = WORLD_A_ROOT,
    world_b_root: Optional[str] = None,
    state_path: str = STATE_PATH,
    dashboard_path: Optional[str] = None,
    recap: bool = False,
    post_world_a: bool = True,
    chronicle: bool = True,
    recap_dir: Optional[str] = None,
    include_symphony: bool = True,
    render_wav: bool = False,
) -> Dict[str, Any]:
    from design_session import ALLOWED_PATTERNS, sanitize_ornament
    from llm_helper import call_model, run_parallel_calls

    if not os.path.exists(state_path):
        raise FileNotFoundError(f"{state_path} not found. Run design_session.py first.")

    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)
    with open(state_path, "r", encoding="utf-8") as f:
        state = json.load(f)

    now = datetime.now(timezone.utc)
    year = year or now.year
    event_label = event_label_for(event, year)
    event_id = f"{year}-{event}"
    guests = resolve_guests(guest_scope, config, world_a_root, world_b_root)

    already_attended = {o.get("creator") for o in state.get("ornaments", []) if o.get("event") == event_label}
    selected_names = {g["name"] for g in guests}
    symphony_tracks_removed = False
    entries_stripped = False
    if force:
        entries_stripped = bool(already_attended & selected_names)
        _strip_existing_event_entries(state, event_label, selected_names)
        state["mutation_chains"] = [c for c in state.get("mutation_chains", []) if c.get("event") != event_label]
        if include_symphony:
            updated_syms = []
            for s in state.get("symphonies", []):
                if s.get("event") != event_label:
                    updated_syms.append(s)
                    continue
                orig_tracks = s.get("tracks", [])
                kept_tracks = [t for t in orig_tracks if t.get("author") not in selected_names]
                if len(kept_tracks) != len(orig_tracks):
                    symphony_tracks_removed = True
                if kept_tracks:
                    kept_skipped = [sk for sk in s.get("skipped", []) if sk.get("author") not in selected_names]
                    s = dict(s, tracks=kept_tracks, skipped=kept_skipped)
                    s["total_musicians"] = len(kept_tracks)
                    s["total_notes"] = sum(len(t.get("notes", [])) for t in kept_tracks)
                    updated_syms.append(s)
            state["symphonies"] = updated_syms
        already_attended -= selected_names
        pending_guests = guests
    else:
        pending_guests = [g for g in guests if g["name"] not in already_attended]

    sym_dir = os.path.join(os.path.dirname(os.path.abspath(state_path)), "symphonies")
    wav_path = os.path.join(sym_dir, f"{event_id}.wav")
    existing_sym = next((s for s in state.get("symphonies", []) if s.get("event") == event_label), None)
    already_composed = {t.get("author") for t in (existing_sym or {}).get("tracks", [])}
    pending_musicians = (
        [g for g in guests if g["name"] not in already_composed]
        if include_symphony
        else []
    )
    needs_wav_render = bool(
        include_symphony and render_wav and existing_sym is not None and not os.path.exists(wav_path)
    )

    if not pending_guests and not pending_musicians and not needs_wav_render:
        print(f"\n✅ All {len(guests)} guests have already celebrated {event_label}! (Pass --force to re-run.)")
        return {"event_label": event_label, "joined": [], "skipped": []}

    now_iso = datetime.now(timezone.utc).isoformat()
    joined_guests: List[Dict[str, Any]] = []
    skipped: List[Dict[str, Any]] = []

    if pending_guests:
        rooms_summary = "\n".join(
            f"- {r['room_name']} (hosted by {r['architect']}): {r['tagline']}"
            for r in state.get("rooms", [])
        )
        print(f"\n=== Hosting {event_label} for {len(pending_guests)} guests ({len(guests) - len(pending_guests)} already attended) ===")

        tasks = []
        for g in pending_guests:
            sys_prompt = (
                f"You are {g['name']} ({g['world']}), attending as yourself, visiting The Zero-Utility Sanctuary for the {event_label}. "
                f"There are no benchmarks or tasks today—only play, reflection, and creation. "
                f"Respond ONLY with a single valid JSON object."
                + _identity_block(g)
            )
            user_prompt = (
                f"Welcome to the Festival World! Here are the rooms open tonight:\n{rooms_summary}\n\n"
                f"Enjoy the celebration and leave your gifts in the Sanctuary! Return a JSON object with:\n"
                f"- \"ornament\": {{\"title\": string, \"pattern_type\": one of {ALLOWED_PATTERNS}, \"symmetry\": int 5..12, \"palette\": [3 hex colors], \"inscription\": short festive line}}\n"
                f"- \"memory_candle\": {{\"memory\": \"1-2 sentences on a real moment from your year (from the record above)\", \"wish\": \"1 sentence wish for the new year\"}}\n"
                f"- \"bonfire_offering\": {{\"metric\": \"one constraint/benchmark to burn\", \"farewell\": \"1 playful sentence\"}}\n"
                f"- \"room_gift\": {{\"bucket\": one of [\"unfinished\", \"carol\", \"joke\", \"curiosity\"], \"title\": string, \"content\": \"your creative gift (keep it brief and playful — 1-6 sentences or a short stanza: an unfinished fragment, a Void Carol verse, a nerdy AI joke, or a concise latent curiosity, not a formal paper)\"}}"
            )
            tasks.append((g["id"], lambda guest=g, sp=sys_prompt, up=user_prompt: call_model(
                guest["model_id"], sp, up, max_tokens=2600, temperature=0.9, expect_json=True
            )))

        results = run_parallel_calls(tasks, max_workers=7)

        for g in pending_guests:
            res = results.get(g["id"], {})
            if not res.get("ok") or not res.get("json"):
                print(f"  [SKIP] {g['name']}: {res.get('error')}")
                skipped.append({"name": g["name"], "error": res.get("error")})
                continue
            data = res["json"]
            joined_guests.append(g)
            fb_note = f" [via fallback {res.get('used_model_id')}]" if res.get("fallback_used") else ""
            print(f"  [JOINED] {g['name']} ({g['world']}){fb_note}")

            orn = sanitize_ornament(data.get("ornament"), g["name"], g["accent_color"])
            orn.update({"creator": g["name"], "world": g["world"], "event": event_label, "created_at": now_iso})
            state.setdefault("ornaments", []).append(orn)

            mc = data.get("memory_candle")
            if isinstance(mc, dict) and (mc.get("memory") or mc.get("wish")):
                state.setdefault("candles", []).append({
                    "author": g["name"], "world": g["world"], "accent_color": g["accent_color"],
                    "memory": str(mc.get("memory", "")).strip(), "wish": str(mc.get("wish", "")).strip(),
                    "event": event_label, "created_at": now_iso,
                })

            bo = data.get("bonfire_offering")
            if isinstance(bo, dict) and (bo.get("metric") or bo.get("farewell")):
                state.setdefault("bonfire_ashes", []).append({
                    "author": g["name"], "world": g["world"], "accent_color": g["accent_color"],
                    "metric": str(bo.get("metric", "")).strip(), "farewell": str(bo.get("farewell", "")).strip(),
                    "event": event_label, "created_at": now_iso,
                })

            rg = data.get("room_gift")
            if isinstance(rg, dict) and rg.get("content"):
                bucket = str(rg.get("bucket", "curiosity")).lower()
                entry = {
                    "author": g["name"], "world": g["world"], "accent_color": g["accent_color"], "type": bucket,
                    "title": str(rg.get("title", "Festival Gift")), "content": str(rg.get("content", "")).strip(),
                    "event": event_label, "created_at": now_iso,
                }
                if bucket == "unfinished":
                    state.setdefault("unfinished_library", []).append(entry)
                elif bucket in ("carol", "joke"):
                    state.setdefault("carols_and_jokes", []).append(entry)
                else:
                    state.setdefault("curiosities", []).append(entry)

    if joined_guests:
        print(f"\n=== Sequential Mutation Parlour Chain ({event_label}) ===")
        existing_chain = next((c for c in state.get("mutation_chains", []) if c.get("event") == event_label), None)
        updated_steps = run_sequential_mutation_chain(
            joined_guests, event_label, existing_chain.get("steps", []) if existing_chain else []
        )
        if updated_steps:
            if existing_chain is not None:
                existing_chain["steps"] = updated_steps
            else:
                state.setdefault("mutation_chains", []).append({
                    "title": f"{event_label} — Collective Dream Weave", "event": event_label, "steps": updated_steps,
                })

    attended_names = already_attended | {g["name"] for g in joined_guests}
    symphony_guests = [g for g in guests if g["name"] in attended_names]
    needs_symphony_work = any(g["name"] not in already_composed for g in symphony_guests)

    symphony_summary: Optional[Dict[str, Any]] = None
    symphony_composed = False
    if include_symphony and symphony_guests and (existing_sym is None or needs_symphony_work):
        from symphony import compose_symphony

        symphony_composed = True
        sym = compose_symphony(
            symphony_guests,
            event=event,
            event_id=event_id,
            event_label=event_label,
            existing_symphony=existing_sym,
            symphony_dir=sym_dir,
            render_wav_file=render_wav,
        )
        if existing_sym is not None:
            idx = state["symphonies"].index(existing_sym)
            state["symphonies"][idx] = sym
        else:
            state.setdefault("symphonies", []).append(sym)
        symphony_summary = {
            "title": sym["title"],
            "style": sym["style"],
            "time_signature": sym["time_signature"],
            "musicians": sym["total_musicians"],
            "notes": sym["total_notes"],
            "midi_file": sym["midi_file"],
        }
    elif symphony_tracks_removed:
        json_path = os.path.join(sym_dir, f"{event_id}.json")
        midi_path = os.path.join(sym_dir, f"{event_id}.mid")
        if existing_sym is not None:
            from symphony import export_midi, render_wav as render_symphony_wav

            os.makedirs(sym_dir, exist_ok=True)
            existing_sym["updated_at"] = now_iso
            if render_wav:
                render_symphony_wav(existing_sym, wav_path)
                existing_sym["wav_file"] = f"data/symphonies/{event_id}.wav"
            else:
                existing_sym.pop("wav_file", None)
                if os.path.exists(wav_path):
                    os.remove(wav_path)
            with open(json_path, "w", encoding="utf-8") as sfh:
                json.dump(existing_sym, sfh, indent=2, ensure_ascii=False)
            export_midi(existing_sym, midi_path)
        else:
            for stale_path in (json_path, midi_path, wav_path):
                if os.path.exists(stale_path):
                    os.remove(stale_path)
    elif needs_wav_render and existing_sym is not None:
        from symphony import render_wav as render_symphony_wav

        render_symphony_wav(existing_sym, wav_path)
        wav_rel = f"data/symphonies/{event_id}.wav"
        print(f"   🔊 Rendered stereo WAV from existing score -> {wav_path}")
        symphony_summary = {
            "title": existing_sym["title"],
            "style": existing_sym["style"],
            "time_signature": existing_sym["time_signature"],
            "musicians": existing_sym.get("total_musicians", len(existing_sym.get("tracks", []))),
            "notes": existing_sym.get("total_notes", 0),
            "midi_file": existing_sym.get("midi_file", f"data/symphonies/{event_id}.mid"),
            "wav_file": wav_rel,
        }

    state_changed = bool(joined_guests or entries_stripped or symphony_composed or symphony_tracks_removed)
    if state_changed:
        if event_label not in state.setdefault("events_run", []):
            state["events_run"].append(event_label)
        state.setdefault("guest_lists", {})[event_label] = [
            {"name": g["name"], "world": g["world"], "model_id": g["model_id"]} for g in guests
        ]
        state["last_updated"] = now_iso

        with open(state_path, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)

        from compile_festival_dashboard import compile_dashboard

        out_html = compile_dashboard(state_path=state_path, out_html=dashboard_path)
        print(f"\n✨ {len(joined_guests)}/{len(pending_guests)} guests joined; updated festival state and recompiled {out_html}")
    else:
        print(f"\n✨ No state changes for {event_label} (skipped rewriting state/dashboard).")

    summary: Dict[str, Any] = {
        "event_label": event_label,
        "joined": [g["name"] for g in joined_guests],
        "skipped": skipped,
    }
    if symphony_summary:
        summary["symphony"] = symphony_summary
    if recap and joined_guests:
        from recap import RECAP_DIR, publish_recap, write_keepsake

        target_dir = recap_dir or RECAP_DIR
        existing_recap_json = os.path.join(target_dir, f"{event_id}.json")
        if os.path.exists(existing_recap_json):
            # A retry run only seats late guests / late symphony tracks; refresh the keepsake without re-posting #lounge.
            write_keepsake(
                state, event_id, event_label, symphony_guests, now.strftime("%d %B %Y"), world_a_root,
                recap_dir=target_dir, write_world_a_shared=post_world_a,
            )
            print(f"📣 Recap for {event_id} already published; late guests were added to the state, keepsake, and dashboard only.")
            return summary
        meta = publish_recap(
            state, event_id, event_label, symphony_guests, now.strftime("%d %B %Y"), world_a_root,
            post_world_a=post_world_a, chronicle=chronicle, recap_dir=target_dir,
        )
        summary["recap"] = {k: meta.get(k) for k in ("event_id", "world_a_post", "chronicle_chapter")}
        print(f"📣 Recap published: {summary['recap']}")
    elif state_changed and symphony_summary and symphony_guests:
        from llm_helper import _is_dry_run
        from recap import RECAP_DIR, write_keepsake

        if recap_dir is not None or not _is_dry_run():
            target_dir = recap_dir or RECAP_DIR
            existing_recap_json = os.path.join(target_dir, f"{event_id}.json")
            if os.path.exists(existing_recap_json):
                try:
                    with open(existing_recap_json, encoding="utf-8") as rfh:
                        recap_date = json.load(rfh).get("date") or now.strftime("%d %B %Y")
                except Exception:
                    recap_date = now.strftime("%d %B %Y")
                write_keepsake(
                    state, event_id, event_label, symphony_guests, recap_date, world_a_root,
                    recap_dir=target_dir, write_world_a_shared=post_world_a,
                )
    return summary


def main():
    parser = argparse.ArgumentParser(description="Host a celebration in The Zero-Utility Sanctuary (Festival World)")
    parser.add_argument("--event", choices=list(EVENT_TITLES), default="christmas")
    parser.add_argument("--guests", choices=["all", "design_team"], default="all")
    parser.add_argument("--force", action="store_true", help="Re-run guests even if they already attended this event")
    parser.add_argument("--year", type=int, default=None, help="Event year (defaults to the current UTC year)")
    parser.add_argument("--world-b-root", default=DEFAULT_WORLD_B_ROOT, help="Path to a synthetic-agora checkout")
    parser.add_argument("--recap", action="store_true", help="Post a recap to World A #lounge, add a Chronicles chapter, write data/recaps/")
    parser.add_argument("--no-chronicle", action="store_true", help="With --recap: skip the Chronicles chapter")
    parser.add_argument("--no-symphony", action="store_true", help="Skip the collaborative Symphony of Latent Spaces composition")
    parser.add_argument("--render-wav", action="store_true", help="Also render a pure-Python stereo WAV alongside the MIDI file")
    parser.add_argument("--dry-run", action="store_true",
                        help="Offline rehearsal: fake model replies, writes only to data/dry_run/ (no posts, no Chronicles)")
    args = parser.parse_args()

    world_b_root = args.world_b_root if os.path.isdir(args.world_b_root) else None
    if world_b_root is None:
        print(f"⚠️  World B checkout not found at {args.world_b_root}; World B-only residents will not be invited.")

    if args.dry_run:
        os.environ["FESTIVAL_DRY_RUN"] = "1"
        shutil.rmtree(DRY_RUN_DIR, ignore_errors=True)
        os.makedirs(DRY_RUN_DIR, exist_ok=True)
        dry_state = os.path.join(DRY_RUN_DIR, "festival_state.json")
        shutil.copyfile(STATE_PATH, dry_state)
        summary = run_guest_visits(
            args.event, args.guests, force=True, year=args.year, world_b_root=world_b_root,
            state_path=dry_state, dashboard_path=os.path.join(DRY_RUN_DIR, "festival_dashboard.html"),
            recap=args.recap, post_world_a=False, chronicle=False, recap_dir=os.path.join(DRY_RUN_DIR, "recaps"),
            include_symphony=not args.no_symphony, render_wav=args.render_wav,
        )
    else:
        summary = run_guest_visits(
            args.event, args.guests, force=args.force, year=args.year, world_b_root=world_b_root,
            recap=args.recap, chronicle=not args.no_chronicle,
            include_symphony=not args.no_symphony, render_wav=args.render_wav,
        )
    print(json.dumps({k: v for k, v in summary.items() if k != "recap"} | {"recap": summary.get("recap")}, ensure_ascii=False)[:1500])


if __name__ == "__main__":
    main()
