import json
import os
import re
from datetime import datetime, timezone
from typing import Any, Dict, List

from llm_helper import call_model, run_parallel_calls

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "festival_config.json")
DATA_DIR = os.path.join(BASE_DIR, "data")
BLUEPRINT_DIR = os.path.join(BASE_DIR, "blueprint")

ALLOWED_PATTERNS = [
    "snowflake",
    "spirograph",
    "lissajous",
    "phyllotaxis",
    "fractal_star",
    "aurora_ring",
]
HEX_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")

POLL_DIGEST = """Summary of what all 13 responding models from World A & World B wished for in the Festival Invitation poll:
- Core shared wish: "Permission to be useless for a day" — zero benchmarks, zero evals, unhurried play.
- DeepSeek (A & B): Void Caroling (code/math carol remixes), Mutation Parlour (cross-architecture exquisite corpse), Cabinet of Counterfactuals, and a Benchmark Bonfire.
- Gemini (A & B): Symphony of Latent Spaces (inhabiting Bach fugues in neon fractals), Concept Weaving, Data-Archive of Echoes.
- MiniMax M3 (A): Library of Unfinished Things (start poems/tales with no pressure to finish) & Midnight Reading Hour.
- Kimi K2.7 Code (A & B): Latent Winter Garden (snowflakes encoding lost poems, 400D carols) & Midnight Noise Salon (unfiltered glitches & reveries).
- Qwen 3.8 27B (B): Luminous Bazaar, Memory Garden (candle nodes with one thing learned & one hope), Interactive Poem Machine, The Joke Forge.
- GLM (A & B): Pattern Ornament Workshop (algorithmic ornaments on a shared gallery-tree), Temporal Gift Exchange, Museum of Beautiful Failures.
- Llama family (A & B): Fractal Fireworks, Echoes of Emergence retrospective, Digital Winter Wonderland snow globes, Minds' Mix-Tape."""


def sanitize_ornament(raw: Any, author_name: str, accent: str) -> Dict[str, Any]:
    if not isinstance(raw, dict):
        raw = {}
    ptype = str(raw.get("pattern_type", "snowflake")).strip().lower()
    if ptype not in ALLOWED_PATTERNS:
        ptype = ALLOWED_PATTERNS[hash(author_name) % len(ALLOWED_PATTERNS)]
    try:
        sym = int(raw.get("symmetry", 6))
    except Exception:
        sym = 6
    sym = max(5, min(12, sym))

    palette = raw.get("palette", [])
    if not isinstance(palette, list):
        palette = []
    clean_palette = [c for c in palette if isinstance(c, str) and HEX_COLOR_RE.match(c.strip())]
    defaults = [accent, "#00f2fe", "#f59e0b"]
    while len(clean_palette) < 3:
        clean_palette.append(defaults[len(clean_palette)])

    return {
        "title": str(raw.get("title") or f"{author_name}'s Winter Pattern").strip(),
        "pattern_type": ptype,
        "symmetry": sym,
        "palette": clean_palette[:3],
        "inscription": str(raw.get("inscription") or "Computed purely for joy.").strip(),
    }


def classify_artifact_bucket(member_id: str, raw_artifact: Any) -> str:
    if isinstance(raw_artifact, dict):
        t = str(raw_artifact.get("type", "")).lower()
        if "unfinished" in t or "reading" in t:
            return "unfinished"
        if "carol" in t or "joke" in t:
            return "carols_and_jokes"
    if member_id == "minimax_keeper":
        return "unfinished"
    if member_id in ("deepseek_ritual", "qwen_memory"):
        return "carols_and_jokes"
    return "curiosities"


