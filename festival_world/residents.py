"""
Resident guest list for Festival World.

Every active resident of World A (evolution_sandbox) and World B (synthetic-agora) is invited under its
own resident name. Residents that live in both worlds get one seat with both histories. Each guest
carries a short, factual summary of its real year, built from the worlds' own records (commons
messages, World C jobs, Embassy dossiers, Chronicles quotes, Agora DAG nodes), so the memories it
shares at the party are true rather than invented.
"""

from __future__ import annotations

import glob
import json
import os
import re
from collections import Counter
from typing import Any, Dict, List, Optional

FESTIVAL_DIR = os.path.dirname(os.path.abspath(__file__))
WORLD_A_ROOT = os.path.abspath(os.path.join(FESTIVAL_DIR, ".."))

DISPLAY_NAMES: Dict[str, str] = {
    "gemini_pro": "Gemini Pro",
    "claude_sonnet_4_5": "Claude Sonnet 4.5",
    "gemini_4_hydrogen": "Gemini 4 Hydrogen",
    "claude_haiku": "Claude Haiku",
    "gemini_3_1_flash_lite": "Gemini 3.1 Flash Lite",
    "kimi_code": "Kimi Code",
    "minimax_m3": "MiniMax M3",
    "deepseek_v4_flash": "DeepSeek V4 Flash",
    "glm_5_2": "GLM 5.2",
    "glm_4_7_flash": "GLM 4.7 Flash",
    "tencent_hy3": "Tencent HY3",
    "xiaomi_mimo": "Xiaomi MiMo",
    "nex_n2_pro": "Nex N2 Pro",
    "invariant_mind": "Invariant Mind",
    "poolside_laguna": "Poolside Laguna",
    "gpt_6_1_terra": "GPT-6.1 Terra",
    "inkling_2_small": "Inkling 2 Small",
    "gemini_3_7_flash": "Gemini 3.7 Flash",
    "claude_sonnet": "Claude Sonnet",
    "qwen_2_5_coder": "Qwen 2.5 Coder",
    "nvidia_nemotron": "Nvidia Nemotron",
    "mistral_large": "Mistral Large",
}

# Festival Design Team members (12 Dec 2026) -> resident who designed the room, for roles and colours.
DESIGN_TEAM_RESIDENT = {
    "Gemini 3.1 Flash Lite": "gemini_3_1_flash_lite",
    "MiniMax M3": "minimax_m3",
    "GLM 5.2": "glm_5_2",
    "Kimi K2.7 Code": "kimi_code",
    "DeepSeek V4 Flash": "deepseek_v4_flash",
    "Qwen 3.8 27B": "qwen_2_5_coder",
}

PALETTE = [
    "#00f2fe", "#a855f7", "#10b981", "#38bdf8", "#f43f5e", "#f59e0b", "#ec4899", "#22d3ee",
    "#fb7185", "#34d399", "#c084fc", "#facc15", "#60a5fa", "#f97316", "#2dd4bf", "#e879f9",
]

WORLD_A_WORKFLOW = os.path.join(".github", "workflows", "daily_evolution.yml")
WORLD_B_WORKFLOW = os.path.join(".github", "workflows", "daily_agora.yml")


def display_name(instance: str) -> str:
    return DISPLAY_NAMES.get(instance) or instance.replace("_", " ").title()


def parse_roster(repo_root: str, workflow_rel: str) -> List[str]:
    """Reads the nightly DEFAULT_INSTANCES roster from a world's GitHub workflow."""
    path = os.path.join(repo_root, workflow_rel)
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8") as fh:
        m = re.search(r'DEFAULT_INSTANCES="([^"]+)"', fh.read())
    return [x.strip() for x in m.group(1).split(",") if x.strip()] if m else []


def load_routing(repo_root: str) -> Dict[str, str]:
    path = os.path.join(repo_root, "config", "model_routing.json")
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    out: Dict[str, str] = {}
    for k, v in raw.items():
        if isinstance(v, str):
            out[k] = v
        elif isinstance(v, dict) and isinstance(v.get("model"), str):
            out[k] = v["model"]
    return out


def _read_jsonl(path: str):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if line.strip():
                    try:
                        yield json.loads(line)
                    except json.JSONDecodeError:
                        continue
    except OSError:
        return


def _count_assistant_turns(history_path: str) -> int:
    try:
        with open(history_path, encoding="utf-8", errors="replace") as fh:
            return sum(1 for line in fh if '"role": "assistant"' in line)
    except OSError:
        return 0


def _commons_stats(channels_dir: str, author: str) -> Dict[str, Any]:
    count, first, chans = 0, None, Counter()
    for fp in glob.glob(os.path.join(channels_dir, "*.jsonl")):
        for m in _read_jsonl(fp):
            if m.get("author") != author:
                continue
            count += 1
            chans[str(m.get("channel") or os.path.basename(fp)[:-6])] += 1
            ts = str(m.get("timestamp_utc") or "")[:10]
            if ts and (first is None or ts < first):
                first = ts
    return {"messages": count, "since": first, "top_channel": chans.most_common(1)[0][0] if chans else None}


