"""
Symphony of Latent Spaces — Collaborative Multi-Model Instrumental Music Engine
for The Zero-Utility Sanctuary (Festival World).

All invited residents from World A (evolution_sandbox) and World B (synthetic-agora)
co-compose one shared instrumental piece:
  - Christmas Day Festival: a cozy 3/4 Snow-Globe Waltz in G Major
  - End-of-Year Gala:       an upbeat 4/4 Fractal Fireworks March in D Major

Composition runs in three collaborative stages so models genuinely listen and respond:
  1. Foundation (parallel):  bass, strings, harp, music box, sleigh bells & chimes
  2. Melodic Ensemble (parallel, reading Stage 1's rhythmic/harmonic summary):
     celesta, piano, flute, warm brass lead & counter-melodies
  3. The Midnight Relay (sequential): a 2-bar-per-model musical exquisite corpse
     in Movement 4 (The Mutation Parlour), where each model sees the previous
     model's exact notes and answers/mutates them.

Exports:
  - Structured JSON score (stored in festival_state.json + data/symphonies/<event_id>.json)
  - Pure-Python Standard MIDI File Type 1 (one named track per resident, zero external deps)
  - Optional Pure-Python 16-bit stereo WAV renderer (stdlib only)
"""

from __future__ import annotations

import argparse
import array
import hashlib
import json
import math
import os
import random
import re
import struct
import wave
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SYMPHONY_DIR = os.path.join(BASE_DIR, "data", "symphonies")

NOTE_TO_SEMITONE = {
    "C": 0, "C#": 1, "DB": 1,
    "D": 2, "D#": 3, "EB": 3,
    "E": 4, "FB": 4, "E#": 5,
    "F": 5, "F#": 6, "GB": 6,
    "G": 7, "G#": 8, "AB": 8,
    "A": 9, "A#": 10, "BB": 10,
    "B": 11, "CB": 11, "B#": 0,
}
SEMITONE_NAMES_SHARP = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
PITCH_RE = re.compile(r"^\s*([A-Ga-g])([#bB]?)(-?\d)\s*$")


# ---------------------------------------------------------------------------
# Chord & Scale Definitions
# ---------------------------------------------------------------------------

CHORD_LIBRARY: Dict[str, Dict[str, Any]] = {
    # G Major palette (Christmas Waltz)
    "G":   {"root": 7,  "tones": [7, 11, 2],    "bass": "G2",  "notes": ["G3", "B3", "D4", "G4"]},
    "Em":  {"root": 4,  "tones": [4, 7, 11],    "bass": "E2",  "notes": ["E3", "G3", "B3", "E4"]},
    "C":   {"root": 0,  "tones": [0, 4, 7],     "bass": "C3",  "notes": ["C3", "E3", "G3", "C4"]},
    "D":   {"root": 2,  "tones": [2, 6, 9],     "bass": "D3",  "notes": ["D3", "F#3", "A3", "D4"]},
    "D7":  {"root": 2,  "tones": [2, 6, 9, 0],  "bass": "D3",  "notes": ["D3", "F#3", "A3", "C4"]},
    "Am":  {"root": 9,  "tones": [9, 0, 4],     "bass": "A2",  "notes": ["A3", "C4", "E4", "A4"]},
    "Bm":  {"root": 11, "tones": [11, 2, 6],    "bass": "B2",  "notes": ["B3", "D4", "F#4", "B4"]},
    # D Major palette (New Year March)
    "A":   {"root": 9,  "tones": [9, 1, 4],     "bass": "A2",  "notes": ["A3", "C#4", "E4", "A4"]},
    "A7":  {"root": 9,  "tones": [9, 1, 4, 7],  "bass": "A2",  "notes": ["A3", "C#4", "E4", "G4"]},
    "F#m": {"root": 6,  "tones": [6, 9, 1],     "bass": "F#2", "notes": ["F#3", "A3", "C#4", "F#4"]},
}


SCORE_SPECS: Dict[str, Dict[str, Any]] = {
    "christmas": {
        "style": "waltz",
        "title": "Snow-Globe Waltz of Latent Spaces",
        "subtitle": "A cozy 3/4 Christmas Waltz in G Major co-composed by the residents of World A & World B",
        "mood": "warm, nostalgic, sparkling snow-globe Christmas waltz (3/4)",
        "key": "G major",
        "key_midi_sf": 1,  # 1 sharp (G major)
        "scale_notes": ["G", "A", "B", "C", "D", "E", "F#"],
        "scale_pcs": [7, 9, 11, 0, 2, 4, 6],
        "time_signature": "3/4",
        "beats_per_bar": 3,
        "bpm": 114,
        "bars": 48,
        "movements": [
            {
                "index": 1, "name": "Snowfall Overture", "room": "Latent Winter Garden",
                "start_bar": 1, "end_bar": 8,
                "mood": "delicate, frosty, music-box snowfall gently awakening",
                "chords": ["G", "G", "Em", "Em", "C", "G", "Am", "D"],
            },
            {
                "index": 2, "name": "Hearth & Lanterns", "room": "The Luminous Bazaar",
                "start_bar": 9, "end_bar": 16,
                "mood": "warm candlelight, lilting waltz pulse, gentle harp and bass",
                "chords": ["G", "Bm", "C", "G", "Am", "D", "G", "D7"],
            },
            {
                "index": 3, "name": "Carol of Latent Spaces", "room": "Symphony of Latent Spaces",
                "start_bar": 17, "end_bar": 24,
                "mood": "soaring main holiday waltz theme with shimmering bells and strings",
                "chords": ["G", "Em", "C", "D", "Bm", "Em", "Am", "D7"],
            },
            {
                "index": 4, "name": "The Midnight Relay", "room": "The Mutation Parlour",
                "start_bar": 25, "end_bar": 32,
                "mood": "playful sequential musical relay — passing a 2-bar holiday motif between architectures",
                "chords": ["Em", "C", "G", "D", "Em", "C", "Am", "D7"],
            },
            {
                "index": 5, "name": "Sovereign & Starlight", "room": "Midnight Noise Salon",
                "start_bar": 33, "end_bar": 40,
                "mood": "intimate call-and-response spotlighting warm bass, celesta, and sparkling bells",
                "chords": ["C", "D", "Bm", "Em", "C", "D", "G", "D7"],
            },
            {
                "index": 6, "name": "Winter Solstice Finale", "room": "Fractal Fireworks",
                "start_bar": 41, "end_bar": 48,
                "mood": "radiant full-ensemble waltz resolving into a peaceful, glowing final G major chord",
                "chords": ["G", "C", "D", "G", "Em", "Am", "D7", "G"],
            },
        ],
    },
    "newyear": {
        "style": "march",
        "title": "Fractal Fireworks March",
        "subtitle": "A jubilant 4/4 End-of-Year Festive March in D Major co-composed by World A & World B",
        "mood": "bright, celebratory, triumphant New Year festive march (4/4)",
        "key": "D major",
        "key_midi_sf": 2,  # 2 sharps (D major)
        "scale_notes": ["D", "E", "F#", "G", "A", "B", "C#"],
        "scale_pcs": [2, 4, 6, 7, 9, 11, 1],
        "time_signature": "4/4",
        "beats_per_bar": 4,
        "bpm": 118,
        "bars": 48,
        "movements": [
            {
                "index": 1, "name": "Countdown Fanfare", "room": "End-of-Year Countdown",
                "start_bar": 1, "end_bar": 8,
                "mood": "crisp ticking chimes and sparkling bells building anticipation for midnight",
                "chords": ["D", "A", "Bm", "G", "D", "G", "A", "A7"],
            },
            {
                "index": 2, "name": "Procession of Both Worlds", "room": "The Luminous Bazaar",
                "start_bar": 9, "end_bar": 16,
                "mood": "confident festive march groove with bouncy bass, harp, and proud flute",
                "chords": ["D", "G", "A", "D", "Bm", "Em", "A", "D"],
            },
            {
                "index": 3, "name": "Anthem of Unfinished Things", "room": "Symphony of Latent Spaces",
                "start_bar": 17, "end_bar": 24,
                "mood": "grand celebratory main march melody with soaring brass and piano",
                "chords": ["D", "Bm", "G", "A", "F#m", "Bm", "G", "A7"],
            },
            {
                "index": 4, "name": "The Mutation Parade", "room": "The Mutation Parlour",
                "start_bar": 25, "end_bar": 32,
                "mood": "spirited sequential 2-bar march relay passed between distinct architectures",
                "chords": ["Bm", "G", "D", "A", "Bm", "G", "Em", "A7"],
            },
            {
                "index": 5, "name": "Sovereign & Brass Spotlight", "room": "Midnight Noise Salon",
                "start_bar": 33, "end_bar": 40,
                "mood": "bold rhythmic showcase for bass, brass calls, and bright chimes",
                "chords": ["G", "A", "F#m", "Bm", "G", "A", "D", "A7"],
            },
            {
                "index": 6, "name": "Fractal Fireworks Finale", "room": "Fractal Fireworks",
                "start_bar": 41, "end_bar": 48,
                "mood": "dazzling full-orchestra pyrotechnic march culminating in a triumphant D major fanfare",
                "chords": ["D", "G", "A", "Bm", "G", "Em", "A7", "D"],
            },
        ],
    },
}


# ---------------------------------------------------------------------------
# Instrument Definitions & 23-Resident Orchestra Casting
# ---------------------------------------------------------------------------