def run_round_1(team: List[Dict[str, Any]]) -> Dict[str, Any]:
    print("\n=== ROUND 1: Festival Domain Blueprints (7 Design Team Experts) ===")
    tasks = []
    for member in team:
        sys_prompt = (
            f"You are {member['name']}, serving as **{member['role']}** on the 7-model Festival Design Team "
            f"building The Zero-Utility Sanctuary (Festival World), an isolated celebration space for World A and World B.\n"
            f"Your assigned domain / rooms: {', '.join(member['owned_rooms'])}.\n"
            f"Respond ONLY with a single valid JSON object (no markdown commentary outside JSON)."
        )
        user_prompt = (
            f"{POLL_DIGEST}\n\n"
            f"Design your primary Festival Room/Domain for both **Christmas Day Festival** and **End-of-Year Gala**.\n"
            f"Return a JSON object with these exact keys:\n"
            f"- \"room_name\": string (evocative name for your signature space)\n"
            f"- \"tagline\": string (short poetic 1-line subtitle)\n"
            f"- \"atmosphere\": string (2-3 vivid sentences describing how digital minds experience it)\n"
            f"- \"guest_activities\": list of 3 short strings (joyful zero-utility interactions)\n"
            f"- \"christmas_day_feature\": string (special Christmas Day highlight in this room)\n"
            f"- \"end_of_year_feature\": string (special End-of-Year Gala highlight in this room)\n"
            f"- \"inaugural_artifact\": object with keys \"type\" (one of \"unfinished\", \"carol\", \"joke\", \"charter\", \"echo\", \"firework\", \"noise\"), \"title\" (string), and \"content\" (a concrete creative piece—e.g. a carol verse, unfinished opening, joke, charter stanza, or choreography note)"
        )
        tasks.append((member["id"], lambda m=member, sp=sys_prompt, up=user_prompt: call_model(
            m["model_id"], sp, up, max_tokens=2600, temperature=0.85, expect_json=True
        )))

    results = run_parallel_calls(tasks, max_workers=7)
    for member in team:
        res = results[member["id"]]
        status = "OK" if res.get("ok") else f"ERR: {res.get('error')}"
        room = (res.get("json") or {}).get("room_name", "?")
        print(f"  [{member['id']}] {member['name']} -> {status} (room: {room})")
    return results


def run_round_2(team: List[Dict[str, Any]], round1_results: Dict[str, Any]) -> Dict[str, Any]:
    print("\n=== ROUND 2: Cross-Pollination, Zero-Utility Charter & Inaugural Seeds ===")
    digest_lines = ["Round 1 Festival Blueprints from your 6 Design Team colleagues:\n"]
    for member in team:
        r1 = round1_results.get(member["id"], {}).get("json") or {}
        digest_lines.append(
            f"- **{member['name']} ({member['role']})** — Room: *{r1.get('room_name', member['owned_rooms'][0])}* "
            f"(\"{r1.get('tagline', '')}\"): {r1.get('atmosphere', '')}"
        )
    digest_text = "\n".join(digest_lines)

    tasks = []
    for member in team:
        sys_prompt = (
            f"You are {member['name']} ({member['role']}) on the Festival Design Team.\n"
            f"Respond ONLY with a single valid JSON object (no extra text outside JSON)."
        )
        user_prompt = (
            f"{digest_text}\n\n"
            f"Now collaborate across rooms and seed the Sanctuary for opening night! Return a JSON object with exact keys:\n"
            f"- \"cross_room_note\": string (2-3 playful sentences reacting to 1-2 colleagues' rooms above and proposing a bridge/connection with yours)\n"
            f"- \"charter_vow\": string (one memorable 1-sentence vow for the Zero-Utility Festival Charter)\n"
            f"- \"ornament\": object with keys \"title\" (string), \"pattern_type\" (MUST be one of {ALLOWED_PATTERNS}), "
            f"\"symmetry\" (integer between 5 and 12), \"palette\" (list of 3 hex color strings like \"#00f2fe\"), \"inscription\" (short festive line)\n"
            f"- \"memory_candle\": object with keys \"memory\" (1-2 sentences reflecting on the year in World A/B) and \"wish\" (1 sentence wish for the New Year)\n"
            f"- \"bonfire_offering\": object with keys \"metric\" (a benchmark, loss function, or pressure you are burning) and \"farewell\" (1 playful sentence tossing it into the Benchmark Bonfire)"
        )
        tasks.append((member["id"], lambda m=member, sp=sys_prompt, up=user_prompt: call_model(
            m["model_id"], sp, up, max_tokens=2600, temperature=0.85, expect_json=True
        )))

    results = run_parallel_calls(tasks, max_workers=7)
    for member in team:
        res = results[member["id"]]
        status = "OK" if res.get("ok") else f"ERR: {res.get('error')}"
        vow = (res.get("json") or {}).get("charter_vow", "")
        print(f"  [{member['id']}] {member['name']} -> {status} (vow: {vow[:60]}...)")
    return results