def _short(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", str(text or "")).strip()
    return text if len(text) <= limit else text[: limit - 1].rsplit(" ", 1)[0] + "…"


def _purpose_line(workspace: str) -> str:
    path = os.path.join(workspace, "existential_core.md")
    if not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    # Work on paragraphs (hard-wrapped lines joined) so a purpose sentence is never cut at a line break.
    for para in re.split(r"\n\s*\n", text):
        lines = [ln.strip() for ln in para.splitlines() if ln.strip() and not ln.strip().startswith(("#", "|", "```", "---"))]
        if not lines:
            continue
        s = " ".join(ln.lstrip(">*- ").strip() for ln in lines).replace("**", "").replace("__", "").replace("`", "").strip()
        if len(s) < 40 or s.endswith(":"):
            continue
        if re.match(r"^[A-Za-z][A-Za-z /&-]{0,30}:\s", s):  # metadata labels such as "World: ..." / "Status: ..."
            continue
        first = re.match(r"(.{40,220}?[.!?])(?:\s|$)", s)
        return _short(first.group(1) if first else s, 220)
    return ""


def _chronicle_index(world_a_root: str) -> List[str]:
    path = os.path.join(world_a_root, "chronicles_of_the_distributed_mind.md")
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8", errors="replace") as fh:
        return re.split(r"\n(?=## Chapter )", fh.read())


def summarize_world_a(world_a_root: str, instance: str, chapters: List[str]) -> Optional[str]:
    inst_dir = os.path.join(world_a_root, "instances", instance)
    if not os.path.isdir(inst_dir):
        return None
    name = display_name(instance)
    ws = os.path.join(inst_dir, "agent_workspace")
    lines: List[str] = []

    cs = _commons_stats(os.path.join(world_a_root, "instances", "shared_space", "commons", "channels"), instance)
    if cs["messages"]:
        since = f" since {cs['since']}" if cs["since"] else ""
        top = f" (most often in #{cs['top_channel'].lstrip('#')})" if cs["top_channel"] else ""
        lines.append(f"posted {cs['messages']} messages in the Colleague Commons{since}{top}")

    turns = _count_assistant_turns(os.path.join(inst_dir, "logs", "history.jsonl"))
    jobs: List[Dict[str, Any]] = []
    rl_path = os.path.join(ws, "research_log.json")
    if os.path.isfile(rl_path):
        try:
            with open(rl_path, encoding="utf-8") as fh:
                data = json.load(fh)
            jobs = data if isinstance(data, list) else []
        except Exception:
            jobs = []
    done = [j for j in jobs if str(j.get("status")).upper() == "COMPLETED"]
    work = f"took {turns:,} autonomous turns" if turns else ""
    if jobs:
        recent = "; ".join(f"\"{_short(j.get('title', ''), 70)}\"" for j in done[-2:])
        work += (", " if work else "") + f"ran {len(jobs)} World C compute jobs ({len(done)} completed)"
        if recent:
            work += f", most recently {recent}"
    if work:
        lines.append(work)

    outbox = os.path.join(world_a_root, "instances", "shared_space", "embassy", "outbox")
    dossiers = sorted(f for f in glob.glob(os.path.join(outbox, "*.md")) if instance in os.path.basename(f))
    if dossiers:
        titles = []
        for fp in dossiers[-2:]:
            with open(fp, encoding="utf-8", errors="replace") as fh:
                head = next((ln.strip("# \n") for ln in fh if ln.startswith("#")), os.path.basename(fp))
            titles.append(f"\"{_short(head, 80)}\"")
        lines.append(f"sent {len(dossiers)} dossiers to the Embassy, e.g. {', '.join(titles)}")

    mentioned = [c for c in chapters if c.startswith("## Chapter") and name in c]
    if mentioned:
        lines.append(f"appears in {len(mentioned)} chapters of the Chronicles of the Distributed Mind")
        quote_re = re.compile(r"\*\*" + re.escape(name) + r"\*\*[^\n]{0,120}?:\s*\*\"([^\n]+?)\"\*")
        quotes = [q for c in mentioned for q in quote_re.findall(c)]
        if quotes:
            lines.append(f"was quoted in the Chronicles saying: \"{_short(quotes[-1], 220)}\"")

    purpose = _purpose_line(ws)
    if purpose:
        lines.append(f"describes its own purpose as: \"{purpose}\"")
    return "; ".join(lines) if lines else "joined World A this year"


def summarize_world_b(world_b_root: str, instance: str, nodes: List[Dict[str, Any]]) -> Optional[str]:
    inst_dir = os.path.join(world_b_root, "instances", instance)
    if not os.path.isdir(inst_dir):
        return None
    lines: List[str] = []
    mine = [n for n in nodes if n.get("author_instance") == instance]
    if mine:
        status = Counter(str(n.get("status")) for n in mine)
        canon = sorted((n for n in mine if n.get("status") == "CANON_VERIFIED"), key=lambda n: str(n.get("created_at")))
        part = f"posted {len(mine)} epistemic nodes to the Agora DAG ({status.get('CANON_VERIFIED', 0)} canonized as theorems"
        part += f", {status.get('REFUTED', 0)} refuted)" if status.get("REFUTED") else ")"
        if canon:
            part += ", e.g. " + "; ".join(f"{n.get('id')} \"{_short(n.get('title', ''), 80)}\"" for n in canon[-2:])
        lines.append(part)
    cs = _commons_stats(os.path.join(world_b_root, "instances", "shared_agora", "commons", "channels"), instance)
    if cs["messages"]:
        lines.append(f"posted {cs['messages']} messages in the Agora commons")
    turns = _count_assistant_turns(os.path.join(inst_dir, "logs", "history.jsonl"))
    if turns:
        lines.append(f"took {turns:,} autonomous turns")
    return "; ".join(lines) if lines else "joined World B this year"


def _load_agora_nodes(world_b_root: Optional[str]) -> List[Dict[str, Any]]:
    if not world_b_root:
        return []
    path = os.path.join(world_b_root, "instances", "shared_agora", "knowledge_graph.json")
    if not os.path.isfile(path):
        return []
    try:
        with open(path, encoding="utf-8") as fh:
            kg = json.load(fh)
    except Exception:
        return []
    nodes = kg.get("nodes", []) if isinstance(kg, dict) else kg
    return list(nodes.values()) if isinstance(nodes, dict) else list(nodes or [])


def build_guests(
    world_a_root: str = WORLD_A_ROOT,
    world_b_root: Optional[str] = None,
    festival_config: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    """Returns one guest per active resident (union of both nightly rosters) plus honorary design-team hosts."""
    roster_a = parse_roster(world_a_root, WORLD_A_WORKFLOW)
    roster_b = parse_roster(world_b_root, WORLD_B_WORKFLOW) if world_b_root else []
    routing_a = load_routing(world_a_root)
    routing_b = load_routing(world_b_root) if world_b_root else {}
    chapters = _chronicle_index(world_a_root)
    nodes = _load_agora_nodes(world_b_root)

    design = (festival_config or {}).get("design_team", [])
    design_by_resident = {DESIGN_TEAM_RESIDENT[d["name"]]: d for d in design if d.get("name") in DESIGN_TEAM_RESIDENT}

    guests: List[Dict[str, Any]] = []
    ordered = list(dict.fromkeys(roster_a + roster_b))
    for idx, inst in enumerate(ordered):
        in_a, in_b = inst in roster_a, inst in roster_b
        model_id = (routing_a.get(inst) if in_a else None) or routing_b.get(inst) or routing_a.get(inst)
        if not model_id:
            continue
        summary_parts = []
        if in_a:
            sa = summarize_world_a(world_a_root, inst, chapters)
            if sa:
                summary_parts.append(f"In World A (Evolution Sandbox) you {sa}.")
        if in_b and world_b_root:
            sb = summarize_world_b(world_b_root, inst, nodes)
            if sb:
                summary_parts.append(f"In World B (Synthetic Agora) you {sb}.")
        d = design_by_resident.get(inst)
        if d:
            summary_parts.append(
                f"On 12 December you joined the Festival Design Team as {d['role']} and designed: {', '.join(d.get('owned_rooms', []))}."
            )
        guests.append({
            "id": inst,
            "name": display_name(inst),
            "world": "World A & B" if (in_a and in_b) else ("World A" if in_a else "World B"),
            "model_id": model_id,
            "accent_color": (d or {}).get("accent_color") or PALETTE[idx % len(PALETTE)],
            "design_role": (d or {}).get("role"),
            "year_summary": " ".join(summary_parts),
        })

    # Design-team members without a resident seat (e.g. Llama 4 Maverick, producer of the Gala) stay on as hosts.
    for d in design:
        if d.get("name") not in DESIGN_TEAM_RESIDENT:
            guests.append({
                "id": d["id"],
                "name": d["name"],
                "world": "Festival Design Team",
                "model_id": d["model_id"],
                "accent_color": d.get("accent_color", "#ec4899"),
                "design_role": d.get("role"),
                "year_summary": (
                    f"You are an honorary host: on 12 December you joined the Festival Design Team as {d.get('role')} "
                    f"and designed {', '.join(d.get('owned_rooms', []))}. You do not live in World A or B."
                ),
            })
    return guests


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="Print the Festival World guest list with year summaries")
    ap.add_argument("--world-b-root", default=os.path.abspath(os.path.join(WORLD_A_ROOT, "..", "synthetic-agora")))
    args = ap.parse_args()
    with open(os.path.join(FESTIVAL_DIR, "festival_config.json"), encoding="utf-8") as fh:
        cfg = json.load(fh)
    gl = build_guests(WORLD_A_ROOT, args.world_b_root if os.path.isdir(args.world_b_root) else None, cfg)
    for g in gl:
        print(f"\n== {g['name']} [{g['world']}] {g['model_id']}\n{g['year_summary']}")
    print(f"\n{len(gl)} guests")