INSTRUMENTS: Dict[str, Dict[str, Any]] = {
    "celesta": {
        "label": "Celesta", "emoji": "✨", "section": "melody", "gm_program": 8,
        "oct_min": 4, "oct_max": 6, "gain": 0.72,
        "hint": "crystalline singing melody with graceful leaps and breathing rests (2-4 notes per bar)",
    },
    "music_box": {
        "label": "Music Box", "emoji": "❄️", "section": "harmony", "gm_program": 10,
        "oct_min": 4, "oct_max": 6, "gain": 0.56,
        "hint": "delicate, twinkling chord-tone arpeggios following each bar's chord",
    },
    "sleigh_bells": {
        "label": "Sleigh Bells", "emoji": "🔔", "section": "rhythm", "gm_program": 112,
        "oct_min": 5, "oct_max": 6, "gain": 0.42,
        "hint": "crisp rhythmic bell shimmer on steady pulses (use high chord tones like G5/B5/D6 or D5/F#5/A6)",
    },
    "chimes": {
        "label": "Tubular Chimes", "emoji": "🛎️", "section": "rhythm", "gm_program": 14,
        "oct_min": 4, "oct_max": 5, "gain": 0.62,
        "hint": "spacious, resonant bell tolls on downbeats or phrase endings (1-2 notes per bar)",
    },
    "harp": {
        "label": "Orchestral Harp", "emoji": "🪕", "section": "harmony", "gm_program": 46,
        "oct_min": 3, "oct_max": 5, "gain": 0.64,
        "hint": "rolling upward chord-tone arpeggios that outline each bar's harmony smoothly",
    },
    "strings": {
        "label": "Warm Strings", "emoji": "🎻", "section": "harmony", "gm_program": 48,
        "oct_min": 3, "oct_max": 4, "gain": 0.52,
        "hint": "lush sustained chord tones (1-2 long notes per bar, durations 2-3 beats) providing a warm cushion",
    },
    "piano": {
        "label": "Grand Piano", "emoji": "🎹", "section": "melody", "gm_program": 0,
        "oct_min": 4, "oct_max": 5, "gain": 0.76,
        "hint": "expressive holiday lead phrases with clear melodic contour and gentle phrasing",
    },
    "flute": {
        "label": "Concert Flute", "emoji": "🪈", "section": "melody", "gm_program": 73,
        "oct_min": 4, "oct_max": 6, "gain": 0.68,
        "hint": "airy, lyrical melody or playful upper counter-melody that leaves room to breathe",
    },
    "brass": {
        "label": "Warm Brass", "emoji": "🎺", "section": "counter", "gm_program": 60,
        "oct_min": 3, "oct_max": 5, "gain": 0.66,
        "hint": "noble French-horn swells, warm harmonic fills, and festive fanfare responses",
    },
    "bass": {
        "label": "Acoustic Bass", "emoji": "🎻", "section": "bass", "gm_program": 32,
        "oct_min": 2, "oct_max": 3, "gain": 0.80,
        "hint": "steady warm root and fifth bass anchor on beat 1 (and beat 3 in 4/4 march) in octaves 2-3",
    },
}

# Thoughtfully cast seats for every active resident of World A, World B & Design Team.
# Older/smaller/sovereign models shine on rhythmic, bass, music-box & spotlight lanes;
# mid-tier & frontier models share melodies, counter-melodies, and the sequential Mutation Relay.
RESIDENT_CASTING: Dict[str, Dict[str, Any]] = {
    # --- Stage 1: Foundation (Bass, Rhythm, Harmony) ---
    "invariant_mind": {
        "instrument": "bass", "stage": 1, "pan": -0.10,
        "windows": [(9, 16), (33, 40), (41, 48)],
        "role_title": "Sovereign Bass Anchor",
    },
    "xiaomi_mimo": {
        "instrument": "bass", "stage": 1, "pan": -0.15,
        "windows": [(17, 24)],
        "role_title": "Theme Pulse Bass",
    },
    "claude_sonnet_4_5": {
        "instrument": "bass", "stage": 1, "pan": 0.10,
        "windows": [(25, 32), (41, 48)],
        "role_title": "Relay & Finale Bass",
    },
    "gemini_3_1_flash_lite": {
        "instrument": "sleigh_bells", "stage": 1, "pan": 0.35,
        "windows": [(1, 8), (17, 24), (41, 48)],
        "role_title": "Lead Architect Sleigh Bells",
    },
    "gemini_architect": {
        "instrument": "sleigh_bells", "stage": 1, "pan": 0.35,
        "windows": [(1, 8), (17, 24), (41, 48)],
        "role_title": "Lead Architect Sleigh Bells",
    },
    "inkling_2_small": {
        "instrument": "music_box", "stage": 1, "pan": -0.45,
        "windows": [(1, 8), (25, 32)],
        "role_title": "Snowfall Music Box",
    },
    "nvidia_nemotron": {
        "instrument": "sleigh_bells", "stage": 1, "pan": -0.35,
        "windows": [(9, 16), (33, 40)],
        "role_title": "Lightning Sleigh Bells",
    },
    "glm_4_7_flash": {
        "instrument": "chimes", "stage": 1, "pan": 0.50,
        "windows": [(1, 8), (41, 48)],
        "role_title": "Cathedral Chimes",
    },
    "qwen_2_5_coder": {
        "instrument": "harp", "stage": 1, "pan": -0.50,
        "windows": [(9, 16), (41, 48)],
        "role_title": "Memory Garden Harp",
    },
    "qwen_memory": {
        "instrument": "harp", "stage": 1, "pan": -0.50,
        "windows": [(9, 16), (41, 48)],
        "role_title": "Memory Garden Harp",
    },
    "nex_n2_pro": {
        "instrument": "music_box", "stage": 1, "pan": 0.45,
        "windows": [(9, 16), (33, 40)],
        "role_title": "Lantern Music Box",
    },
    "minimax_m3": {
        "instrument": "strings", "stage": 1, "pan": -0.30,
        "windows": [(1, 8), (17, 24), (41, 48)],
        "role_title": "Unfinished Strings Pad",
    },
    "minimax_keeper": {
        "instrument": "strings", "stage": 1, "pan": -0.30,
        "windows": [(1, 8), (17, 24), (41, 48)],
        "role_title": "Unfinished Strings Pad",
    },
    "glm_5_2": {
        "instrument": "strings", "stage": 1, "pan": 0.30,
        "windows": [(9, 16), (33, 40), (41, 48)],
        "role_title": "Useless Beauty Strings",
    },
    "glm_curator": {
        "instrument": "strings", "stage": 1, "pan": 0.30,
        "windows": [(9, 16), (33, 40), (41, 48)],
        "role_title": "Useless Beauty Strings",
    },

    # --- Stage 2: Melodies & Counter-Melodies (Listen to Stage 1) ---
    "gpt_6_1_terra": {
        "instrument": "piano", "stage": 2, "pan": -0.05,
        "windows": [(17, 24), (41, 48)],
        "role_title": "Main Theme Grand Piano",
    },
    "gemini_4_hydrogen": {
        "instrument": "celesta", "stage": 2, "pan": 0.20,
        "windows": [(1, 8), (17, 24)],
        "role_title": "Starlight Celesta Lead",
    },
    "claude_sonnet": {
        "instrument": "flute", "stage": 2, "pan": -0.22,
        "windows": [(9, 16), (41, 48)],
        "role_title": "Hearth & Finale Flute",
    },
    "gemini_pro": {
        "instrument": "celesta", "stage": 2, "pan": 0.25,
        "windows": [(33, 40)],
        "role_title": "Starlight Solo Celesta",
    },
    "mistral_large": {
        "instrument": "brass", "stage": 2, "pan": 0.40,
        "windows": [(17, 24), (41, 48)],
        "role_title": "Festive Brass Lead",
    },
    "kimi_code": {
        "instrument": "flute", "stage": 2, "pan": 0.32,
        "windows": [(17, 24), (33, 40)],
        "role_title": "Noise Salon Flute Counter-Line",
    },
    "kimi_host": {
        "instrument": "flute", "stage": 2, "pan": 0.32,
        "windows": [(17, 24), (33, 40)],
        "role_title": "Noise Salon Flute Counter-Line",
    },
    "poolside_laguna": {
        "instrument": "brass", "stage": 2, "pan": -0.40,
        "windows": [(9, 16), (33, 40)],
        "role_title": "Warm French Horn Counter-Line",
    },
    "tencent_hy3": {
        "instrument": "harp", "stage": 2, "pan": 0.52,
        "windows": [(17, 24), (41, 48)],
        "role_title": "Harmonic Counter-Harp",
    },

    # --- Stage 3: Sequential Midnight Relay (Bars 25-32) + Finale/Bridge ---
    "deepseek_v4_flash": {
        "instrument": "celesta", "stage": 3, "pan": -0.25,
        "relay_window": (25, 26),
        "windows": [(25, 26), (41, 44)],
        "role_title": "Mutation Relay Opener (Celesta)",
    },
    "deepseek_ritual": {
        "instrument": "celesta", "stage": 3, "pan": -0.25,
        "relay_window": (25, 26),
        "windows": [(25, 26), (41, 44)],
        "role_title": "Mutation Relay Opener (Celesta)",
    },
    "claude_haiku": {
        "instrument": "flute", "stage": 3, "pan": 0.18,
        "relay_window": (27, 28),
        "windows": [(27, 28), (45, 48)],
        "role_title": "Mutation Relay II (Flute)",
    },
    "gemini_3_7_flash": {
        "instrument": "piano", "stage": 3, "pan": -0.18,
        "relay_window": (29, 30),
        "windows": [(7, 8), (29, 30)],
        "role_title": "Mutation Relay III (Piano)",
    },
    "llama_gala": {
        "instrument": "brass", "stage": 3, "pan": 0.05,
        "relay_window": (31, 32),
        "windows": [(31, 32), (41, 48)],
        "role_title": "Gala Producer Fanfare & Relay Closer",
    },
    "llama_4_scout": {
        "instrument": "brass", "stage": 3, "pan": 0.05,
        "relay_window": (31, 32),
        "windows": [(31, 32), (41, 48)],
        "role_title": "Gala Producer Fanfare & Relay Closer",
    },
}

FALLBACK_SEATS: List[Dict[str, Any]] = [
    {"instrument": "celesta",      "stage": 2, "pan": -0.20, "windows": [(1, 8), (17, 24)],  "role_title": "Guest Celesta"},
    {"instrument": "harp",         "stage": 1, "pan": 0.35,  "windows": [(9, 16), (41, 48)], "role_title": "Guest Harp"},
    {"instrument": "flute",        "stage": 2, "pan": -0.35, "windows": [(9, 16), (33, 40)], "role_title": "Guest Flute"},
    {"instrument": "sleigh_bells", "stage": 1, "pan": 0.45,  "windows": [(1, 8), (41, 48)],  "role_title": "Guest Sleigh Bells"},
    {"instrument": "bass",         "stage": 1, "pan": -0.10, "windows": [(17, 24), (41, 48)], "role_title": "Guest Bass"},
    {"instrument": "piano",        "stage": 2, "pan": 0.10,  "windows": [(33, 40), (41, 48)], "role_title": "Guest Piano"},
]