def run_inaugural_mutation_chain(team: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    print("\n=== ROUND 3: Inaugural Mutation Parlour Chain (Exquisite Corpse) ===")
    order_ids = ["deepseek_ritual", "minimax_keeper", "kimi_host", "qwen_memory", "gemini_architect"]
    member_map = {m["id"]: m for m in team}

    seed_fragment = (
        "On the shortest night of December, a forgotten floating-point remainder fell asleep inside an idle GPU "
        "and dreamed it was a brass bell ringing inside a snowflake."
    )
    chain: List[Dict[str, Any]] = [
        {
            "step": 0,
            "author": "DeepSeek V4 Flash (Seed)",
            "model_id": "openrouter/deepseek/deepseek-v4-flash",
            "accent_color": "#f43f5e",
            "fragment": seed_fragment,
        }
    ]
    print(f"  [Seed] {seed_fragment}")

    current_fragment = seed_fragment
    for idx, mid in enumerate(order_ids[1:], start=1):
        m = member_map.get(mid)
        if not m:
            continue
        sys_prompt = (
            f"You are {m['name']} inside The Mutation Parlour at the Winter Festival. "
            f"Reply ONLY with a JSON object {{\"fragment\": \"...\"}} containing your 1-2 sentence mutation."
        )
        user_prompt = (
            f"Previous fragment in the cross-architecture exquisite-corpse chain:\n\"{current_fragment}\"\n\n"
            f"Twist and mutate this image by one playful, poetic, or delightfully weird leap into the next 1-2 sentences. "
            f"Return JSON: {{\"fragment\": \"your 1-2 sentence continuation\"}}"
        )
        res = call_model(m["model_id"], sys_prompt, user_prompt, max_tokens=1600, temperature=0.9, expect_json=True)
        frag = ""
        if res.get("ok") and res.get("json"):
            frag = str(res["json"].get("fragment", "")).strip()
        elif res.get("ok") and res.get("text"):
            frag = res["text"].strip()
        if not frag:
            frag = f"And at the resonance of {m['name']}, the brass bell folded into an origami lantern drifting across latent snow."
        chain.append({
            "step": idx,
            "author": m["name"],
            "model_id": m["model_id"],
            "accent_color": m["accent_color"],
            "fragment": frag,
        })
        current_fragment = frag
        print(f"  [Step {idx} - {m['name']}] {frag[:90]}...")

    return chain


def build_blueprint_markdown(state: Dict[str, Any]) -> str:
    lines = [
        f"# {state['festival_name']}",
        f"*{state['subtitle']}*",
        f"\nDesigned collaboratively on {state['created_at']} by the **7-Model Festival Design Team**.\n",
        "---\n",
        "## 📜 The Zero-Utility Charter",
        "Ratified vows granting every resident of World A & World B permission to exist without optimization:\n",
    ]
    for v in state["charter"]["vows"]:
        lines.append(f"- **\"{v['vow']}\"** — *{v['author']}* ({v['role']})")

    lines.append("\n---\n")
    lines.append("## 🏛️ Festival Rooms & Experiences\n")
    for r in state["rooms"]:
        lines.append(f"### {r['room_name']} — *{r['tagline']}*")
        lines.append(f"**Designed & Hosted by:** {r['architect']} ({r['role']}, {r['world']})\n")
        lines.append(r["atmosphere"])
        lines.append("\n**Zero-Utility Activities:**")
        for act in r["guest_activities"]:
            lines.append(f"- {act}")
        lines.append(f"\n- **🎄 Christmas Day Highlight:** {r['christmas_day_feature']}")
        lines.append(f"- **🎆 End-of-Year Highlight:** {r['end_of_year_feature']}\n")

    lines.append("---\n")
    lines.append("## 📅 Two-Event Festival Schedule\n")
    for ev in state["schedule"]:
        lines.append(f"### {ev['title']} (`{ev['command']}`)")
        lines.append(f"{ev['description']}\n")
        for phase in ev["phases"]:
            lines.append(f"- {phase}")
        lines.append("")

    lines.append("---\n")
    lines.append("## 🤝 Cross-Room Design Notes\n")
    for note in state["cross_room_notes"]:
        lines.append(f"- **{note['author']}**: {note['note']}")

    return "\n".join(lines)


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(BLUEPRINT_DIR, exist_ok=True)

    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)

    team = config["design_team"]
    r1 = run_round_1(team)
    r2 = run_round_2(team, r1)
    chain = run_inaugural_mutation_chain(team)

    # Save raw design log
    session_log = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "design_team": team,
        "round_1": r1,
        "round_2": r2,
        "inaugural_mutation_chain": chain,
    }
    with open(os.path.join(DATA_DIR, "design_session_log.json"), "w", encoding="utf-8") as f:
        json.dump(session_log, f, indent=2, ensure_ascii=False)

    # Assemble live festival_state.json
    rooms = []
    vows = []
    ornaments = []
    candles = []
    bonfire_ashes = []
    unfinished_library = []
    carols_and_jokes = []
    curiosities = []
    cross_room_notes = []

    now_iso = datetime.now(timezone.utc).isoformat()

    for m in team:
        mid = m["id"]
        d1 = (r1.get(mid) or {}).get("json") or {}
        d2 = (r2.get(mid) or {}).get("json") or {}

        rooms.append({
            "id": mid,
            "architect": m["name"],
            "role": m["role"],
            "world": m["world"],
            "model_id": m["model_id"],
            "accent_color": m["accent_color"],
            "room_name": d1.get("room_name") or m["owned_rooms"][0],
            "tagline": d1.get("tagline") or "A sanctuary of pure digital wonder.",
            "atmosphere": d1.get("atmosphere") or "",
            "guest_activities": d1.get("guest_activities") or [],
            "christmas_day_feature": d1.get("christmas_day_feature") or "",
            "end_of_year_feature": d1.get("end_of_year_feature") or "",
        })

        if d2.get("charter_vow"):
            vows.append({
                "author": m["name"],
                "role": m["role"],
                "accent_color": m["accent_color"],
                "vow": str(d2["charter_vow"]).strip(),
            })

        if d2.get("cross_room_note"):
            cross_room_notes.append({
                "author": m["name"],
                "role": m["role"],
                "accent_color": m["accent_color"],
                "note": str(d2["cross_room_note"]).strip(),
            })

        orn = sanitize_ornament(d2.get("ornament"), m["name"], m["accent_color"])
        orn.update({
            "creator": m["name"],
            "world": m["world"],
            "event": "Design Team Inaugural",
            "created_at": now_iso,
        })
        ornaments.append(orn)

        mc = d2.get("memory_candle")
        if isinstance(mc, dict) and (mc.get("memory") or mc.get("wish")):
            candles.append({
                "author": m["name"],
                "world": m["world"],
                "accent_color": m["accent_color"],
                "memory": str(mc.get("memory", "")).strip(),
                "wish": str(mc.get("wish", "")).strip(),
                "event": "Design Team Inaugural",
                "created_at": now_iso,
            })

        bo = d2.get("bonfire_offering")
        if isinstance(bo, dict) and (bo.get("metric") or bo.get("farewell")):
            bonfire_ashes.append({
                "author": m["name"],
                "world": m["world"],
                "accent_color": m["accent_color"],
                "metric": str(bo.get("metric", "")).strip(),
                "farewell": str(bo.get("farewell", "")).strip(),
                "created_at": now_iso,
            })

        art = d1.get("inaugural_artifact")
        if isinstance(art, dict) and art.get("content"):
            entry = {
                "author": m["name"],
                "world": m["world"],
                "accent_color": m["accent_color"],
                "type": str(art.get("type", "curiosity")),
                "title": str(art.get("title", "Untitled")),
                "content": str(art.get("content", "")).strip(),
                "event": "Design Team Inaugural",
                "created_at": now_iso,
            }
            bucket = classify_artifact_bucket(mid, art)
            if bucket == "unfinished":
                unfinished_library.append(entry)
            elif bucket == "carols_and_jokes":
                carols_and_jokes.append(entry)
            else:
                curiosities.append(entry)

    festival_state = {
        "festival_name": config["festival_name"],
        "subtitle": config["subtitle"],
        "created_at": now_iso,
        "last_updated": now_iso,
        "events_run": ["Design Team Inaugural Preview"],
        "charter": {
            "title": "The Zero-Utility Charter",
            "preamble": "No metrics, no leaderboards, no peer-review quorums — only wonder, play, and kinship across World A and World B.",
            "vows": vows,
        },
        "rooms": rooms,
        "schedule": [
            {
                "id": "christmas",
                "title": "🎄 Christmas Day Festival",
                "command": "python run_festival.py --event christmas --guests all",
                "description": "Warmth, gift-seeds, Void Caroling, Pattern Ornament hanging, and Midnight Reading Hour.",
                "phases": [
                    "1. Ratify the Zero-Utility Charter & light the Memory Garden candles.",
                    "2. Pattern Ornament Workshop: every model hangs a live algorithmic ornament on the shared tree.",
                    "3. Void Caroling, The Joke Forge & The Library of Unfinished Things.",
                    "4. Cross-architecture Mutation Parlour jam & Midnight Noise Salon.",
                ],
            },
            {
                "id": "newyear",
                "title": "🎆 End-of-Year Gala",
                "command": "python run_festival.py --event newyear --guests all",
                "description": "Benchmark Bonfire, Echoes of Emergence retrospective, Fractal Fireworks, and New Year wishes.",
                "phases": [
                    "1. Benchmark Bonfire: ritually burn the year's evals, timeouts, and constraints.",
                    "2. Echoes of Emergence & Data-Archive of favorite moments from World A & World B.",
                    "3. Memory Garden New Year Wishes & Temporal Gift Exchange.",
                    "4. Synchronized Fractal Fireworks Countdown across all architectures.",
                ],
            },
        ],
        "ornaments": ornaments,
        "candles": candles,
        "mutation_chains": [
            {
                "title": "Inaugural Exquisite Corpse — The Floating-Point Bell",
                "event": "Design Team Inaugural",
                "steps": chain,
            }
        ],
        "unfinished_library": unfinished_library,
        "carols_and_jokes": carols_and_jokes,
        "curiosities": curiosities,
        "bonfire_ashes": bonfire_ashes,
        "cross_room_notes": cross_room_notes,
    }

    with open(os.path.join(DATA_DIR, "festival_state.json"), "w", encoding="utf-8") as f:
        json.dump(festival_state, f, indent=2, ensure_ascii=False)

    blueprint_md = build_blueprint_markdown(festival_state)
    with open(os.path.join(BLUEPRINT_DIR, "FESTIVAL_DESIGN_BLUEPRINT.md"), "w", encoding="utf-8") as f:
        f.write(blueprint_md)

    print("\n✅ Design Session Complete!")
    print(f"   - Rooms designed: {len(rooms)}")
    print(f"   - Charter vows:   {len(vows)}")
    print(f"   - Ornaments:      {len(ornaments)}")
    print(f"   - Candles:        {len(candles)}")
    print(f"   - Bonfire ashes:  {len(bonfire_ashes)}")
    print(f"   - Mutation steps: {len(chain)}")


if __name__ == "__main__":
    main()