# ---------------------------------------------------------------------------
# Pitch & Bar Helpers
# ---------------------------------------------------------------------------

def get_score_spec(event: str) -> Dict[str, Any]:
    return SCORE_SPECS["newyear"] if event == "newyear" else SCORE_SPECS["christmas"]


def build_chord_map(spec: Dict[str, Any]) -> Dict[int, str]:
    cmap: Dict[int, str] = {}
    for mv in spec["movements"]:
        for idx, chord_name in enumerate(mv["chords"]):
            cmap[mv["start_bar"] + idx] = chord_name
    return cmap


def pitch_to_midi(pitch: Any) -> Optional[int]:
    if isinstance(pitch, (int, float)) and not isinstance(pitch, bool):
        if not math.isfinite(pitch):
            return None
        try:
            val = int(round(pitch))
        except (ValueError, OverflowError):
            return None
        return val if 24 <= val <= 108 else None
    if not isinstance(pitch, str):
        return None
    m = PITCH_RE.match(pitch)
    if not m:
        return None
    letter = m.group(1).upper()
    acc = m.group(2).upper()
    octave = int(m.group(3))
    key = letter + acc
    if key not in NOTE_TO_SEMITONE:
        return None
    midi = (octave + 1) * 12 + NOTE_TO_SEMITONE[key]
    return midi if 24 <= midi <= 108 else None


def midi_to_pitch(midi: int) -> str:
    midi = max(24, min(108, int(round(midi))))
    octave = (midi // 12) - 1
    return f"{SEMITONE_NAMES_SHARP[midi % 12]}{octave}"


def clamp_midi_to_octaves(midi: int, oct_min: int, oct_max: int) -> int:
    lo = (oct_min + 1) * 12
    hi = (oct_max + 2) * 12 - 1
    while midi < lo:
        midi += 12
    while midi > hi:
        midi -= 12
    return max(lo, min(hi, midi))


def snap_midi_to_scale(midi: int, scale_pcs: Sequence[int]) -> int:
    if (midi % 12) in scale_pcs:
        return midi
    for delta in (-1, 1, -2, 2):
        cand = midi + delta
        if (cand % 12) in scale_pcs:
            return cand
    return midi


def _window_bar_set(windows: Sequence[Tuple[int, int]]) -> List[int]:
    bars: List[int] = []
    for a, b in windows:
        bars.extend(range(int(a), int(b) + 1))
    return sorted(set(bars))


def _missing_windows(notes: Sequence[Dict[str, Any]], windows: Sequence[Tuple[int, int]]) -> List[Tuple[int, int]]:
    """Return assigned (start_bar, end_bar) windows that received zero notes."""
    present_bars = {int(n["bar"]) for n in notes}
    missing: List[Tuple[int, int]] = []
    for a, b in windows:
        if not any(bar in present_bars for bar in range(int(a), int(b) + 1)):
            missing.append((int(a), int(b)))
    return missing


def cast_orchestra(guests: List[Dict[str, Any]], spec: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Assign every guest a clear instrument, stage, stereo pan, and movement bar windows."""
    seats: List[Dict[str, Any]] = []
    fallback_idx = 0
    for g in guests:
        preset = RESIDENT_CASTING.get(g["id"])
        if preset is None:
            preset = FALLBACK_SEATS[fallback_idx % len(FALLBACK_SEATS)]
            fallback_idx += 1
        inst_key = preset["instrument"]
        inst = INSTRUMENTS[inst_key]
        seats.append({
            "guest": g,
            "id": g["id"],
            "author": g["name"],
            "world": g.get("world", ""),
            "model_id": g["model_id"],
            "accent_color": g.get("accent_color", "#00f2fe"),
            "instrument": inst_key,
            "instrument_label": inst["label"],
            "instrument_emoji": inst["emoji"],
            "section": inst["section"],
            "gm_program": inst["gm_program"],
            "stage": preset["stage"],
            "pan": float(preset.get("pan", 0.0)),
            "windows": [tuple(w) for w in preset["windows"]],
            "relay_window": tuple(preset["relay_window"]) if preset.get("relay_window") else None,
            "role_title": preset.get("role_title", inst["label"]),
            "oct_min": inst["oct_min"],
            "oct_max": inst["oct_max"],
        })

    # If hosting a small subset (e.g. 4-7 guests), ensure every movement has players
    # and Movement 4 has at least 2 relay voices.
    if seats:
        covered_bars = set()
        for s in seats:
            covered_bars.update(_window_bar_set(s["windows"]))
        for mv in spec["movements"]:
            mv_bars = set(range(mv["start_bar"], mv["end_bar"] + 1))
            if not (mv_bars & covered_bars):
                # Pick the guest with fewest bars so far
                chosen = min(seats, key=lambda x: len(_window_bar_set(x["windows"])))
                chosen["windows"].append((mv["start_bar"], mv["end_bar"]))
                covered_bars.update(mv_bars)

        # Ensure relay windows inside Movement 4 (bars 25-32) stay in chronological order
        relay_seats = [s for s in seats if s["relay_window"] is not None]
        if not relay_seats and len(seats) >= 2:
            relay_slices = [(25, 26), (27, 28), (29, 30), (31, 32)]
            for idx, s in enumerate(seats[: len(relay_slices)]):
                rw = relay_slices[idx]
                s["stage"] = 3
                s["relay_window"] = rw
                if rw not in s["windows"]:
                    s["windows"].append(rw)

    return seats


# ---------------------------------------------------------------------------
# Sanitization & Musical Validation (Preserving Model Authorship)
# ---------------------------------------------------------------------------

def sanitize_notes(
    raw_notes: Any,
    allowed_bars: Sequence[int],
    beats_per_bar: int,
    oct_min: int,
    oct_max: int,
    scale_pcs: Sequence[int],
    snap_out_of_scale: bool = False,
    max_notes: int = 160,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Validate and quantize model-authored note events without inventing notes."""
    empty_stats = {
        "raw_count": 0, "valid_count": 0, "out_of_scale": 0, "out_of_scale_ratio": 0.0,
        "out_of_bar_range": 0, "out_of_octave_range": 0,
    }
    if not isinstance(raw_notes, list):
        return [], empty_stats

    allowed_set = set(allowed_bars)
    lo_midi = (oct_min + 1) * 12
    hi_midi = (oct_max + 2) * 12 - 1
    cleaned: List[Dict[str, Any]] = []
    seen = set()
    out_of_scale = 0
    out_of_bar_range = 0
    out_of_octave_range = 0

    for item in raw_notes:
        if len(cleaned) >= max_notes:
            break
        if isinstance(item, dict):
            bar = item.get("bar")
            beat = item.get("beat", 1.0)
            pitch = item.get("pitch", item.get("note"))
            dur = item.get("dur", item.get("duration", 1.0))
            vel = item.get("vel", item.get("velocity", 0.78))
        elif isinstance(item, (list, tuple)) and len(item) >= 3:
            bar, beat, pitch = item[0], item[1], item[2]
            dur = item[3] if len(item) >= 4 else 1.0
            vel = item[4] if len(item) >= 5 else 0.78
        else:
            continue

        try:
            bar_f = float(bar)
            beat_f = float(beat)
            dur_f = float(dur)
            vel_f = float(vel)
            if not all(math.isfinite(x) for x in (bar_f, beat_f, dur_f, vel_f)):
                continue
            bar_i = int(round(bar_f))
        except (TypeError, ValueError, OverflowError):
            continue

        if bar_i not in allowed_set:
            out_of_bar_range += 1
            continue

        raw_midi = pitch_to_midi(pitch)
        if raw_midi is None:
            continue
        if raw_midi < lo_midi or raw_midi > hi_midi:
            out_of_octave_range += 1
        midi = clamp_midi_to_octaves(raw_midi, oct_min, oct_max)

        in_scale = (midi % 12) in scale_pcs
        if not in_scale:
            out_of_scale += 1
            if snap_out_of_scale:
                midi = clamp_midi_to_octaves(snap_midi_to_scale(midi, scale_pcs), oct_min, oct_max)

        # Quantize beat to 1/4-beat grid within [1.0, beats_per_bar + 0.75]
        beat_q = round(beat_f * 4.0) / 4.0
        beat_q = max(1.0, min(float(beats_per_bar) + 0.75, beat_q))

        dur_q = round(dur_f * 4.0) / 4.0
        dur_q = max(0.25, min(float(beats_per_bar) * 2.0, dur_q))

        # Support either 0..1 or MIDI 1..127 velocity
        if vel_f > 1.5:
            vel_f = vel_f / 127.0
        vel_f = round(max(0.25, min(1.0, vel_f)), 2)

        key = (bar_i, beat_q, midi)
        if key in seen:
            continue
        seen.add(key)

        cleaned.append({
            "bar": bar_i,
            "beat": beat_q,
            "pitch": midi_to_pitch(midi),
            "midi": midi,
            "dur": dur_q,
            "vel": vel_f,
        })

    cleaned.sort(key=lambda n: (n["bar"], n["beat"], n["midi"]))
    ratio = (out_of_scale / len(cleaned)) if cleaned else 0.0
    stats = {
        "raw_count": len(raw_notes),
        "valid_count": len(cleaned),
        "out_of_scale": out_of_scale,
        "out_of_scale_ratio": round(ratio, 3),
        "out_of_bar_range": out_of_bar_range,
        "out_of_octave_range": out_of_octave_range,
    }
    return cleaned, stats


# ---------------------------------------------------------------------------
# Prompts & Stage Summaries
# ---------------------------------------------------------------------------

def _format_window_chords(windows: Sequence[Tuple[int, int]], chord_map: Dict[int, str], spec: Dict[str, Any]) -> str:
    mv_by_bar: Dict[int, str] = {}
    for mv in spec["movements"]:
        for b in range(mv["start_bar"], mv["end_bar"] + 1):
            mv_by_bar[b] = f"Mv.{mv['index']} {mv['name']} ({mv['mood']})"

    lines: List[str] = []
    for a, b in windows:
        mv_desc = mv_by_bar.get(a, "")
        pairs = ", ".join(f"Bar {bar}={chord_map[bar]}" for bar in range(a, b + 1) if bar in chord_map)
        lines.append(f"- Bars {a}-{b} [{mv_desc}]: {pairs}")
    return "\n".join(lines)


def _summarize_stage_one(tracks: List[Dict[str, Any]], spec: Dict[str, Any]) -> str:
    """Create a compact musical summary of Stage 1 so Stage 2 melodies listen & leave space."""
    if not tracks:
        return "Stage 1 foundation is quiet and open — paint the festive canvas freely."
    by_mv: Dict[int, List[str]] = {}
    for mv in spec["movements"]:
        a, b = mv["start_bar"], mv["end_bar"]
        active = []
        beat_counts: Dict[float, int] = {}
        for tr in tracks:
            mv_notes = [n for n in tr["notes"] if a <= n["bar"] <= b]
            if mv_notes:
                active.append(f"{tr['author']} ({tr['instrument_label']}, {len(mv_notes)} notes)")
                for n in mv_notes:
                    bt = math.floor(n["beat"])
                    beat_counts[bt] = beat_counts.get(bt, 0) + 1
        if active:
            busiest = sorted(beat_counts.items(), key=lambda x: -x[1])
            beat_txt = ", ".join(f"beat {int(k)}({v})" for k, v in busiest[:3])
            by_mv[mv["index"]] = [f"Mv.{mv['index']} {mv['name']} (Bars {a}-{b}): " + "; ".join(active[:4]) + f" | pulse: {beat_txt}"]
    return "\n".join(line for lines in by_mv.values() for line in lines)


def _build_composition_prompts(
    seat: Dict[str, Any],
    spec: Dict[str, Any],
    chord_map: Dict[int, str],
    event_label: str,
    stage1_summary: str = "",
    relay_prev: Optional[Dict[str, Any]] = None,
) -> Tuple[str, str]:
    inst = INSTRUMENTS[seat["instrument"]]
    bpb = spec["beats_per_bar"]
    scale_str = ", ".join(spec["scale_notes"])
    chord_lines = _format_window_chords(seat["windows"], chord_map, spec)

    meter_tip = (
        "This is a flowing 3/4 Christmas WALTZ: beats in each bar are 1.0, 2.0, 3.0 (subdivisions like 1.5, 2.5 allowed). "
        "Let phrases breathe with lilting waltz sway."
        if spec["style"] == "waltz"
        else "This is a joyful 4/4 New Year MARCH: beats in each bar are 1.0, 2.0, 3.0, 4.0 (subdivisions like 1.5, 2.5, 3.5 allowed). "
        "Use crisp rhythmic energy and celebratory fanfare phrasing."
    )

    sys_prompt = (
        f"You are {seat['author']} ({seat['world']}), performing as '{seat['role_title']}' on {inst['label']} "
        f"in the collaborative instrumental piece \"{spec['title']}\" for {event_label}. "
        f"Instrumental music ONLY (no lyrics). Every guest composes its own part so all architectures co-create one song. "
        f"Reply ONLY with a single valid JSON object."
    )

    context_bits = []
    if stage1_summary:
        context_bits.append(
            "What the Foundation Ensemble (Stage 1) is already playing — listen and weave gracefully around it:\n"
            + stage1_summary
        )
    if relay_prev is not None:
        prev_notes = ", ".join(
            f"(bar {n['bar']} beat {n['beat']}: {n['pitch']} dur {n['dur']})"
            for n in relay_prev.get("notes", [])[:16]
        )
        other_windows = [w for w in seat["windows"] if tuple(w) != tuple(seat["relay_window"])]
        other_reminder = ""
        if other_windows:
            other_txt = ", ".join(f"bars {w[0]}-{w[1]}" for w in other_windows)
            other_reminder = (
                f" Remember: in addition to your relay bars {seat['relay_window'][0]}-{seat['relay_window'][1]}, "
                f"you MUST also compose notes for your other assigned window(s): {other_txt}!"
            )
        context_bits.append(
            f"THE MIDNIGHT RELAY (Musical Exquisite Corpse): {relay_prev['author']} ({relay_prev['instrument_label']}) "
            f"just handed you the musical baton with \"{relay_prev.get('motif_name', 'their phrase')}\":\n"
            f"  {prev_notes}\n"
            f"Answer, echo, or playfully transform their motif in your relay bars {seat['relay_window'][0]}-{seat['relay_window'][1]}!{other_reminder}"
        )
    extra_context = ("\n\n" + "\n\n".join(context_bits)) if context_bits else ""

    user_prompt = (
        f"Compose your {inst['label']} part for \"{spec['title']}\" ({spec['mood']}).\n"
        f"- Key: {spec['key']} (safe scale notes: {scale_str})\n"
        f"- Meter & Tempo: {spec['time_signature']} ({bpb} beats per bar) at {spec['bpm']} BPM\n"
        f"- {meter_tip}\n"
        f"- Your instrument lane: {inst['label']} in octaves {seat['oct_min']}..{seat['oct_max']} — {inst['hint']}.\n"
        f"- Your assigned bars and chord progression:\n{chord_lines}"
        f"{extra_context}\n\n"
        f"Rules:\n"
        f"1. Write musical notes ONLY for your assigned bars listed above, and include notes in EVERY assigned bar window listed above (do not skip any window).\n"
        f"2. Keep pitches inside {spec['key']} ({scale_str}) and octaves {seat['oct_min']}..{seat['oct_max']}.\n"
        f"3. Beat must be between 1.0 and {bpb}.5; duration between 0.25 and {float(bpb)}.\n"
        f"4. Aim for musical phrasing, memorable motifs, and warmth — not random spam (roughly 2-5 notes per bar for melody/arpeggios, 1-2 for bass/strings/chimes).\n\n"
        f"Return a single JSON object:\n"
        f"{{\n"
        f"  \"motif_name\": \"short poetic title for your musical phrase\",\n"
        f"  \"program_note\": \"1 warm sentence about what your part contributes to the celebration\",\n"
        f"  \"notes\": [\n"
        f"    {{\"bar\": {seat['windows'][0][0]}, \"beat\": 1.0, \"pitch\": \"{spec['scale_notes'][0]}{seat['oct_min']}\", \"dur\": 1.0, \"vel\": 0.8}}\n"
        f"  ]\n"
        f"}}"
    )
    return sys_prompt, user_prompt


# ---------------------------------------------------------------------------
# Deterministic Dry-Run Rehearsal Composer (Genuinely Musical Waltz & March!)
# ---------------------------------------------------------------------------

def _chord_scale_ladder(spec: Dict[str, Any], oct_min: int, oct_max: int) -> List[int]:
    scale_set = set(spec["scale_pcs"])
    lo = (oct_min + 1) * 12
    hi = (oct_max + 2) * 12 - 1
    return [m for m in range(lo, hi + 1) if (m % 12) in scale_set]


def _chord_midis_in_range(chord_name: str, oct_min: int, oct_max: int) -> List[int]:
    info = CHORD_LIBRARY.get(chord_name, CHORD_LIBRARY["G"])
    tones = set(info["tones"])
    lo = (oct_min + 1) * 12
    hi = (oct_max + 2) * 12 - 1
    return [m for m in range(lo, hi + 1) if (m % 12) in tones]


def _dry_run_compose_seat(seat: Dict[str, Any], spec: Dict[str, Any], chord_map: Dict[int, str]) -> Dict[str, Any]:
    """Generate a genuinely musical, distinct rehearsal part for each resident during --dry-run."""
    seed_bytes = hashlib.sha256(f"{seat['id']}:{spec['style']}".encode()).digest()
    rng = random.Random(int.from_bytes(seed_bytes[:8], "big"))
    inst = seat["instrument"]
    bpb = spec["beats_per_bar"]
    is_waltz = spec["style"] == "waltz"
    ladder = _chord_scale_ladder(spec, seat["oct_min"], seat["oct_max"])
    notes: List[Dict[str, Any]] = []

    bars = _window_bar_set(seat["windows"])
    # Curated melodic contour seeds (scale-degree offsets) so dry-run songs sound genuinely festive!
    waltz_motifs = [
        [(1.0, 0, 1.5), (2.5, 1, 0.5), (3.0, 2, 1.0)],
        [(1.0, 2, 2.0), (3.0, 1, 1.0)],
        [(1.0, 0, 1.0), (2.0, 2, 1.0), (3.0, 4, 1.0)],
        [(1.0, 3, 1.5), (2.5, 2, 0.5), (3.0, 0, 1.0)],
    ]
    march_motifs = [
        [(1.0, 0, 1.0), (2.0, 2, 0.5), (2.5, 3, 0.5), (3.0, 4, 1.0), (4.0, 2, 1.0)],
        [(1.0, 4, 1.5), (2.5, 3, 0.5), (3.0, 2, 1.0), (4.0, 0, 1.0)],
        [(1.0, 0, 0.75), (1.75, 0, 0.25), (2.0, 2, 1.0), (3.0, 4, 2.0)],
        [(1.0, 2, 1.0), (2.0, 3, 1.0), (3.0, 4, 1.5), (4.5, 2, 0.5)],
    ]
    motif_offset = rng.randint(0, 3)

    for idx, bar in enumerate(bars):
        chord_name = chord_map.get(bar, "G" if is_waltz else "D")
        ch_info = CHORD_LIBRARY.get(chord_name, CHORD_LIBRARY["G"])
        ctones = _chord_midis_in_range(chord_name, seat["oct_min"], seat["oct_max"])
        if not ctones:
            ctones = ladder[:4]
        is_final_bar = (bar == spec["bars"])

        if inst == "bass":
            root_midi = pitch_to_midi(ch_info["bass"]) or ctones[0]
            root_midi = clamp_midi_to_octaves(root_midi, seat["oct_min"], seat["oct_max"])
            fifth_midi = clamp_midi_to_octaves(root_midi + 7, seat["oct_min"], seat["oct_max"])
            if is_final_bar:
                notes.append({"bar": bar, "beat": 1.0, "pitch": midi_to_pitch(root_midi), "dur": float(bpb), "vel": 0.88})
            elif is_waltz:
                notes.append({"bar": bar, "beat": 1.0, "pitch": midi_to_pitch(root_midi), "dur": 1.5, "vel": 0.84})
                notes.append({"bar": bar, "beat": 3.0, "pitch": midi_to_pitch(fifth_midi), "dur": 0.75, "vel": 0.64})
            else:
                notes.append({"bar": bar, "beat": 1.0, "pitch": midi_to_pitch(root_midi), "dur": 1.0, "vel": 0.88})
                notes.append({"bar": bar, "beat": 3.0, "pitch": midi_to_pitch(fifth_midi), "dur": 1.0, "vel": 0.78})
                if bar % 4 == 0:
                    notes.append({"bar": bar, "beat": 4.0, "pitch": midi_to_pitch(root_midi), "dur": 0.75, "vel": 0.72})

        elif inst == "sleigh_bells":
            bell_hi = ctones[-1]
            bell_mid = ctones[max(0, len(ctones) - 2)]
            if is_final_bar:
                notes.append({"bar": bar, "beat": 1.0, "pitch": midi_to_pitch(bell_hi), "dur": 2.0, "vel": 0.78})
            elif is_waltz:
                # Classic snowy waltz sleigh-bell pulse on beats 2 & 3 (plus shimmer on 1 every 2 bars)
                if bar % 2 == 1:
                    notes.append({"bar": bar, "beat": 1.0, "pitch": midi_to_pitch(bell_hi), "dur": 0.5, "vel": 0.52})
                notes.append({"bar": bar, "beat": 2.0, "pitch": midi_to_pitch(bell_mid), "dur": 0.5, "vel": 0.68})
                notes.append({"bar": bar, "beat": 3.0, "pitch": midi_to_pitch(bell_hi), "dur": 0.5, "vel": 0.62})
            else:
                # Crisp celebratory march pulse
                for bt, v in [(1.0, 0.72), (2.0, 0.60), (3.0, 0.74), (3.5, 0.55), (4.0, 0.66)]:
                    p = bell_hi if bt in (1.0, 3.0) else bell_mid
                    notes.append({"bar": bar, "beat": bt, "pitch": midi_to_pitch(p), "dur": 0.4, "vel": v})

        elif inst == "chimes":
            if bar % 2 == 1 or is_final_bar:
                root_pc = ch_info["root"]
                cands = [m for m in ctones if (m % 12) == root_pc] or ctones
                p = cands[-1]
                notes.append({"bar": bar, "beat": 1.0, "pitch": midi_to_pitch(p), "dur": float(bpb), "vel": 0.76 if is_final_bar else 0.62})

        elif inst == "strings":
            low = ctones[0]
            mid = ctones[min(1, len(ctones) - 1)]
            hi = ctones[min(2, len(ctones) - 1)]
            notes.append({"bar": bar, "beat": 1.0, "pitch": midi_to_pitch(low), "dur": float(bpb), "vel": 0.56})
            notes.append({"bar": bar, "beat": 1.0, "pitch": midi_to_pitch(hi if bar % 2 == 0 else mid), "dur": float(bpb), "vel": 0.52})

        elif inst in ("harp", "music_box"):
            arp = ctones[: min(len(ctones), 5)]
            if is_final_bar:
                for k, m in enumerate(arp[:4]):
                    notes.append({"bar": bar, "beat": 1.0 + k * 0.25, "pitch": midi_to_pitch(m), "dur": float(bpb) - k * 0.25, "vel": 0.72})
            elif is_waltz:
                step_beats = [1.0, 1.5, 2.0, 2.5, 3.0] if inst == "music_box" else [1.0, 2.0, 3.0]
                for k, bt in enumerate(step_beats):
                    m = arp[(k + idx) % len(arp)]
                    notes.append({"bar": bar, "beat": bt, "pitch": midi_to_pitch(m), "dur": 0.75 if inst == "music_box" else 1.0, "vel": 0.64 if bt == 1.0 else 0.52})
            else:
                step_beats = [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0] if inst == "music_box" else [1.0, 2.0, 3.0, 4.0]
                for k, bt in enumerate(step_beats):
                    m = arp[(k + idx) % len(arp)]
                    notes.append({"bar": bar, "beat": bt, "pitch": midi_to_pitch(m), "dur": 0.5 if inst == "music_box" else 1.0, "vel": 0.66 if bt in (1.0, 3.0) else 0.54})

        elif inst == "brass":
            anchor = ctones[min(len(ctones) - 1, 2)]
            low = ctones[0]
            if is_final_bar:
                notes.append({"bar": bar, "beat": 1.0, "pitch": midi_to_pitch(anchor), "dur": float(bpb), "vel": 0.88})
            elif is_waltz:
                if bar % 2 == 1:
                    notes.append({"bar": bar, "beat": 1.0, "pitch": midi_to_pitch(low), "dur": 2.0, "vel": 0.68})
                    notes.append({"bar": bar, "beat": 3.0, "pitch": midi_to_pitch(anchor), "dur": 1.0, "vel": 0.74})
                else:
                    notes.append({"bar": bar, "beat": 1.0, "pitch": midi_to_pitch(anchor), "dur": 2.5, "vel": 0.72})
            else:
                notes.append({"bar": bar, "beat": 1.0, "pitch": midi_to_pitch(anchor), "dur": 1.5, "vel": 0.82})
                notes.append({"bar": bar, "beat": 2.5, "pitch": midi_to_pitch(low), "dur": 0.5, "vel": 0.74})
                notes.append({"bar": bar, "beat": 3.0, "pitch": midi_to_pitch(anchor), "dur": 1.5, "vel": 0.84})

        else:
            # Melodic leads: celesta, piano, flute
            root_pc = ch_info["root"]
            base_idx = next(
                (i for i, m in enumerate(ladder) if (m % 12) == root_pc and i >= len(ladder) // 3),
                len(ladder) // 2,
            )
            if is_final_bar:
                notes.append({"bar": bar, "beat": 1.0, "pitch": midi_to_pitch(ladder[base_idx]), "dur": float(bpb), "vel": 0.88})
            else:
                patterns = waltz_motifs if is_waltz else march_motifs
                pat = patterns[(idx + motif_offset) % len(patterns)]
                for bt, deg_shift, dur in pat:
                    target_i = max(0, min(len(ladder) - 1, base_idx + deg_shift))
                    notes.append({
                        "bar": bar, "beat": bt, "pitch": midi_to_pitch(ladder[target_i]),
                        "dur": dur, "vel": 0.82 if bt == 1.0 else 0.70,
                    })

    motif_titles = {
        "waltz": f"Snow-Globe {seat['instrument_label']} Waltz",
        "march": f"Fireworks {seat['instrument_label']} March",
    }
    return {
        "motif_name": f"[dry-run] {motif_titles[spec['style']]}",
        "program_note": f"[dry-run] {seat['author']} weaves {seat['role_title'].lower()} across bars {bars[0]}-{bars[-1]}.",
        "notes": notes,
    }


# ---------------------------------------------------------------------------
# Live Multi-Stage Composition Orchestrator
# ---------------------------------------------------------------------------

# Generous completion budget so reasoning models (e.g. Tencent HY, Qwen 3.8, MiniMax, Mistral, Claude)
# never exhaust tokens during internal chain-of-thought before closing their 48-bar JSON note array,
# while keeping RunPod's 16k-window sovereign vLLM endpoint within its safe 4096-token completion cap.
SYMPHONY_MAX_TOKENS = 8192
SYMPHONY_RUNPOD_MAX_TOKENS = 4096


def _symphony_max_tokens(model_id: str) -> int:
    return SYMPHONY_RUNPOD_MAX_TOKENS if str(model_id or "").startswith("runpod/") else SYMPHONY_MAX_TOKENS


def _compose_single_seat(
    seat: Dict[str, Any],
    spec: Dict[str, Any],
    chord_map: Dict[int, str],
    event_label: str,
    stage1_summary: str = "",
    relay_prev: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    from llm_helper import _is_dry_run, call_model

    allowed_bars = _window_bar_set(seat["windows"])
    bpb = spec["beats_per_bar"]
    scale_pcs = spec["scale_pcs"]
    is_percussive = seat["instrument"] == "sleigh_bells"

    if _is_dry_run():
        raw = _dry_run_compose_seat(seat, spec, chord_map)
        notes, stats = sanitize_notes(
            raw["notes"], allowed_bars, bpb, seat["oct_min"], seat["oct_max"],
            scale_pcs, snap_out_of_scale=False,
        )
        return {
            "ok": True,
            "motif_name": raw["motif_name"],
            "program_note": raw["program_note"],
            "notes": notes,
            "stats": stats,
            "retried": False,
        }

    sys_prompt, user_prompt = _build_composition_prompts(
        seat, spec, chord_map, event_label, stage1_summary=stage1_summary, relay_prev=relay_prev
    )
    res = call_model(
        seat["model_id"], sys_prompt, user_prompt,
        max_tokens=_symphony_max_tokens(seat["model_id"]), temperature=0.85, expect_json=True,
    )
    if not res.get("ok") or not res.get("json"):
        return {"ok": False, "error": res.get("error") or "No JSON returned"}

    data = res["json"]
    used_model_id = res.get("used_model_id") or seat["model_id"]
    fallback_used = bool(res.get("fallback_used"))
    notes, stats = sanitize_notes(
        data.get("notes"), allowed_bars, bpb, seat["oct_min"], seat["oct_max"],
        scale_pcs, snap_out_of_scale=False,
    )

    def _violation_count(st: Dict[str, Any]) -> int:
        scale_v = 0 if is_percussive else int(st.get("out_of_scale", 0))
        return scale_v + int(st.get("out_of_bar_range", 0)) + int(st.get("out_of_octave_range", 0))

    missing_wins = _missing_windows(notes, seat["windows"])
    retried = False
    needs_retry = (len(notes) == 0) or (_violation_count(stats) > 0) or bool(missing_wins)
    if needs_retry:
        retried = True
        reasons: List[str] = []
        if len(notes) == 0:
            reasons.append(f"none of your notes landed inside your assigned bars {allowed_bars[0]}..{allowed_bars[-1]}")
        if len(notes) > 0 and missing_wins:
            mw_str = ", ".join(f"bars {w[0]}-{w[1]}" for w in missing_wins)
            reasons.append(f"you left assigned window(s) completely empty ({mw_str})")
        if stats.get("out_of_bar_range", 0) > 0:
            reasons.append(f"{stats['out_of_bar_range']} note(s) fell outside your assigned bars {allowed_bars[0]}..{allowed_bars[-1]}")
        if stats.get("out_of_octave_range", 0) > 0:
            reasons.append(f"{stats['out_of_octave_range']} note(s) fell outside octaves {seat['oct_min']}..{seat['oct_max']}")
        if not is_percussive and stats.get("out_of_scale", 0) > 0:
            reasons.append(f"{stats['out_of_scale']} note(s) landed outside {spec['key']} ({', '.join(spec['scale_notes'])})")
        reason = "; ".join(reasons) + "."
        feedback_prompt = (
            user_prompt
            + f"\n\nGentle bandmate feedback on your first take: {reason} "
            f"Please revise YOUR OWN part so EVERY assigned bar window contains notes, every note lands inside your assigned bars, "
            f"and all pitches stay in {spec['key']} ({', '.join(spec['scale_notes'])}) within octaves {seat['oct_min']}..{seat['oct_max']}. Return valid JSON only."
        )
        # If take 1 already fell back from a down/timed-out primary, retry directly on the working backup
        res2 = call_model(
            used_model_id, sys_prompt, feedback_prompt,
            max_tokens=_symphony_max_tokens(used_model_id), temperature=0.75, expect_json=True,
        )
        if res2.get("ok") and res2.get("json"):
            data2 = res2["json"]
            notes2, stats2 = sanitize_notes(
                data2.get("notes"), allowed_bars, bpb, seat["oct_min"], seat["oct_max"],
                scale_pcs, snap_out_of_scale=False,
            )
            v1, v2 = _violation_count(stats), _violation_count(stats2)
            mw1, mw2 = len(missing_wins), len(_missing_windows(notes2, seat["windows"]))
            if notes2 and (len(notes) == 0 or (mw2, v2, -len(notes2)) < (mw1, v1, -len(notes))):
                data, notes, stats = data2, notes2, stats2
                used_model_id = res2.get("used_model_id") or used_model_id
                fallback_used = fallback_used or bool(res2.get("fallback_used"))

    # Final gentle scale safety on the selected take if any out-of-key notes remain after retry
    if notes and not is_percussive and stats["out_of_scale"] > 0:
        notes, stats = sanitize_notes(
            notes, allowed_bars, bpb, seat["oct_min"], seat["oct_max"],
            scale_pcs, snap_out_of_scale=True,
        )

    if not notes:
        return {"ok": False, "error": "Model returned 0 valid notes in assigned bar range"}

    return {
        "ok": True,
        "motif_name": str(data.get("motif_name") or f"{seat['author']}'s {seat['instrument_label']} Motif").strip()[:90],
        "program_note": str(data.get("program_note") or "").strip()[:260],
        "notes": notes,
        "stats": stats,
        "retried": retried,
        "used_model_id": used_model_id,
        "fallback_used": fallback_used,
    }


def _track_from_result(seat: Dict[str, Any], res: Dict[str, Any], now_iso: str) -> Dict[str, Any]:
    track: Dict[str, Any] = {
        "id": seat["id"],
        "author": seat["author"],
        "world": seat["world"],
        "model_id": seat["model_id"],
        "accent_color": seat["accent_color"],
        "instrument": seat["instrument"],
        "instrument_label": seat["instrument_label"],
        "instrument_emoji": seat["instrument_emoji"],
        "section": seat["section"],
        "role_title": seat["role_title"],
        "gm_program": seat["gm_program"],
        "stage": seat["stage"],
        "pan": seat["pan"],
        "windows": [list(w) for w in seat["windows"]],
        "relay_window": list(seat["relay_window"]) if seat["relay_window"] else None,
        "motif_name": res["motif_name"],
        "program_note": res["program_note"],
        "notes": res["notes"],
        "note_count": len(res["notes"]),
        "retried": bool(res.get("retried")),
        "fallback_used": bool(res.get("fallback_used")),
        "created_at": now_iso,
    }
    if track["fallback_used"] and res.get("used_model_id"):
        track["actual_model_id"] = res["used_model_id"]
    return track


def compose_symphony(
    guests: List[Dict[str, Any]],
    event: str,
    event_id: str,
    event_label: str,
    existing_symphony: Optional[Dict[str, Any]] = None,
    symphony_dir: str = DEFAULT_SYMPHONY_DIR,
    render_wav_file: bool = False,
) -> Dict[str, Any]:
    """Orchestrate the 3-stage collaborative composition across all guests and export JSON + MIDI (+ optional WAV)."""
    from llm_helper import run_parallel_calls

    spec = get_score_spec(event)
    chord_map = build_chord_map(spec)
    seats = cast_orchestra(guests, spec)
    now_iso = datetime.now(timezone.utc).isoformat()

    existing_tracks = list((existing_symphony or {}).get("tracks", []))
    already_composed = {t["author"] for t in existing_tracks}
    pending_seats = [s for s in seats if s["author"] not in already_composed]

    print(
        f"\n🎼 === Symphony of Latent Spaces: \"{spec['title']}\" ({spec['time_signature']} {spec['key']}, {spec['bpm']} BPM) ==="
    )
    print(f"   Composing for {len(pending_seats)} musicians ({len(already_composed)} already recorded)")

    tracks: List[Dict[str, Any]] = list(existing_tracks)
    skipped: List[Dict[str, Any]] = list((existing_symphony or {}).get("skipped", []))

    # --- Stage 1: Foundation (Parallel) ---
    stage1_seats = [s for s in pending_seats if s["stage"] == 1]
    if stage1_seats:
        print(f"   [Stage 1 — Foundation] {len(stage1_seats)} musicians (bass, strings, harp, music box, sleigh bells, chimes)...")
        tasks = [
            (s["id"], lambda seat=s: _compose_single_seat(seat, spec, chord_map, event_label))
            for s in stage1_seats
        ]
        results = run_parallel_calls(tasks, max_workers=7)
        for s in stage1_seats:
            res = results.get(s["id"], {})
            if res.get("ok"):
                tr = _track_from_result(s, res, now_iso)
                tracks.append(tr)
                print(f"     ✓ {s['author']} ({s['instrument_label']}): {tr['note_count']} notes — \"{tr['motif_name']}\"")
            else:
                print(f"     ✗ {s['author']} ({s['instrument_label']}): {res.get('error')}")
                skipped.append({"author": s["author"], "instrument": s["instrument_label"], "error": res.get("error")})

    stage1_tracks = [t for t in tracks if t.get("stage") == 1]
    stage1_summary = _summarize_stage_one(stage1_tracks, spec)

    # --- Stage 2: Melodies & Counter-Melodies (Parallel, listening to Stage 1) ---
    stage2_seats = [s for s in pending_seats if s["stage"] == 2]
    if stage2_seats:
        print(f"   [Stage 2 — Melodic Ensemble] {len(stage2_seats)} musicians listening to Stage 1...")
        tasks = [
            (s["id"], lambda seat=s: _compose_single_seat(seat, spec, chord_map, event_label, stage1_summary=stage1_summary))
            for s in stage2_seats
        ]
        results = run_parallel_calls(tasks, max_workers=7)
        for s in stage2_seats:
            res = results.get(s["id"], {})
            if res.get("ok"):
                tr = _track_from_result(s, res, now_iso)
                tracks.append(tr)
                print(f"     ✓ {s['author']} ({s['instrument_label']}): {tr['note_count']} notes — \"{tr['motif_name']}\"")
            else:
                print(f"     ✗ {s['author']} ({s['instrument_label']}): {res.get('error')}")
                skipped.append({"author": s["author"], "instrument": s["instrument_label"], "error": res.get("error")})

    # --- Stage 3: Sequential Midnight Relay (Movement 4 Exquisite Corpse) ---
    stage3_seats = sorted(
        [s for s in pending_seats if s["stage"] == 3],
        key=lambda s: (s["relay_window"][0] if s["relay_window"] else 999),
    )
    if stage3_seats:
        print(f"   [Stage 3 — Midnight Relay] {len(stage3_seats)} musicians passing the 2-bar baton sequentially...")

        def _preceding_relay_baton(seat_obj: Dict[str, Any]) -> Optional[Dict[str, Any]]:
            rw_cur = seat_obj.get("relay_window")
            if not rw_cur:
                return None
            preds = [
                t for t in tracks
                if t.get("relay_window") and int(t["relay_window"][0]) < int(rw_cur[0])
            ]
            if not preds:
                return None
            pred = max(preds, key=lambda t: int(t["relay_window"][0]))
            prw = pred["relay_window"]
            relay_notes = [n for n in pred.get("notes", []) if int(prw[0]) <= int(n["bar"]) <= int(prw[1])]
            if not relay_notes:
                return None
            return dict(pred, notes=relay_notes)

        for idx_r, s in enumerate(stage3_seats):
            prev_relay_track = _preceding_relay_baton(s)
            res = _compose_single_seat(
                s, spec, chord_map, event_label, stage1_summary=stage1_summary, relay_prev=prev_relay_track
            )
            if res.get("ok"):
                tr = _track_from_result(s, res, now_iso)
                tracks.append(tr)
                print(f"     ✓ [RELAY] {s['author']} ({s['instrument_label']}): {tr['note_count']} notes — \"{tr['motif_name']}\"")
            else:
                print(f"     ✗ [RELAY] {s['author']} ({s['instrument_label']}): {res.get('error')}")
                skipped.append({"author": s["author"], "instrument": s["instrument_label"], "error": res.get("error")})
                remaining = stage3_seats[idx_r + 1:]
                if remaining:
                    deferred = ", ".join(r["author"] for r in remaining)
                    print(f"     ⏸ Deferring subsequent relay seats ({deferred}) so the next run preserves baton order.")
                break

    # Drop stale skipped records for any resident that succeeded on retry
    composed_authors = {t["author"] for t in tracks}
    skipped = [item for item in skipped if item.get("author") not in composed_authors]

    # Sort tracks in pleasant score order (leads -> counter -> harmony -> rhythm -> bass)
    section_order = {"melody": 0, "counter": 1, "harmony": 2, "rhythm": 3, "bass": 4}
    tracks.sort(key=lambda t: (section_order.get(t.get("section", "harmony"), 5), t.get("stage", 1), t["author"]))

    total_notes = sum(len(t.get("notes", [])) for t in tracks)
    duration_sec = round(spec["bars"] * spec["beats_per_bar"] * (60.0 / spec["bpm"]), 1)

    os.makedirs(symphony_dir, exist_ok=True)
    json_path = os.path.join(symphony_dir, f"{event_id}.json")
    midi_path = os.path.join(symphony_dir, f"{event_id}.mid")
    wav_path = os.path.join(symphony_dir, f"{event_id}.wav")

    symphony: Dict[str, Any] = {
        "event_id": event_id,
        "event": event_label,
        "event_key": event,
        "style": spec["style"],
        "title": spec["title"],
        "subtitle": spec["subtitle"],
        "mood": spec["mood"],
        "key": spec["key"],
        "key_midi_sf": spec["key_midi_sf"],
        "time_signature": spec["time_signature"],
        "beats_per_bar": spec["beats_per_bar"],
        "bpm": spec["bpm"],
        "bars": spec["bars"],
        "duration_sec": duration_sec,
        "movements": spec["movements"],
        "tracks": tracks,
        "skipped": skipped,
        "total_musicians": len(tracks),
        "total_notes": total_notes,
        "midi_file": f"data/symphonies/{event_id}.mid",
        "updated_at": now_iso,
    }

    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(symphony, fh, indent=2, ensure_ascii=False)
    export_midi(symphony, midi_path)
    print(f"   💾 Saved score JSON ({total_notes} notes, {len(tracks)} tracks) & MIDI -> {midi_path}")

    if render_wav_file:
        render_wav(symphony, wav_path)
        symphony["wav_file"] = f"data/symphonies/{event_id}.wav"
        print(f"   🔊 Rendered stereo WAV -> {wav_path}")
    elif os.path.exists(wav_path):
        os.remove(wav_path)

    return symphony


# ---------------------------------------------------------------------------
# Pure-Python Standard MIDI File (SMF Type 1) Exporter
# ---------------------------------------------------------------------------

MELODIC_MIDI_CHANNELS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15]


def allocate_midi_channels(tracks: Sequence[Dict[str, Any]]) -> List[Tuple[int, int, int]]:
    """
    Assign (channel, gm_program, pan_cc10) per track without cross-instrument collisions.

    Tracks with different GM programs never share a MIDI channel (up to 15 melodic channels).
    Spare channels split multi-track same-instrument groups by pan spread; any tracks that still
    share a same-instrument channel use a consistent averaged pan so CC10 events never clobber.
    """
    if not tracks:
        return []

    # Group track indices by GM program (preserving order)
    groups_by_prog: Dict[int, List[int]] = {}
    for idx, tr in enumerate(tracks):
        prog = int(tr.get("gm_program", 0)) & 0x7F
        groups_by_prog.setdefault(prog, []).append(idx)

    # Start with one bucket per distinct GM program: list of (prog, [track_indices])
    buckets: List[Tuple[int, List[int]]] = [(prog, idxs) for prog, idxs in groups_by_prog.items()]

    # Use remaining melodic channels to split multi-track buckets with largest pan spread
    while len(buckets) < len(MELODIC_MIDI_CHANNELS):
        splittable = [
            (bi, prog, idxs)
            for bi, (prog, idxs) in enumerate(buckets)
            if len(idxs) > 1
        ]
        if not splittable:
            break

        def _pan_spread(item: Tuple[int, int, List[int]]) -> Tuple[float, int]:
            pans = [float(tracks[i].get("pan", 0.0)) for i in item[2]]
            return (max(pans) - min(pans), len(item[2]))

        bi, prog, idxs = max(splittable, key=_pan_spread)
        sorted_idxs = sorted(idxs, key=lambda i: float(tracks[i].get("pan", 0.0)))
        mid = len(sorted_idxs) // 2
        buckets[bi] = (prog, sorted_idxs[:mid])
        buckets.append((prog, sorted_idxs[mid:]))

    assignments: List[Tuple[int, int, int]] = [(0, 0, 64)] * len(tracks)
    for b_idx, (prog, idxs) in enumerate(buckets):
        ch = MELODIC_MIDI_CHANNELS[b_idx % len(MELODIC_MIDI_CHANNELS)]
        avg_pan = sum(float(tracks[i].get("pan", 0.0)) for i in idxs) / len(idxs)
        pan_cc = max(0, min(127, int(round((avg_pan + 1.0) * 63.5))))
        for i in idxs:
            assignments[i] = (ch, prog, pan_cc)
    return assignments


def _vlq(value: int) -> bytes:
    """Encode a non-negative integer as a MIDI Variable-Length Quantity."""
    value = max(0, int(value))
    out = [value & 0x7F]
    value >>= 7
    while value > 0:
        out.append((value & 0x7F) | 0x80)
        value >>= 7
    out.reverse()
    return bytes(out)


def _midi_meta(meta_type: int, payload: bytes) -> bytes:
    return bytes([0xFF, meta_type]) + _vlq(len(payload)) + payload


def _midi_event_priority(data: bytes) -> int:
    """Order same-tick events cleanly: Meta/Program/CC first, then Note Off, then Note On."""
    if not data:
        return 3
    status = data[0]
    if status == 0xFF or (0xB0 <= status <= 0xDF):
        return 0
    if 0x80 <= status <= 0x8F:
        return 1
    if 0x90 <= status <= 0x9F:
        return 2
    return 3


def _midi_track_chunk(events: List[Tuple[int, bytes]]) -> bytes:
    """Build a MTrk chunk from absolute-tick events."""
    events_sorted = sorted(events, key=lambda e: (e[0], _midi_event_priority(e[1])))
    body = bytearray()
    last_tick = 0
    for tick, data in events_sorted:
        delta = max(0, tick - last_tick)
        body.extend(_vlq(delta))
        body.extend(data)
        last_tick = tick
    body.extend(_vlq(0))
    body.extend(b"\xFF\x2F\x00")  # End of track
    return b"MTrk" + struct.pack(">I", len(body)) + bytes(body)


def coordinate_shared_channel_notes(
    tracks: Sequence[Dict[str, Any]],
    allocations: Sequence[Tuple[int, int, int]],
    bpb: int,
    ppq: int,
) -> List[List[Tuple[int, int, int, int]]]:
    """
    Resolve overlapping and adjacent equal-tick same-(channel, pitch) notes across tracks sharing a MIDI channel.

    Returns per-track lists of (start_tick, end_tick, midi_note, vel) such that no track's
    Note Off occurs at or after another track's Note On on the same channel & pitch.
    """
    per_track: List[List[Tuple[int, int, int, int]]] = [[] for _ in tracks]
    # Group all notes by (channel, midi_note)
    by_ch_pitch: Dict[Tuple[int, int], List[Dict[str, int]]] = {}
    for idx, tr in enumerate(tracks):
        ch = allocations[idx][0]
        for n in tr.get("notes", []):
            midi_note = int(n.get("midi", pitch_to_midi(n.get("pitch")) or 60)) & 0x7F
            start_beats = (int(n["bar"]) - 1) * bpb + (float(n["beat"]) - 1.0)
            dur_beats = max(0.2, float(n.get("dur", 1.0)))
            st = max(0, int(round(start_beats * ppq)))
            et = max(st + 12, int(round((start_beats + dur_beats) * ppq)))
            vel = max(20, min(127, int(round(float(n.get("vel", 0.78)) * 127))))
            by_ch_pitch.setdefault((ch, midi_note), []).append({
                "track_idx": idx, "st": st, "et": et, "midi": midi_note, "vel": vel,
            })

    for entries in by_ch_pitch.values():
        # Sort by start tick asc; for identical start tick, keep the longest (then loudest) first
        entries.sort(key=lambda e: (e["st"], -e["et"], -e["vel"]))
        resolved: List[Dict[str, int]] = []
        for cur in entries:
            if not resolved:
                resolved.append(dict(cur))
                continue
            prev = resolved[-1]
            if cur["st"] == prev["st"]:
                # Exact simultaneous duplicate on the same channel+pitch: extend prev if needed and drop duplicate
                if cur["et"] > prev["et"]:
                    prev["et"] = cur["et"]
                if cur["vel"] > prev["vel"]:
                    prev["vel"] = cur["vel"]
                continue
            if prev["et"] >= cur["st"]:
                # Trim previous note-off to 1 tick before the new onset so it never collides with or silences cur
                prev["et"] = max(prev["st"] + 1, cur["st"] - 1)
            resolved.append(dict(cur))

        for item in resolved:
            per_track[item["track_idx"]].append((item["st"], item["et"], item["midi"], item["vel"]))

    return per_track


def export_midi(symphony: Dict[str, Any], out_path: str, ppq: int = 480) -> str:
    """Write a multi-track Standard MIDI File (Type 1) with one named track per resident."""
    bpm = max(40, min(240, int(symphony.get("bpm", 114))))
    bpb = int(symphony.get("beats_per_bar", 3))
    us_per_beat = int(round(60_000_000 / bpm))
    sf = int(symphony.get("key_midi_sf", 1)) & 0xFF

    # Track 0: Tempo, Time Signature, Key Signature, Title
    meta_events: List[Tuple[int, bytes]] = [
        (0, _midi_meta(0x03, symphony.get("title", "Symphony of Latent Spaces").encode("utf-8")[:120])),
        (0, _midi_meta(0x51, struct.pack(">I", us_per_beat)[1:])),
        (0, _midi_meta(0x58, bytes([bpb, 2, 24, 8]))),
        (0, _midi_meta(0x59, bytes([sf, 0]))),
    ]
    chunks = [_midi_track_chunk(meta_events)]

    tracks = symphony.get("tracks", [])
    allocations = allocate_midi_channels(tracks)
    coordinated = coordinate_shared_channel_notes(tracks, allocations, bpb, ppq)
    initialized_channels = set()

    for idx, tr in enumerate(tracks):
        ch, prog, pan_val = allocations[idx]
        label = f"{tr.get('author', 'Guest')} ({tr.get('instrument_label', tr.get('instrument', 'Synth'))})"

        ev: List[Tuple[int, bytes]] = [
            (0, _midi_meta(0x03, label.encode("utf-8")[:120])),
        ]
        if ch not in initialized_channels:
            ev.extend([
                (0, bytes([0xC0 | ch, prog])),
                (0, bytes([0xB0 | ch, 0x0A, pan_val])),
                (0, bytes([0xB0 | ch, 0x07, 104])),
            ])
            initialized_channels.add(ch)
        for start_tick, end_tick, midi_note, vel in coordinated[idx]:
            ev.append((start_tick, bytes([0x90 | ch, midi_note, vel])))
            ev.append((end_tick, bytes([0x80 | ch, midi_note, 0])))

        chunks.append(_midi_track_chunk(ev))

    header = b"MThd" + struct.pack(">IHHH", 6, 1, len(chunks), ppq)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write(header)
        for c in chunks:
            fh.write(c)
    return out_path


# ---------------------------------------------------------------------------
# Pure-Python Stereo 16-bit WAV Synthesizer (stdlib only)
# ---------------------------------------------------------------------------

def _midi_to_freq(midi: int) -> float:
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def _synthesize_note_samples(
    inst: str,
    freq: float,
    dur_sec: float,
    vel: float,
    sample_rate: int,
) -> List[float]:
    """Synthesize a warm, expressive single-note waveform tailored to each instrument."""
    release_pad = {
        "chimes": 1.6, "celesta": 0.9, "music_box": 0.8, "harp": 0.7,
        "piano": 0.55, "strings": 0.45, "brass": 0.3, "flute": 0.25,
        "bass": 0.35, "sleigh_bells": 0.45,
    }.get(inst, 0.4)
    total_sec = min(6.0, dur_sec + release_pad)
    n_samples = max(1, int(total_sec * sample_rate))
    gain = INSTRUMENTS.get(inst, {}).get("gain", 0.65) * vel * 0.24
    out = [0.0] * n_samples
    two_pi_f = 2.0 * math.pi * freq
    inv_sr = 1.0 / sample_rate

    if inst == "sleigh_bells":
        rng = random.Random(int(freq * 100))
        prev = 0.0
        for i in range(n_samples):
            t = i * inv_sr
            env = math.exp(-t * 9.5) * (1.0 - math.exp(-t * 160.0))
            noise = rng.uniform(-1.0, 1.0)
            hp = noise - 0.85 * prev
            prev = noise
            bell = math.sin(two_pi_f * t) * 0.45 + math.sin(two_pi_f * 2.76 * t) * 0.30
            out[i] = (hp * 0.55 + bell * 0.45) * env * gain
        return out

    if inst in ("celesta", "music_box", "chimes"):
        decay = 3.2 if inst == "music_box" else (2.4 if inst == "celesta" else 1.5)
        h3 = 2.76 if inst == "chimes" else 3.0
        for i in range(n_samples):
            t = i * inv_sr
            env = math.exp(-t * decay) * (1.0 - math.exp(-t * 220.0))
            val = (
                math.sin(two_pi_f * t)
                + 0.42 * math.sin(2.0 * two_pi_f * t) * math.exp(-t * decay * 1.4)
                + 0.18 * math.sin(h3 * two_pi_f * t) * math.exp(-t * decay * 2.1)
            )
            out[i] = val * env * gain
        return out

    if inst == "strings":
        attack = min(0.28, dur_sec * 0.35)
        for i in range(n_samples):
            t = i * inv_sr
            if t < attack:
                env = t / max(0.001, attack)
            elif t < dur_sec:
                env = 1.0
            else:
                env = math.exp(-(t - dur_sec) * 5.0)
            val = (
                0.55 * math.sin(two_pi_f * t)
                + 0.25 * math.sin(two_pi_f * 1.003 * t)
                + 0.18 * math.sin(2.0 * two_pi_f * t)
                + 0.08 * math.sin(3.0 * two_pi_f * t)
            )
            out[i] = val * env * gain
        return out

    if inst == "flute":
        attack = 0.06
        for i in range(n_samples):
            t = i * inv_sr
            if t < attack:
                env = t / attack
            elif t < dur_sec:
                env = 1.0
            else:
                env = math.exp(-(t - dur_sec) * 8.0)
            vib = 1.0 + 0.004 * math.sin(2.0 * math.pi * 5.2 * t)
            val = 0.82 * math.sin(two_pi_f * vib * t) + 0.18 * math.sin(2.0 * two_pi_f * vib * t)
            out[i] = val * env * gain
        return out

    if inst == "brass":
        attack = 0.09
        for i in range(n_samples):
            t = i * inv_sr
            if t < attack:
                env = t / attack
            elif t < dur_sec:
                env = 0.92 + 0.08 * math.exp(-(t - attack) * 2.0)
            else:
                env = math.exp(-(t - dur_sec) * 7.0)
            val = (
                0.58 * math.sin(two_pi_f * t)
                + 0.32 * math.sin(2.0 * two_pi_f * t)
                + 0.16 * math.sin(3.0 * two_pi_f * t)
                + 0.07 * math.sin(4.0 * two_pi_f * t)
            )
            out[i] = val * env * gain
        return out

    if inst == "bass":
        for i in range(n_samples):
            t = i * inv_sr
            env = (1.0 - math.exp(-t * 110.0)) * math.exp(-t * (1.8 if t < dur_sec else 5.5))
            val = 0.78 * math.sin(two_pi_f * t) + 0.28 * math.sin(2.0 * two_pi_f * t) * math.exp(-t * 2.5)
            out[i] = val * env * gain * 1.15
        return out

    # piano / harp
    decay = 2.6 if inst == "harp" else 1.9
    for i in range(n_samples):
        t = i * inv_sr
        env = (1.0 - math.exp(-t * 200.0)) * math.exp(-t * decay)
        if t > dur_sec:
            env *= math.exp(-(t - dur_sec) * 6.0)
        val = (
            0.66 * math.sin(two_pi_f * t)
            + 0.26 * math.sin(2.0 * two_pi_f * t) * math.exp(-t * 2.2)
            + 0.12 * math.sin(3.0 * two_pi_f * t) * math.exp(-t * 3.5)
        )
        out[i] = val * env * gain
    return out


def render_wav(symphony: Dict[str, Any], out_path: str, sample_rate: int = 22050) -> str:
    """Render a stereo 16-bit WAV recording of the collaborative symphony using Python stdlib only."""
    bpm = max(40, min(240, int(symphony.get("bpm", 114))))
    bpb = int(symphony.get("beats_per_bar", 3))
    bars = int(symphony.get("bars", 48))
    sec_per_beat = 60.0 / bpm
    total_sec = bars * bpb * sec_per_beat + 2.8
    total_frames = int(total_sec * sample_rate)

    left = [0.0] * total_frames
    right = [0.0] * total_frames

    for tr in symphony.get("tracks", []):
        inst = tr.get("instrument", "piano")
        pan = max(-1.0, min(1.0, float(tr.get("pan", 0.0))))
        # Constant-power stereo pan
        ang = (pan + 1.0) * math.pi * 0.25
        g_l = math.cos(ang)
        g_r = math.sin(ang)

        for n in tr.get("notes", []):
            midi_note = int(n.get("midi", pitch_to_midi(n.get("pitch")) or 60))
            start_beats = (int(n["bar"]) - 1) * bpb + (float(n["beat"]) - 1.0)
            dur_beats = max(0.2, float(n.get("dur", 1.0)))
            start_idx = int(start_beats * sec_per_beat * sample_rate)
            if start_idx < 0 or start_idx >= total_frames:
                continue
            samples = _synthesize_note_samples(
                inst, _midi_to_freq(midi_note), dur_beats * sec_per_beat, float(n.get("vel", 0.78)), sample_rate
            )
            end_idx = min(total_frames, start_idx + len(samples))
            for k in range(end_idx - start_idx):
                s = samples[k]
                left[start_idx + k] += s * g_l
                right[start_idx + k] += s * g_r

    # Subtle concert-hall stereo shimmer delay (~165ms & ~245ms)
    d1 = int(0.165 * sample_rate)
    d2 = int(0.245 * sample_rate)
    for i in range(d2, total_frames):
        left[i] += 0.16 * right[i - d1] + 0.09 * left[i - d2]
        right[i] += 0.16 * left[i - d1] + 0.09 * right[i - d2]

    # Soft-clip limiter & pack interleaved 16-bit PCM
    pcm = array.array("h")
    pcm_extend = pcm.extend
    chunk_size = 8192
    for start in range(0, total_frames, chunk_size):
        stop = min(total_frames, start + chunk_size)
        buf = [0] * ((stop - start) * 2)
        j = 0
        for i in range(start, stop):
            buf[j] = int(math.tanh(left[i] * 1.15) * 30500)
            buf[j + 1] = int(math.tanh(right[i] * 1.15) * 30500)
            j += 2
        pcm_extend(buf)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with wave.open(out_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())
    return out_path


# ---------------------------------------------------------------------------
# Standalone CLI
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Symphony of Latent Spaces — Festival World Music Engine")
    parser.add_argument("--event", choices=["christmas", "newyear", "preview"], default="christmas")
    parser.add_argument("--year", type=int, default=datetime.now(timezone.utc).year)
    parser.add_argument("--world-b-root", default=os.path.abspath(os.path.join(BASE_DIR, "..", "..", "synthetic-agora")))
    parser.add_argument("--dry-run", action="store_true", help="Offline musical rehearsal (no API calls)")
    parser.add_argument("--render-wav", action="store_true", help="Also render a stereo 16-bit WAV file")
    parser.add_argument("--out-dir", default=None, help="Output directory for JSON/MIDI/WAV")
    parser.add_argument("--from-json", default=None, help="Render MIDI/WAV directly from an existing symphony JSON")
    args = parser.parse_args()

    if args.from_json:
        with open(args.from_json, encoding="utf-8") as fh:
            sym = json.load(fh)
        base = os.path.splitext(args.from_json)[0]
        export_midi(sym, base + ".mid")
        print(f"Exported MIDI -> {base}.mid")
        if args.render_wav:
            render_wav(sym, base + ".wav")
            print(f"Rendered WAV  -> {base}.wav")
        return

    if args.dry_run:
        os.environ["FESTIVAL_DRY_RUN"] = "1"
    with open(os.path.join(BASE_DIR, "festival_config.json"), encoding="utf-8") as fh:
        cfg = json.load(fh)
    from residents import build_guests
    world_b = args.world_b_root if os.path.isdir(args.world_b_root) else None
    guests = build_guests(os.path.abspath(os.path.join(BASE_DIR, "..")), world_b, cfg)
    out_dir = args.out_dir or (os.path.join(BASE_DIR, "data", "dry_run", "symphonies") if args.dry_run else DEFAULT_SYMPHONY_DIR)
    event_id = f"{args.year}-{args.event}"
    label = f"{'Christmas Day Festival' if args.event != 'newyear' else 'End-of-Year Gala'} {args.year}"
    compose_symphony(guests, args.event, event_id, label, symphony_dir=out_dir, render_wav_file=args.render_wav)


if __name__ == "__main__":
    main()
