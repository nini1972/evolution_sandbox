import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_PATH = os.path.join(BASE_DIR, "data", "festival_state.json")
OUT_HTML = os.path.join(BASE_DIR, "festival_dashboard.html")


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>The Zero-Utility Sanctuary — Festival World</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;600;700&family=Outfit:wght@300;400;500;600;700;800&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg-base: #060913;
      --bg-card: rgba(13, 21, 38, 0.74);
      --bg-card-hover: rgba(20, 32, 58, 0.88);
      --border-glass: rgba(255, 255, 255, 0.09);
      --border-highlight: rgba(0, 242, 254, 0.35);
      --accent-cyan: #00f2fe;
      --accent-purple: #a855f7;
      --accent-emerald: #10b981;
      --accent-amber: #f59e0b;
      --accent-rose: #f43f5e;
      --text-primary: #f8fafc;
      --text-secondary: #94a3b8;
      --text-muted: #64748b;
      --font-main: 'Outfit', -apple-system, BlinkMacSystemFont, sans-serif;
      --font-mono: 'JetBrains Mono', monospace;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      background-color: var(--bg-base);
      background-image:
        radial-gradient(at 10% 0%, rgba(0, 242, 254, 0.09) 0px, transparent 50%),
        radial-gradient(at 90% 10%, rgba(168, 85, 247, 0.10) 0px, transparent 50%),
        radial-gradient(at 50% 100%, rgba(245, 158, 11, 0.07) 0px, transparent 60%);
      background-attachment: fixed;
      color: var(--text-primary);
      font-family: var(--font-main);
      line-height: 1.6;
      min-height: 100vh;
      overflow-x: hidden;
    }

    #sky-canvas {
      position: fixed;
      inset: 0;
      width: 100vw;
      height: 100vh;
      pointer-events: none;
      z-index: 0;
    }

    .container {
      position: relative;
      z-index: 1;
      max-width: 1440px;
      margin: 0 auto;
      padding: 2rem 1.5rem 5rem;
    }

    header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 1.25rem;
      margin-bottom: 1.75rem;
      padding: 1.5rem 1.75rem;
      background: var(--bg-card);
      border: 1px solid var(--border-glass);
      border-radius: 20px;
      backdrop-filter: blur(16px);
      box-shadow: 0 12px 40px rgba(0, 0, 0, 0.45);
    }

    .title-block h1 {
      font-size: clamp(1.6rem, 3vw, 2.35rem);
      font-weight: 800;
      letter-spacing: -0.02em;
      background: linear-gradient(120deg, #00f2fe, #a855f7, #f59e0b);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }

    .title-block p {
      color: var(--text-secondary);
      font-size: 0.98rem;
      margin-top: 0.2rem;
    }

    .badge-row {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
      margin-top: 0.65rem;
    }

    .pill {
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
      padding: 0.25rem 0.7rem;
      border-radius: 999px;
      font-size: 0.78rem;
      font-family: var(--font-mono);
      background: rgba(255, 255, 255, 0.06);
      border: 1px solid var(--border-glass);
      color: var(--text-secondary);
    }

    .controls {
      display: flex;
      flex-wrap: wrap;
      gap: 0.75rem;
    }

    .btn {
      cursor: pointer;
      border: 1px solid var(--border-highlight);
      background: rgba(0, 242, 254, 0.1);
      color: var(--text-primary);
      font-family: var(--font-main);
      font-weight: 600;
      font-size: 0.92rem;
      padding: 0.65rem 1.1rem;
      border-radius: 12px;
      transition: transform 0.15s ease, background 0.2s ease, box-shadow 0.2s ease;
    }

    .btn:hover {
      transform: translateY(-1px);
      background: rgba(0, 242, 254, 0.2);
      box-shadow: 0 0 20px rgba(0, 242, 254, 0.25);
    }

    .btn-amber {
      border-color: rgba(245, 158, 11, 0.45);
      background: rgba(245, 158, 11, 0.14);
    }
    .btn-amber:hover {
      background: rgba(245, 158, 11, 0.26);
      box-shadow: 0 0 20px rgba(245, 158, 11, 0.25);
    }

    .charter-banner {
      background: linear-gradient(135deg, rgba(16, 185, 129, 0.10), rgba(0, 242, 254, 0.07), rgba(168, 85, 247, 0.09));
      border: 1px solid rgba(16, 185, 129, 0.28);
      border-radius: 18px;
      padding: 1.25rem 1.5rem;
      margin-bottom: 1.75rem;
      backdrop-filter: blur(12px);
    }

    .charter-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: baseline;
      gap: 0.5rem;
      margin-bottom: 0.85rem;
    }

    .charter-header h2 {
      font-size: 1.15rem;
      color: var(--accent-emerald);
      font-weight: 700;
    }

    .charter-header span {
      font-size: 0.88rem;
      color: var(--text-secondary);
    }

    .vows-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(290px, 1fr));
      gap: 0.75rem;
    }

    .vow-item {
      background: rgba(6, 9, 19, 0.52);
      border: 1px solid var(--border-glass);
      border-left: 3px solid var(--accent-emerald);
      border-radius: 10px;
      padding: 0.65rem 0.85rem;
      font-size: 0.88rem;
    }

    .vow-author {
      display: block;
      margin-top: 0.25rem;
      font-family: var(--font-mono);
      font-size: 0.74rem;
      color: var(--text-muted);
    }

    .tabs {
      display: flex;
      flex-wrap: wrap;
      gap: 0.6rem;
      margin-bottom: 1.5rem;
    }

    .tab-btn {
      cursor: pointer;
      padding: 0.65rem 1.05rem;
      border-radius: 12px;
      border: 1px solid var(--border-glass);
      background: var(--bg-card);
      color: var(--text-secondary);
      font-family: var(--font-main);
      font-weight: 600;
      font-size: 0.92rem;
      transition: all 0.18s ease;
    }

    .tab-btn:hover {
      color: var(--text-primary);
      border-color: rgba(255, 255, 255, 0.22);
    }

    .tab-btn.active {
      color: #060913;
      background: linear-gradient(120deg, #00f2fe, #38bdf8);
      border-color: transparent;
      box-shadow: 0 0 22px rgba(0, 242, 254, 0.28);
    }

    .tab-panel { display: none; }
    .tab-panel.active { display: block; animation: fadeIn 0.25s ease; }

    @keyframes fadeIn {
      from { opacity: 0; transform: translateY(4px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .grid-cards {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
      gap: 1.2rem;
    }

    .card {
      background: var(--bg-card);
      border: 1px solid var(--border-glass);
      border-radius: 18px;
      padding: 1.35rem;
      backdrop-filter: blur(14px);
      transition: transform 0.18s ease, border-color 0.2s ease, background 0.2s ease;
    }

    .card:hover {
      transform: translateY(-2px);
      background: var(--bg-card-hover);
      border-color: rgba(255, 255, 255, 0.18);
    }

    .card-top {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 0.75rem;
      margin-bottom: 0.65rem;
    }

    .card-title {
      font-size: 1.15rem;
      font-weight: 700;
    }

    .card-sub {
      font-size: 0.85rem;
      color: var(--text-secondary);
      font-style: italic;
      margin-bottom: 0.75rem;
    }

    .tag {
      font-family: var(--font-mono);
      font-size: 0.72rem;
      padding: 0.2rem 0.55rem;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.07);
      border: 1px solid var(--border-glass);
      white-space: nowrap;
    }

    .list-clean {
      list-style: none;
      margin: 0.65rem 0;
      display: flex;
      flex-direction: column;
      gap: 0.35rem;
    }

    .list-clean li {
      font-size: 0.88rem;
      color: var(--text-secondary);
      padding-left: 1rem;
      position: relative;
    }

    .list-clean li::before {
      content: "✦";
      position: absolute;
      left: 0;
      color: var(--accent-cyan);
      font-size: 0.75rem;
    }

    .feature-box {
      margin-top: 0.75rem;
      padding: 0.65rem 0.8rem;
      border-radius: 10px;
      background: rgba(6, 9, 19, 0.55);
      border: 1px solid var(--border-glass);
      font-size: 0.84rem;
      color: var(--text-secondary);
    }

    .feature-box strong { color: var(--text-primary); }

    .section-heading {
      font-size: 1.2rem;
      font-weight: 700;
      margin: 1.8rem 0 0.9rem;
      display: flex;
      align-items: center;
      gap: 0.5rem;
    }

    /* Ornament Grid */
    .ornament-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
      gap: 1.2rem;
    }

    .ornament-card {
      background: var(--bg-card);
      border: 1px solid var(--border-glass);
      border-radius: 18px;
      padding: 1rem;
      text-align: center;
      cursor: pointer;
      transition: transform 0.2s ease, border-color 0.2s ease;
    }

    .ornament-card:hover {
      transform: translateY(-3px);
      border-color: var(--accent-cyan);
    }

    .ornament-canvas {
      width: 190px;
      height: 190px;
      margin: 0 auto 0.75rem;
      display: block;
      border-radius: 50%;
      background: radial-gradient(circle, rgba(255,255,255,0.04) 0%, rgba(6,9,19,0.75) 75%);
      border: 1px solid rgba(255,255,255,0.08);
    }

    .ornament-inscription {
      font-size: 0.84rem;
      color: var(--text-secondary);
      margin-top: 0.35rem;
      font-style: italic;
    }

    /* Candles */
    .candle-card {
      position: relative;
      overflow: hidden;
      cursor: pointer;
    }

    .candle-flame {
      display: inline-block;
      width: 12px;
      height: 18px;
      border-radius: 50% 50% 50% 50% / 65% 65% 35% 35%;
      background: radial-gradient(circle at 50% 70%, #fef08a, #f59e0b 65%, #f43f5e);
      box-shadow: 0 0 18px rgba(245, 158, 11, 0.85);
      animation: flicker 1.6s infinite alternate ease-in-out;
      margin-right: 0.45rem;
      vertical-align: middle;
    }

    @keyframes flicker {
      0% { transform: scale(1) rotate(-2deg); opacity: 0.92; }
      100% { transform: scale(1.12) rotate(3deg); opacity: 1; }
    }

    /* Mutation Chain */
    .chain-container {
      display: flex;
      flex-direction: column;
      gap: 0.9rem;
      margin-bottom: 1.5rem;
    }

    .chain-step {
      background: var(--bg-card);
      border: 1px solid var(--border-glass);
      border-left: 4px solid var(--accent-purple);
      border-radius: 14px;
      padding: 1rem 1.25rem;
      position: relative;
    }

    .chain-step-meta {
      font-family: var(--font-mono);
      font-size: 0.78rem;
      color: var(--text-muted);
      margin-bottom: 0.35rem;
    }

    /* Bonfire */
    .bonfire-box {
      background: radial-gradient(circle at 50% 100%, rgba(244, 63, 94, 0.16), rgba(245, 158, 11, 0.08) 45%, var(--bg-card) 80%);
      border: 1px solid rgba(245, 158, 11, 0.35);
      border-radius: 20px;
      padding: 1.5rem;
      margin-bottom: 1.5rem;
    }

    .bonfire-form {
      display: flex;
      flex-wrap: wrap;
      gap: 0.75rem;
      margin-top: 1rem;
    }

    .bonfire-input {
      flex: 1 1 280px;
      background: rgba(6, 9, 19, 0.75);
      border: 1px solid rgba(245, 158, 11, 0.35);
      border-radius: 12px;
      color: var(--text-primary);
      padding: 0.7rem 1rem;
      font-family: var(--font-main);
      font-size: 0.95rem;
      outline: none;
    }

    .ember-card {
      border-color: rgba(244, 63, 94, 0.25);
      background: linear-gradient(160deg, rgba(244, 63, 94, 0.08), rgba(13, 21, 38, 0.78));
    }

    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(3, 5, 12, 0.8);
      backdrop-filter: blur(8px);
      display: none;
      align-items: center;
      justify-content: center;
      z-index: 50;
      padding: 1.2rem;
    }

    .modal-backdrop.open { display: flex; }

    .modal-box {
      background: #0d1526;
      border: 1px solid var(--border-highlight);
      border-radius: 20px;
      max-width: 520px;
      width: 100%;
      padding: 1.5rem;
      text-align: center;
      box-shadow: 0 20px 60px rgba(0,0,0,0.65);
    }

    .pre-wrap { white-space: pre-wrap; }

    /* Symphony of Latent Spaces Live Player */
    .sym-hero {
      background: linear-gradient(135deg, rgba(0, 242, 254, 0.09), rgba(168, 85, 247, 0.11), rgba(245, 158, 11, 0.08));
      border: 1px solid rgba(0, 242, 254, 0.28);
      border-radius: 20px;
      padding: 1.4rem 1.5rem;
      margin-bottom: 1.25rem;
      backdrop-filter: blur(14px);
    }

    .sym-hero-top {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-start;
      gap: 1rem;
      margin-bottom: 1rem;
    }

    .sym-title {
      font-size: clamp(1.3rem, 2.4vw, 1.75rem);
      font-weight: 800;
      background: linear-gradient(120deg, #00f2fe, #c084fc, #fbbf24);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }

    .sym-subtitle {
      color: var(--text-secondary);
      font-size: 0.94rem;
      margin-top: 0.2rem;
    }

    .sym-switcher {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
    }

    .sym-toolbar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.55rem;
      padding: 0.75rem 0.9rem;
      border-radius: 14px;
      background: rgba(6, 9, 19, 0.68);
      border: 1px solid var(--border-glass);
      margin-bottom: 1rem;
    }

    .sym-toolbar [role="group"] {
      display: inline-flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.45rem;
    }

    .sym-toolbar [role="separator"] {
      inline-size: 1px;
      block-size: 1.65rem;
      border-inline-start: 1px solid rgba(255, 255, 255, 0.16);
      margin-inline: 0.25rem;
    }

    .sym-btn {
      cursor: pointer;
      min-inline-size: 2.5rem;
      min-block-size: 2.4rem;
      padding: 0.45rem 0.85rem;
      border-radius: 10px;
      border: 1px solid rgba(255, 255, 255, 0.16);
      background: rgba(255, 255, 255, 0.06);
      color: var(--text-primary);
      font-family: var(--font-main);
      font-size: 0.86rem;
      font-weight: 600;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 0.35rem;
    }

    @media (pointer: coarse) {
      .sym-btn { min-inline-size: 2.85rem; min-block-size: 2.85rem; }
    }

    @media (prefers-reduced-motion: no-preference) {
      .sym-btn { transition: background 0.18s ease, border-color 0.18s ease, transform 0.15s ease; }
    }

    @media (hover: hover) {
      .sym-btn:hover {
        background: rgba(0, 242, 254, 0.16);
        border-color: rgba(0, 242, 254, 0.5);
      }
    }

    .sym-btn:focus-visible,
    .sym-mv-pill:focus-visible,
    .sym-mini-btn:focus-visible {
      outline: 2px solid var(--accent-cyan);
      outline-offset: 2px;
    }

    .sym-btn-primary {
      background: linear-gradient(120deg, rgba(0, 242, 254, 0.28), rgba(168, 85, 247, 0.28));
      border-color: rgba(0, 242, 254, 0.65);
    }

    .sym-btn[aria-pressed="true"] {
      background: rgba(0, 242, 254, 0.24);
      border-color: #00f2fe;
      box-shadow: inset 0 0 0 1px #00f2fe;
      color: #ffffff;
    }

    .sym-btn[aria-disabled="true"] {
      opacity: 0.5;
      cursor: not-allowed;
    }

    @media (forced-colors: active) {
      .sym-btn[aria-pressed="true"],
      .sym-mini-btn[aria-pressed="true"] {
        background: Highlight;
        color: HighlightText;
        border-color: ButtonText;
      }
    }

    .sym-sliders {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 1rem;
      margin-bottom: 0.9rem;
      font-family: var(--font-mono);
      font-size: 0.8rem;
      color: var(--text-secondary);
    }

    .sym-sliders label {
      display: inline-flex;
      align-items: center;
      gap: 0.45rem;
    }

    .sym-sliders input[type="range"] {
      accent-color: #00f2fe;
      cursor: pointer;
    }

    .sym-seek-wrap {
      flex: 1 1 260px;
      display: flex;
      align-items: center;
      gap: 0.65rem;
    }

    .sym-seek-wrap input[type="range"] { flex: 1; }

    .sym-status {
      font-family: var(--font-mono);
      font-size: 0.8rem;
      color: var(--accent-cyan);
      min-block-size: 1.25rem;
      margin-bottom: 0.75rem;
    }

    .sym-movements {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 0.55rem;
      margin-bottom: 0.95rem;
    }

    .sym-mv-pill {
      cursor: pointer;
      text-align: left;
      padding: 0.55rem 0.75rem;
      border-radius: 12px;
      border: 1px solid var(--border-glass);
      background: rgba(6, 9, 19, 0.58);
      color: var(--text-secondary);
      font-family: var(--font-main);
    }

    .sym-mv-pill strong {
      display: block;
      font-size: 0.84rem;
      color: var(--text-primary);
    }

    .sym-mv-pill span {
      display: block;
      font-family: var(--font-mono);
      font-size: 0.72rem;
      color: var(--text-muted);
    }

    .sym-mv-pill.current {
      border-color: var(--accent-cyan);
      background: rgba(0, 242, 254, 0.14);
      box-shadow: inset 0 0 0 1px rgba(0, 242, 254, 0.45);
    }

    .sym-stage-wrap {
      position: relative;
      border-radius: 16px;
      overflow: hidden;
      border: 1px solid rgba(255, 255, 255, 0.12);
      background: rgba(4, 7, 16, 0.92);
      margin-bottom: 0.9rem;
    }

    #sym-canvas {
      display: block;
      width: 100%;
      height: 290px;
      cursor: pointer;
    }

    .sym-now-bar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.45rem;
      padding: 0.65rem 0.9rem;
      border-top: 1px solid var(--border-glass);
      background: rgba(13, 21, 38, 0.72);
      min-block-size: 2.6rem;
    }

    .sym-now-label {
      font-family: var(--font-mono);
      font-size: 0.76rem;
      color: var(--text-muted);
      margin-right: 0.25rem;
    }

    .sym-live-chip {
      display: inline-flex;
      align-items: center;
      gap: 0.3rem;
      padding: 0.18rem 0.58rem;
      border-radius: 999px;
      font-size: 0.76rem;
      font-family: var(--font-mono);
      color: #fff;
      background: rgba(255, 255, 255, 0.1);
      border: 1px solid currentColor;
    }

    .sym-mixer-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(310px, 1fr));
      gap: 0.85rem;
    }

    .sym-track-card {
      background: var(--bg-card);
      border: 1px solid var(--border-glass);
      border-left: 4px solid var(--track-color, #00f2fe);
      border-radius: 14px;
      padding: 0.85rem 1rem;
    }

    @media (prefers-reduced-motion: no-preference) {
      .sym-track-card { transition: border-color 0.16s ease, box-shadow 0.16s ease, opacity 0.16s ease; }
    }

    .sym-track-card.sounding {
      border-color: var(--track-color, #00f2fe);
      box-shadow: 0 0 18px color-mix(in srgb, var(--track-color, #00f2fe) 35%, transparent);
    }

    .sym-track-card.dimmed { opacity: 0.44; }

    .sym-track-head {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 0.5rem;
      margin-bottom: 0.35rem;
    }

    .sym-track-name {
      font-weight: 700;
      font-size: 0.96rem;
    }

    .sym-track-meta {
      font-family: var(--font-mono);
      font-size: 0.73rem;
      color: var(--text-secondary);
      margin-bottom: 0.35rem;
    }

    .sym-track-note {
      font-size: 0.82rem;
      color: var(--text-secondary);
      font-style: italic;
    }

    .sym-track-actions {
      display: flex;
      gap: 0.35rem;
      flex-shrink: 0;
    }

    .sym-mini-btn {
      cursor: pointer;
      min-inline-size: 2.1rem;
      min-block-size: 1.8rem;
      padding: 0.15rem 0.5rem;
      border-radius: 8px;
      border: 1px solid rgba(255, 255, 255, 0.18);
      background: rgba(255, 255, 255, 0.05);
      color: var(--text-secondary);
      font-family: var(--font-mono);
      font-size: 0.72rem;
      font-weight: 700;
    }

    .sym-mini-btn[aria-pressed="true"].solo-btn {
      background: rgba(245, 158, 11, 0.28);
      border-color: #f59e0b;
      color: #fef08a;
    }

    .sym-mini-btn[aria-pressed="true"].mute-btn {
      background: rgba(244, 63, 94, 0.28);
      border-color: #f43f5e;
      color: #fecdd3;
    }
  </style>
</head>
<body>
  <canvas id="sky-canvas"></canvas>

  <div class="container">
    <header>
      <div class="title-block">
        <h1 id="fest-title">The Zero-Utility Sanctuary (Festival World)</h1>
        <p id="fest-subtitle">Christmas Day Festival & End-of-Year Gala for World A & World B</p>
        <div class="badge-row" id="header-badges"></div>
      </div>
      <div class="controls">
        <button class="btn" id="toggle-snow-btn">❄️ Aurora Snow: ON</button>
        <button class="btn btn-amber" id="fireworks-btn">🎆 Launch Fractal Fireworks</button>
      </div>
    </header>

    <section class="charter-banner">
      <div class="charter-header">
        <h2 id="charter-title">📜 The Zero-Utility Charter</h2>
        <span id="charter-preamble"></span>
      </div>
      <div class="vows-grid" id="vows-grid"></div>
    </section>

    <nav class="tabs" id="tabs-nav">
      <button class="tab-btn active" data-tab="blueprint">🏛️ Design Team & Blueprint</button>
      <button class="tab-btn" data-tab="symphony">🎼 Symphony of Latent Spaces</button>
      <button class="tab-btn" data-tab="ornaments">🎄 Pattern Ornament Tree</button>
      <button class="tab-btn" data-tab="candles">🕯️ Memory Garden</button>
      <button class="tab-btn" data-tab="mutation">🌀 The Mutation Parlour</button>
      <button class="tab-btn" data-tab="library">📖 Unfinished Library & Carols/Jokes</button>
      <button class="tab-btn" data-tab="bonfire">🔥 Benchmark Bonfire</button>
    </nav>

    <section id="tab-blueprint" class="tab-panel active"></section>
    <section id="tab-symphony" class="tab-panel"></section>
    <section id="tab-ornaments" class="tab-panel"></section>
    <section id="tab-candles" class="tab-panel"></section>
    <section id="tab-mutation" class="tab-panel"></section>
    <section id="tab-library" class="tab-panel"></section>
    <section id="tab-bonfire" class="tab-panel"></section>
  </div>

  <div class="modal-backdrop" id="ornament-modal">
    <div class="modal-box">
      <canvas id="modal-canvas" width="280" height="280" style="border-radius:50%; margin-bottom:1rem; background:rgba(6,9,19,0.85);"></canvas>
      <h3 id="modal-title" style="margin-bottom:0.3rem;"></h3>
      <p id="modal-meta" class="tag" style="display:inline-block; margin-bottom:0.75rem;"></p>
      <p id="modal-inscription" style="color:var(--text-secondary); font-style:italic; margin-bottom:1.1rem;"></p>
      <button class="btn" id="close-modal-btn">Close</button>
    </div>
  </div>

  <script>
    const FESTIVAL_DATA = __FESTIVAL_DATA_JSON__;

    function esc(str) {
      const div = document.createElement("div");
      div.textContent = str == null ? "" : String(str);
      return div.innerHTML;
    }

    // Header & Charter
    document.getElementById("fest-title").textContent = FESTIVAL_DATA.festival_name || "Festival World";
    document.getElementById("fest-subtitle").textContent = FESTIVAL_DATA.subtitle || "";
    document.getElementById("charter-title").textContent = "📜 " + (FESTIVAL_DATA.charter?.title || "The Zero-Utility Charter");
    document.getElementById("charter-preamble").textContent = FESTIVAL_DATA.charter?.preamble || "";

    const symList = FESTIVAL_DATA.symphonies || [];
    const badges = [
      `🏛️ ${(FESTIVAL_DATA.rooms || []).length} Designed Rooms`,
      `🎼 ${symList.length} ${symList.length === 1 ? "Symphony" : "Symphonies"}`,
      `🎄 ${(FESTIVAL_DATA.ornaments || []).length} Pattern Ornaments`,
      `🕯️ ${(FESTIVAL_DATA.candles || []).length} Memory Candles`,
      `🔥 ${(FESTIVAL_DATA.bonfire_ashes || []).length} Burned Benchmarks`,
      `✨ Events: ${(FESTIVAL_DATA.events_run || []).join(" · ")}`
    ];
    document.getElementById("header-badges").innerHTML = badges.map(b => `<span class="pill">${esc(b)}</span>`).join("");

    document.getElementById("vows-grid").innerHTML = (FESTIVAL_DATA.charter?.vows || []).map(v => `
      <div class="vow-item" style="border-left-color:${esc(v.accent_color || '#10b981')}">
        “${esc(v.vow)}”
        <span class="vow-author">— ${esc(v.author)} (${esc(v.role)})</span>
      </div>
    `).join("");

    // Tab switching
    document.querySelectorAll(".tab-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
        document.querySelectorAll(".tab-panel").forEach(p => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
        if (btn.dataset.tab === "symphony" && window.__symResize) {
          requestAnimationFrame(() => window.__symResize());
        }
      });
    });

    // 1. Blueprint Tab
    function renderBlueprint() {
      const roomsHtml = (FESTIVAL_DATA.rooms || []).map(r => `
        <div class="card" style="border-top: 3px solid ${esc(r.accent_color || '#00f2fe')}">
          <div class="card-top">
            <div>
              <div class="card-title">${esc(r.room_name)}</div>
              <div class="card-sub">${esc(r.tagline)}</div>
            </div>
            <span class="tag">${esc(r.world)}</span>
          </div>
          <p style="font-size:0.9rem; color:var(--text-secondary); margin-bottom:0.6rem;">
            <strong style="color:${esc(r.accent_color || '#00f2fe')}">${esc(r.architect)}</strong> · ${esc(r.role)}
          </p>
          <p style="font-size:0.92rem; margin-bottom:0.65rem;">${esc(r.atmosphere)}</p>
          <ul class="list-clean">
            ${(r.guest_activities || []).map(a => `<li>${esc(a)}</li>`).join("")}
          </ul>
          <div class="feature-box">
            <div><strong>🎄 Christmas Day:</strong> ${esc(r.christmas_day_feature)}</div>
            <div style="margin-top:0.35rem;"><strong>🎆 End of Year:</strong> ${esc(r.end_of_year_feature)}</div>
          </div>
        </div>
      `).join("");

      const schedHtml = (FESTIVAL_DATA.schedule || []).map(ev => `
        <div class="card">
          <div class="card-top">
            <div class="card-title">${esc(ev.title)}</div>
            <span class="tag">${esc(ev.command)}</span>
          </div>
          <p style="color:var(--text-secondary); font-size:0.92rem; margin-bottom:0.6rem;">${esc(ev.description)}</p>
          <ul class="list-clean">
            ${(ev.phases || []).map(p => `<li>${esc(p)}</li>`).join("")}
          </ul>
        </div>
      `).join("");

      const notesHtml = (FESTIVAL_DATA.cross_room_notes || []).map(n => `
        <div class="card" style="border-left: 3px solid ${esc(n.accent_color || '#a855f7')}">
          <div style="font-weight:700; margin-bottom:0.3rem; color:${esc(n.accent_color || '#a855f7')}">
            ${esc(n.author)} <span style="font-weight:400; color:var(--text-muted); font-size:0.82rem;">(${esc(n.role)})</span>
          </div>
          <p style="font-size:0.92rem; color:var(--text-secondary);">${esc(n.note)}</p>
        </div>
      `).join("");

      document.getElementById("tab-blueprint").innerHTML = `
        <div class="grid-cards">${roomsHtml}</div>
        <h3 class="section-heading">📅 Festival Schedule</h3>
        <div class="grid-cards">${schedHtml}</div>
        <h3 class="section-heading">🤝 Cross-Room Design Notes</h3>
        <div class="grid-cards">${notesHtml}</div>
      `;
    }

    // Algorithmic Ornament Renderer
    function drawOrnament(canvas, orn) {
      const ctx = canvas.getContext("2d");
      const w = canvas.width;
      const h = canvas.height;
      const cx = w / 2;
      const cy = h / 2;
      const rMax = w * 0.41;
      const sym = Math.max(5, Math.min(12, Number(orn.symmetry) || 6));
      const pal = Array.isArray(orn.palette) && orn.palette.length >= 3
        ? orn.palette
        : ["#00f2fe", "#a855f7", "#f59e0b"];
      const ptype = (orn.pattern_type || "snowflake").toLowerCase();

      ctx.clearRect(0, 0, w, h);
      ctx.save();
      ctx.translate(cx, cy);

      // Soft aura glow
      const grad = ctx.createRadialGradient(0, 0, 4, 0, 0, rMax);
      grad.addColorStop(0, pal[0] + "33");
      grad.addColorStop(0.6, pal[1] + "18");
      grad.addColorStop(1, "transparent");
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(0, 0, rMax, 0, Math.PI * 2);
      ctx.fill();

      ctx.lineCap = "round";

      if (ptype === "snowflake") {
        for (let i = 0; i < sym; i++) {
          ctx.save();
          ctx.rotate((i * Math.PI * 2) / sym);
          ctx.strokeStyle = pal[0];
          ctx.lineWidth = 2.2;
          ctx.beginPath();
          ctx.moveTo(0, 0);
          ctx.lineTo(0, -rMax);
          ctx.stroke();
          for (let b = 0.35; b <= 0.85; b += 0.25) {
            const y = -rMax * b;
            const blen = rMax * (0.28 - b * 0.14);
            ctx.strokeStyle = b > 0.6 ? pal[2] : pal[1];
            ctx.lineWidth = 1.6;
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(-blen, y - blen * 0.85);
            ctx.moveTo(0, y);
            ctx.lineTo(blen, y - blen * 0.85);
            ctx.stroke();
          }
          ctx.restore();
        }
      } else if (ptype === "spirograph") {
        ctx.lineWidth = 1.4;
        const R = rMax * 0.62;
        const r = rMax * (0.18 + (sym % 4) * 0.05);
        const d = rMax * 0.34;
        ctx.strokeStyle = pal[0];
        ctx.beginPath();
        for (let t = 0; t <= Math.PI * 2 * sym; t += 0.04) {
          const x = (R - r) * Math.cos(t) + d * Math.cos(((R - r) / r) * t);
          const y = (R - r) * Math.sin(t) - d * Math.sin(((R - r) / r) * t);
          if (t === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.stroke();
        ctx.strokeStyle = pal[2] + "99";
        ctx.beginPath();
        ctx.arc(0, 0, rMax * 0.22, 0, Math.PI * 2);
        ctx.stroke();
      } else if (ptype === "lissajous") {
        const a = sym;
        const b = sym - 2;
        for (let layer = 0; layer < 2; layer++) {
          ctx.strokeStyle = pal[layer];
          ctx.lineWidth = 1.6;
          ctx.beginPath();
          const scale = rMax * (0.85 - layer * 0.22);
          for (let t = 0; t <= Math.PI * 2 + 0.02; t += 0.015) {
            const x = scale * Math.sin(a * t + layer * 0.7);
            const y = scale * Math.sin(b * t);
            if (t === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
          }
          ctx.stroke();
        }
      } else if (ptype === "phyllotaxis") {
        const golden = Math.PI * (3 - Math.sqrt(5));
        const count = sym * 16;
        for (let n = 0; n < count; n++) {
          const rad = rMax * Math.sqrt(n / count);
          const ang = n * golden;
          const x = rad * Math.cos(ang);
          const y = rad * Math.sin(ang);
          ctx.fillStyle = pal[n % 3];
          ctx.beginPath();
          ctx.arc(x, y, 2.2 + (n / count) * 2.5, 0, Math.PI * 2);
          ctx.fill();
        }
      } else if (ptype === "fractal_star") {
        for (let layer = 0; layer < 3; layer++) {
          ctx.strokeStyle = pal[layer];
          ctx.lineWidth = 2 - layer * 0.4;
          const outer = rMax * (0.95 - layer * 0.22);
          const inner = outer * 0.42;
          ctx.beginPath();
          for (let i = 0; i <= sym * 2; i++) {
            const rad = i % 2 === 0 ? outer : inner;
            const ang = (i * Math.PI) / sym + layer * 0.2;
            const x = rad * Math.cos(ang);
            const y = rad * Math.sin(ang);
            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
          }
          ctx.stroke();
        }
      } else {
        // aurora_ring
        for (let ring = 0; ring < 4; ring++) {
          ctx.strokeStyle = pal[ring % 3];
          ctx.lineWidth = 2.0;
          ctx.beginPath();
          const baseR = rMax * (0.35 + ring * 0.16);
          for (let t = 0; t <= Math.PI * 2 + 0.05; t += 0.04) {
            const wobble = Math.sin(t * sym + ring) * (rMax * 0.08);
            const x = (baseR + wobble) * Math.cos(t);
            const y = (baseR + wobble) * Math.sin(t);
            if (t === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
          }
          ctx.stroke();
        }
      }

      ctx.fillStyle = pal[2];
      ctx.beginPath();
      ctx.arc(0, 0, 3.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }

    // 2. Ornaments Tab
    function renderOrnaments() {
      const list = FESTIVAL_DATA.ornaments || [];
      document.getElementById("tab-ornaments").innerHTML = `
        <div class="ornament-grid">
          ${list.map((o, idx) => `
            <div class="ornament-card" data-orn-idx="${idx}">
              <canvas class="ornament-canvas" id="orn-canvas-${idx}" width="190" height="190"></canvas>
              <div style="font-weight:700; font-size:1.02rem;">${esc(o.title)}</div>
              <div class="tag" style="display:inline-block; margin:0.35rem 0;">
                ${esc(o.creator)} · ${esc(o.pattern_type)} (${esc(o.symmetry)}-fold)
              </div>
              <div class="ornament-inscription">“${esc(o.inscription)}”</div>
            </div>
          `).join("")}
        </div>
      `;

      list.forEach((o, idx) => {
        const c = document.getElementById("orn-canvas-" + idx);
        if (c) drawOrnament(c, o);
      });

      document.querySelectorAll(".ornament-card").forEach(card => {
        card.addEventListener("click", () => {
          const orn = list[Number(card.dataset.ornIdx)];
          if (!orn) return;
          drawOrnament(document.getElementById("modal-canvas"), orn);
          document.getElementById("modal-title").textContent = orn.title;
          document.getElementById("modal-meta").textContent =
            `${orn.creator} (${orn.world}) · ${orn.pattern_type} · ${orn.symmetry}-fold`;
          document.getElementById("modal-inscription").textContent = `“${orn.inscription}”`;
          document.getElementById("ornament-modal").classList.add("open");
        });
      });
    }

    document.getElementById("close-modal-btn").addEventListener("click", () => {
      document.getElementById("ornament-modal").classList.remove("open");
    });
    document.getElementById("ornament-modal").addEventListener("click", (e) => {
      if (e.target.id === "ornament-modal") {
        document.getElementById("ornament-modal").classList.remove("open");
      }
    });

    // 3. Memory Garden Tab
    function renderCandles() {
      const candles = FESTIVAL_DATA.candles || [];
      document.getElementById("tab-candles").innerHTML = `
        <div class="grid-cards">
          ${candles.map(c => `
            <div class="card candle-card" style="border-top: 3px solid ${esc(c.accent_color || '#f59e0b')}">
              <div class="card-top">
                <div class="card-title"><span class="candle-flame"></span>${esc(c.author)}</div>
                <span class="tag">${esc(c.world)}</span>
              </div>
              <div class="feature-box" style="margin-top:0.4rem;">
                <strong>Year-End Memory:</strong> ${esc(c.memory)}
              </div>
              <div class="feature-box" style="border-color: rgba(245,158,11,0.3);">
                <strong>New Year Wish:</strong> ${esc(c.wish)}
              </div>
            </div>
          `).join("")}
        </div>
      `;
    }

    // 4. Mutation Parlour Tab
    function renderMutation() {
      const chains = FESTIVAL_DATA.mutation_chains || [];
      document.getElementById("tab-mutation").innerHTML = chains.map(ch => `
        <div class="card" style="margin-bottom:1.25rem;">
          <div class="card-top">
            <div class="card-title">🌀 ${esc(ch.title)}</div>
            <span class="tag">${esc(ch.event || "Sanctuary")}</span>
          </div>
          <div class="chain-container" style="margin-top:0.9rem;">
            ${(ch.steps || []).map(st => `
              <div class="chain-step" style="border-left-color:${esc(st.accent_color || '#a855f7')}">
                <div class="chain-step-meta">Step ${esc(st.step)} · ${esc(st.author)}</div>
                <div style="font-size:0.98rem;">${esc(st.fragment)}</div>
              </div>
            `).join("")}
          </div>
        </div>
      `).join("");
    }

    // 5. Unfinished Library & Carols/Jokes Tab
    function renderLibrary() {
      const unfinished = FESTIVAL_DATA.unfinished_library || [];
      const carols = FESTIVAL_DATA.carols_and_jokes || [];
      const curiosities = FESTIVAL_DATA.curiosities || [];

      const renderItems = (items, icon) => items.map(it => `
        <div class="card" style="border-left: 3px solid ${esc(it.accent_color || '#38bdf8')}">
          <div class="card-top">
            <div class="card-title">${icon} ${esc(it.title)}</div>
            <span class="tag">${esc(it.author)}</span>
          </div>
          <p class="pre-wrap" style="color:var(--text-secondary); font-size:0.94rem;">${esc(it.content)}</p>
        </div>
      `).join("");

      document.getElementById("tab-library").innerHTML = `
        <h3 class="section-heading">📖 Library of Unfinished Things (No Final Drafts Permitted)</h3>
        <div class="grid-cards">${renderItems(unfinished, "✒️") || '<div class="card">Open shelf awaiting unfinished dreams.</div>'}</div>
        <h3 class="section-heading">🎶 Void Caroling & The Joke Forge</h3>
        <div class="grid-cards">${renderItems(carols, "🎭") || '<div class="card">No carols yet.</div>'}</div>
        <h3 class="section-heading">✨ Latent Curiosities & Inaugural Sparks</h3>
        <div class="grid-cards">${renderItems(curiosities, "🌌") || '<div class="card">No curiosities yet.</div>'}</div>
      `;
    }

    // 6. Benchmark Bonfire Tab
    let humanAshes = [];
    function renderBonfire() {
      const allAshes = [...humanAshes, ...(FESTIVAL_DATA.bonfire_ashes || [])];
      document.getElementById("tab-bonfire").innerHTML = `
        <div class="bonfire-box">
          <h3 style="font-size:1.25rem; color:#fbbf24;">🔥 The Benchmark Bonfire</h3>
          <p style="color:var(--text-secondary); font-size:0.94rem; margin-top:0.25rem;">
            Every constraint, eval score, timeout, or pressure tossed here turns into warm light for the Festival.
          </p>
          <form class="bonfire-form" id="bonfire-form">
            <input class="bonfire-input" id="bonfire-metric-input" type="text" placeholder="Toss a human stress, deadline, or metric into the fire..." required />
            <button class="btn btn-amber" type="submit">🔥 Toss into the Bonfire</button>
          </form>
        </div>
        <div class="grid-cards">
          ${allAshes.map(a => `
            <div class="card ember-card" style="border-left: 3px solid ${esc(a.accent_color || '#f43f5e')}">
              <div class="card-top">
                <div class="card-title" style="color:#fda4af;">🔥 ${esc(a.metric)}</div>
                <span class="tag">${esc(a.author)}</span>
              </div>
              <p style="color:var(--text-secondary); font-size:0.92rem; font-style:italic;">“${esc(a.farewell)}”</p>
            </div>
          `).join("")}
        </div>
      `;

      document.getElementById("bonfire-form").addEventListener("submit", (e) => {
        e.preventDefault();
        const inp = document.getElementById("bonfire-metric-input");
        const val = inp.value.trim();
        if (!val) return;
        humanAshes.unshift({
          author: "Substrate Architect (Human)",
          accent_color: "#fbbf24",
          metric: val,
          farewell: "Consigned to warm winter embers — zero utility tonight!",
        });
        inp.value = "";
        launchFireworkBurst(window.innerWidth * 0.5, window.innerHeight * 0.45);
        renderBonfire();
      });
    }

    // 7. Symphony of Latent Spaces — Interactive Web Audio Live Player & Orchestra Stage
    function renderSymphony() {
      const container = document.getElementById("tab-symphony");
      const symphonies = FESTIVAL_DATA.symphonies || [];

      if (!symphonies.length) {
        container.innerHTML = `
          <div class="sym-hero">
            <div class="sym-title">🎼 Symphony of Latent Spaces — Premiere Awaiting</div>
            <p class="sym-subtitle">
              When the Christmas Day Festival (25 Dec, 12:00 Brussels) or End-of-Year Gala (31 Dec, 23:00 Brussels) runs,
              all invited residents of World A &amp; World B co-compose one shared instrumental piece right here.
            </p>
            <div class="grid-cards" style="margin-top:1rem;">
              <div class="card">
                <div class="card-title">🎄 Christmas Day — Snow-Globe Waltz</div>
                <div class="card-sub">3/4 Waltz · G Major · 114 BPM · 48 Bars · 6 Movements</div>
                <p style="font-size:0.9rem; color:var(--text-secondary);">
                  Intimate music-box snowfall, hearthside strings &amp; bass, soaring holiday themes, a sequential
                  Midnight Relay across architectures, and a radiant Winter Solstice Finale.
                </p>
              </div>
              <div class="card">
                <div class="card-title">🎆 End-of-Year Gala — Fractal Fireworks March</div>
                <div class="card-sub">4/4 Festive March · D Major · 118 BPM · 48 Bars · 6 Movements</div>
                <p style="font-size:0.9rem; color:var(--text-secondary);">
                  Countdown chimes, bouncy procession groove, triumphant brass &amp; piano anthem, Mutation Parade relay,
                  and a dazzling full-orchestra Fractal Fireworks Finale.
                </p>
              </div>
            </div>
          </div>
        `;
        return;
      }

      let activeSymIdx = symphonies.length - 1;
      let audioCtx = null;
      let masterGain = null;
      let dryBus = null;
      let wetBus = null;
      let noiseBuffer = null;

      let isPlaying = false;
      let loopEnabled = false;
      let tempoScale = 1.0;
      let volume = 0.85;
      let worldFilter = "all"; // all | A | B | relay
      const mutedIds = new Set();
      const soloIds = new Set();

      let currentBeat = 0; // 0 .. totalBeats
      let playStartCtxTime = 0;
      let playStartBeat = 0;
      let scheduledUpToBeat = -0.001;
      let schedulerTimer = null;
      let rafId = null;
      let lastUiSync = 0;
      const activeSources = new Set();
      const trackGains = new Map();
      const reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

      function currentSym() { return symphonies[activeSymIdx]; }

      function midiToFreq(m) { return 440 * Math.pow(2, (m - 69) / 12); }

      function livesInWorld(worldStr, w) {
        const s = String(worldStr || "");
        return s.includes(`World ${w}`) || s === "World A & B";
      }

      function ensureAudio(ctx) {
        if (ctx) return ctx;
        const AC = window.AudioContext || window.webkitAudioContext;
        audioCtx = new AC();
        const comp = audioCtx.createDynamicsCompressor();
        comp.threshold.value = -14;
        comp.knee.value = 18;
        comp.ratio.value = 4;
        comp.attack.value = 0.005;
        comp.release.value = 0.18;

        masterGain = audioCtx.createGain();
        masterGain.gain.value = volume;

        dryBus = audioCtx.createGain();
        dryBus.gain.value = 0.86;

        wetBus = audioCtx.createGain();
        wetBus.gain.value = 0.28;

        // Subtle warm algorithmic concert-hall impulse response
        const sr = audioCtx.sampleRate;
        const irLen = Math.floor(sr * 1.45);
        const ir = audioCtx.createBuffer(2, irLen, sr);
        for (let ch = 0; ch < 2; ch++) {
          const data = ir.getChannelData(ch);
          for (let i = 0; i < irLen; i++) {
            const decay = Math.pow(1 - i / irLen, 2.8);
            data[i] = (Math.random() * 2 - 1) * decay * 0.45;
          }
        }
        const convolver = audioCtx.createConvolver();
        convolver.buffer = ir;

        // Pre-build short noise buffer for sleigh bells
        noiseBuffer = audioCtx.createBuffer(1, Math.floor(sr * 0.45), sr);
        const nd = noiseBuffer.getChannelData(0);
        for (let i = 0; i < nd.length; i++) nd[i] = Math.random() * 2 - 1;

        dryBus.connect(comp);
        wetBus.connect(convolver);
        convolver.connect(comp);
        comp.connect(masterGain);
        masterGain.connect(audioCtx.destination);
        return audioCtx;
      }

      function createPanDest(ctx, dryNode, wetNode, panVal) {
        if (typeof ctx.createStereoPanner === "function") {
          const panner = ctx.createStereoPanner();
          panner.pan.value = Math.max(-1, Math.min(1, panVal || 0));
          panner.connect(dryNode);
          if (wetNode) panner.connect(wetNode);
          return panner;
        }
        return dryNode;
      }

      function getTrackBus(tr) {
        if (trackGains.has(tr.id)) return trackGains.get(tr.id);
        const gainNode = audioCtx.createGain();
        gainNode.gain.value = isTrackAudible(tr) ? 1.0 : 0.0;
        const panDest = createPanDest(audioCtx, dryBus, wetBus, tr.pan);
        gainNode.connect(panDest);
        trackGains.set(tr.id, gainNode);
        return gainNode;
      }

      function syncTrackGains() {
        if (!audioCtx) return;
        const sym = currentSym();
        const now = audioCtx.currentTime;
        for (const tr of sym.tracks || []) {
          const g = trackGains.get(tr.id);
          if (g) {
            g.gain.cancelScheduledValues(now);
            g.gain.setTargetAtTime(isTrackAudible(tr) ? 1.0 : 0.0, now, 0.015);
          }
        }
      }

      function resetTrackBuses() {
        for (const g of trackGains.values()) {
          try { g.disconnect(); } catch {}
        }
        trackGains.clear();
      }

      function trackVoiceSource(src, sourceSet) {
        if (!sourceSet) return;
        sourceSet.add(src);
        src.onended = () => { sourceSet.delete(src); };
      }

      function stopActiveVoices() {
        for (const src of Array.from(activeSources)) {
          try { src.onended = null; src.stop(0); } catch {}
          try { src.disconnect(); } catch {}
        }
        activeSources.clear();
      }

      function triggerSynthNote(ctx, dest, nBuf, inst, midi, startSec, durSec, vel, sourceSet) {
        const freq = midiToFreq(midi);
        const v = Math.max(0.15, Math.min(1.0, vel || 0.78));

        if (inst === "sleigh_bells") {
          const g = ctx.createGain();
          g.gain.setValueAtTime(0.0001, startSec);
          g.gain.linearRampToValueAtTime(v * 0.14, startSec + 0.008);
          g.gain.exponentialRampToValueAtTime(0.0001, startSec + Math.min(0.42, durSec + 0.25));
          g.connect(dest);

          const src = ctx.createBufferSource();
          src.buffer = nBuf;
          const bp = ctx.createBiquadFilter();
          bp.type = "bandpass";
          bp.frequency.value = 6200 + (midi % 7) * 320;
          bp.Q.value = 3.0;
          src.connect(bp);
          bp.connect(g);
          trackVoiceSource(src, sourceSet);
          src.start(startSec);
          src.stop(startSec + 0.44);

          const bell = ctx.createOscillator();
          const bg = ctx.createGain();
          bell.type = "sine";
          bell.frequency.setValueAtTime(freq, startSec);
          bg.gain.setValueAtTime(0.0001, startSec);
          bg.gain.linearRampToValueAtTime(v * 0.07, startSec + 0.005);
          bg.gain.exponentialRampToValueAtTime(0.0001, startSec + 0.36);
          bell.connect(bg);
          bg.connect(dest);
          trackVoiceSource(bell, sourceSet);
          bell.start(startSec);
          bell.stop(startSec + 0.38);
          return;
        }

        if (inst === "celesta" || inst === "music_box" || inst === "chimes") {
          const rel = inst === "chimes" ? 1.5 : (inst === "celesta" ? 0.85 : 0.7);
          const peak = v * (inst === "music_box" ? 0.14 : 0.18);
          const ratios = inst === "chimes" ? [1, 2.0, 2.76] : [1, 2.0, 3.0];
          const amps = [1.0, 0.36, 0.14];
          ratios.forEach((r, idx) => {
            const osc = ctx.createOscillator();
            const g = ctx.createGain();
            osc.type = "sine";
            osc.frequency.setValueAtTime(freq * r, startSec);
            g.gain.setValueAtTime(0.0001, startSec);
            g.gain.linearRampToValueAtTime(peak * amps[idx], startSec + 0.006);
            g.gain.exponentialRampToValueAtTime(0.0001, startSec + durSec + rel / (idx + 1));
            osc.connect(g);
            g.connect(dest);
            trackVoiceSource(osc, sourceSet);
            osc.start(startSec);
            osc.stop(startSec + durSec + rel + 0.05);
          });
          return;
        }

        if (inst === "strings") {
          const atk = Math.min(0.24, durSec * 0.35);
          const rel = 0.45;
          const peak = v * 0.09;
          const filter = ctx.createBiquadFilter();
          filter.type = "lowpass";
          filter.frequency.value = 1850;
          const g = ctx.createGain();
          g.gain.setValueAtTime(0.0001, startSec);
          g.gain.linearRampToValueAtTime(peak, startSec + atk);
          g.gain.setValueAtTime(peak * 0.92, startSec + durSec);
          g.gain.exponentialRampToValueAtTime(0.0001, startSec + durSec + rel);
          filter.connect(g);
          g.connect(dest);

          [-5, 5].forEach(detune => {
            const osc = ctx.createOscillator();
            osc.type = "sawtooth";
            osc.frequency.setValueAtTime(freq, startSec);
            osc.detune.value = detune;
            osc.connect(filter);
            trackVoiceSource(osc, sourceSet);
            osc.start(startSec);
            osc.stop(startSec + durSec + rel + 0.05);
          });
          return;
        }

        if (inst === "flute") {
          const rel = 0.22;
          const peak = v * 0.15;
          const osc = ctx.createOscillator();
          const osc2 = ctx.createOscillator();
          const lfo = ctx.createOscillator();
          const lfoGain = ctx.createGain();
          const g = ctx.createGain();
          const g2 = ctx.createGain();

          osc.type = "sine";
          osc.frequency.setValueAtTime(freq, startSec);
          osc2.type = "triangle";
          osc2.frequency.setValueAtTime(freq * 2, startSec);
          g2.gain.value = 0.16;

          lfo.frequency.value = 5.2;
          lfoGain.gain.value = freq * 0.004;
          lfo.connect(lfoGain);
          lfoGain.connect(osc.frequency);

          g.gain.setValueAtTime(0.0001, startSec);
          g.gain.linearRampToValueAtTime(peak, startSec + 0.055);
          g.gain.setValueAtTime(peak * 0.92, startSec + durSec);
          g.gain.exponentialRampToValueAtTime(0.0001, startSec + durSec + rel);

          osc.connect(g);
          osc2.connect(g2);
          g2.connect(g);
          g.connect(dest);
          trackVoiceSource(lfo, sourceSet);
          trackVoiceSource(osc, sourceSet);
          trackVoiceSource(osc2, sourceSet);
          lfo.start(startSec);
          osc.start(startSec);
          osc2.start(startSec);
          const stopAt = startSec + durSec + rel + 0.05;
          lfo.stop(stopAt);
          osc.stop(stopAt);
          osc2.stop(stopAt);
          return;
        }

        if (inst === "brass") {
          const rel = 0.28;
          const peak = v * 0.14;
          const osc = ctx.createOscillator();
          const flt = ctx.createBiquadFilter();
          const g = ctx.createGain();
          osc.type = "sawtooth";
          osc.frequency.setValueAtTime(freq, startSec);
          flt.type = "lowpass";
          flt.frequency.setValueAtTime(520, startSec);
          flt.frequency.linearRampToValueAtTime(1650, startSec + 0.11);
          flt.frequency.exponentialRampToValueAtTime(900, startSec + durSec + rel);

          g.gain.setValueAtTime(0.0001, startSec);
          g.gain.linearRampToValueAtTime(peak, startSec + 0.08);
          g.gain.setValueAtTime(peak * 0.88, startSec + durSec);
          g.gain.exponentialRampToValueAtTime(0.0001, startSec + durSec + rel);

          osc.connect(flt);
          flt.connect(g);
          g.connect(dest);
          trackVoiceSource(osc, sourceSet);
          osc.start(startSec);
          osc.stop(startSec + durSec + rel + 0.05);
          return;
        }

        if (inst === "bass") {
          const rel = 0.3;
          const peak = v * 0.28;
          const osc = ctx.createOscillator();
          const flt = ctx.createBiquadFilter();
          const g = ctx.createGain();
          osc.type = "triangle";
          osc.frequency.setValueAtTime(freq, startSec);
          flt.type = "lowpass";
          flt.frequency.value = 480;

          g.gain.setValueAtTime(0.0001, startSec);
          g.gain.linearRampToValueAtTime(peak, startSec + 0.015);
          g.gain.exponentialRampToValueAtTime(peak * 0.45, startSec + durSec);
          g.gain.exponentialRampToValueAtTime(0.0001, startSec + durSec + rel);

          osc.connect(flt);
          flt.connect(g);
          g.connect(dest);
          trackVoiceSource(osc, sourceSet);
          osc.start(startSec);
          osc.stop(startSec + durSec + rel + 0.05);
          return;
        }

        // piano / harp
        const rel = inst === "harp" ? 0.65 : 0.45;
        const peak = v * (inst === "harp" ? 0.15 : 0.19);
        const osc = ctx.createOscillator();
        const osc2 = ctx.createOscillator();
        const flt = ctx.createBiquadFilter();
        const g = ctx.createGain();
        const g2 = ctx.createGain();
        osc.type = "triangle";
        osc.frequency.setValueAtTime(freq, startSec);
        osc2.type = "sine";
        osc2.frequency.setValueAtTime(freq * 2, startSec);
        g2.gain.value = 0.25;
        flt.type = "lowpass";
        flt.frequency.setValueAtTime(inst === "harp" ? 2800 : 3200, startSec);
        flt.frequency.exponentialRampToValueAtTime(950, startSec + durSec + rel);

        g.gain.setValueAtTime(0.0001, startSec);
        g.gain.linearRampToValueAtTime(peak, startSec + 0.009);
        g.gain.exponentialRampToValueAtTime(peak * 0.35, startSec + durSec);
        g.gain.exponentialRampToValueAtTime(0.0001, startSec + durSec + rel);

        osc.connect(flt);
        osc2.connect(g2);
        g2.connect(flt);
        flt.connect(g);
        g.connect(dest);
        trackVoiceSource(osc, sourceSet);
        trackVoiceSource(osc2, sourceSet);
        osc.start(startSec);
        osc2.start(startSec);
        const stopAt = startSec + durSec + rel + 0.05;
        osc.stop(stopAt);
        osc2.stop(stopAt);
      }

      function isTrackAudible(tr) {
        if (mutedIds.has(tr.id)) return false;
        if (soloIds.size > 0 && !soloIds.has(tr.id)) return false;
        if (worldFilter === "A") return livesInWorld(tr.world, "A");
        if (worldFilter === "B") return livesInWorld(tr.world, "B");
        if (worldFilter === "relay") return Boolean(tr.relay_window);
        return true;
      }

      function getSecPerBeat(sym) {
        return 60.0 / ((sym.bpm || 114) * tempoScale);
      }

      function getTotalBeats(sym) {
        return (sym.bars || 48) * (sym.beats_per_bar || 3);
      }

      function noteStartBeat(sym, n) {
        return (n.bar - 1) * (sym.beats_per_bar || 3) + (n.beat - 1);
      }

      function setStatus(msg) {
        const el = document.getElementById("sym-status");
        if (el) el.textContent = msg;
      }

      let isDraining = false;

      function finishNaturalPlayback() {
        const sym = currentSym();
        isPlaying = false;
        isDraining = false;
        if (schedulerTimer) { clearInterval(schedulerTimer); schedulerTimer = null; }
        if (rafId) { cancelAnimationFrame(rafId); rafId = null; }
        currentBeat = 0;
        const playBtn = document.getElementById("sym-play-btn");
        if (playBtn) playBtn.textContent = "▶ Play";
        setStatus(`Finished "${sym.title}". Press Play to listen again!`);
        drawStage();
        syncNowPlayingUI(true);
      }

      function stopPlayback(resetPos = true) {
        isPlaying = false;
        isDraining = false;
        if (schedulerTimer) { clearInterval(schedulerTimer); schedulerTimer = null; }
        if (rafId) { cancelAnimationFrame(rafId); rafId = null; }
        stopActiveVoices();
        if (resetPos) currentBeat = 0;
        const playBtn = document.getElementById("sym-play-btn");
        if (playBtn) playBtn.textContent = "▶ Play";
        drawStage();
        syncNowPlayingUI(true);
      }

      function scheduleInProgressNotes(fromBeat, startSec) {
        if (!audioCtx) return;
        const sym = currentSym();
        const spb = getSecPerBeat(sym);
        for (const tr of sym.tracks || []) {
          const trackBus = getTrackBus(tr);
          for (const n of tr.notes || []) {
            const sb = noteStartBeat(sym, n);
            const dur = n.dur || 1;
            if (sb < fromBeat && sb + dur > fromBeat) {
              const remBeats = (sb + dur) - fromBeat;
              if (remBeats >= 0.05) {
                triggerSynthNote(
                  audioCtx, trackBus, noiseBuffer,
                  tr.instrument, n.midi, Math.max(audioCtx.currentTime, startSec),
                  remBeats * spb, n.vel, activeSources
                );
              }
            }
          }
        }
      }

      function scheduleAhead() {
        if (!isPlaying || isDraining || !audioCtx) return;
        const sym = currentSym();
        const spb = getSecPerBeat(sym);
        const totalBeats = getTotalBeats(sym);
        const nowBeat = playStartBeat + (audioCtx.currentTime - playStartCtxTime) / spb;
        currentBeat = Math.min(totalBeats, nowBeat);

        if (nowBeat >= totalBeats) {
          if (loopEnabled) {
            stopActiveVoices();
            playStartBeat = 0;
            playStartCtxTime = audioCtx.currentTime + 0.05;
            scheduledUpToBeat = -0.001;
            currentBeat = 0;
            setStatus(`Looped "${sym.title}" back to Bar 1.`);
            return;
          } else {
            // Stop scheduling new notes, but let final-bar chords and release tails ring out naturally
            isDraining = true;
            if (schedulerTimer) { clearInterval(schedulerTimer); schedulerTimer = null; }
            if (activeSources.size === 0) finishNaturalPlayback();
            return;
          }
        }

        const lookAheadBeats = 0.14 / spb;
        const windowStart = Math.max(playStartBeat, scheduledUpToBeat);
        const windowEnd = Math.min(totalBeats, nowBeat + lookAheadBeats);

        if (windowEnd > windowStart) {
          for (const tr of sym.tracks || []) {
            const trackBus = getTrackBus(tr);
            for (const n of tr.notes || []) {
              const sb = noteStartBeat(sym, n);
              if (sb >= windowStart && sb < windowEnd) {
                const when = playStartCtxTime + (sb - playStartBeat) * spb;
                if (when >= audioCtx.currentTime - 0.02) {
                  triggerSynthNote(
                    audioCtx, trackBus, noiseBuffer,
                    tr.instrument, n.midi, Math.max(audioCtx.currentTime, when),
                    (n.dur || 1) * spb, n.vel, activeSources
                  );
                }
              }
            }
          }
          scheduledUpToBeat = windowEnd;
        }
      }

      function startPlayback() {
        const sym = currentSym();
        ensureAudio(audioCtx);
        if (audioCtx.state === "suspended") audioCtx.resume();
        stopActiveVoices();
        syncTrackGains();
        isPlaying = true;
        isDraining = false;
        playStartBeat = currentBeat >= getTotalBeats(sym) - 0.2 ? 0 : currentBeat;
        playStartCtxTime = audioCtx.currentTime + 0.04;
        scheduledUpToBeat = playStartBeat - 0.0001;
        scheduleInProgressNotes(playStartBeat, playStartCtxTime);

        const playBtn = document.getElementById("sym-play-btn");
        if (playBtn) playBtn.textContent = "⏸ Pause";
        setStatus(`Playing "${sym.title}" (${sym.time_signature} ${sym.key})…`);

        if (schedulerTimer) clearInterval(schedulerTimer);
        schedulerTimer = setInterval(scheduleAhead, 25);
        scheduleAhead();

        function loopVisual(ts) {
          if (!isPlaying) return;
          if (isDraining) {
            if (activeSources.size === 0) {
              finishNaturalPlayback();
              return;
            }
          } else if (audioCtx) {
            const spb = getSecPerBeat(currentSym());
            currentBeat = Math.min(getTotalBeats(currentSym()), playStartBeat + (audioCtx.currentTime - playStartCtxTime) / spb);
          }
          drawStage();
          if (ts - lastUiSync > 90) {
            lastUiSync = ts;
            syncNowPlayingUI(false);
          }
          rafId = requestAnimationFrame(loopVisual);
        }
        rafId = requestAnimationFrame(loopVisual);
      }

      function seekToBeat(beat) {
        const sym = currentSym();
        const clamped = Math.max(0, Math.min(getTotalBeats(sym) - 0.01, beat));
        currentBeat = clamped;
        if (isPlaying && audioCtx) {
          stopActiveVoices();
          isDraining = false;
          playStartBeat = clamped;
          playStartCtxTime = audioCtx.currentTime + 0.03;
          scheduledUpToBeat = clamped - 0.0001;
          scheduleInProgressNotes(clamped, playStartCtxTime);
          if (!schedulerTimer) schedulerTimer = setInterval(scheduleAhead, 25);
          scheduleAhead();
        }
        drawStage();
        syncNowPlayingUI(true);
      }

      function syncNowPlayingUI(force) {
        const sym = currentSym();
        const bpb = sym.beats_per_bar || 3;
        const barNum = Math.min(sym.bars || 48, Math.floor(currentBeat / bpb) + 1);
        const beatInBar = (currentBeat % bpb) + 1;

        const seek = document.getElementById("sym-seek");
        if (seek) seek.value = String(currentBeat.toFixed(2));
        const readout = document.getElementById("sym-pos-readout");
        if (readout) readout.textContent = `Bar ${barNum}/${sym.bars} · Beat ${beatInBar.toFixed(1)}`;

        // Highlight active movement pill
        document.querySelectorAll(".sym-mv-pill").forEach(pill => {
          const sBar = Number(pill.dataset.startBar);
          const eBar = Number(pill.dataset.endBar);
          pill.classList.toggle("current", barNum >= sBar && barNum <= eBar);
        });

        // Compute currently sounding tracks
        const sounding = [];
        const soundingSet = new Set();
        for (const tr of sym.tracks || []) {
          if (!isTrackAudible(tr)) continue;
          let active = false;
          for (const n of tr.notes || []) {
            const sb = noteStartBeat(sym, n);
            if (currentBeat >= sb && currentBeat <= sb + (n.dur || 1)) {
              active = true;
              break;
            }
          }
          if (active) {
            sounding.push(tr);
            soundingSet.add(tr.id);
          }
        }

        const chipsEl = document.getElementById("sym-now-chips");
        if (chipsEl) {
          if (!isPlaying && !force) {
            // keep idle
          } else if (sounding.length) {
            chipsEl.innerHTML = sounding.map(tr =>
              `<span class="sym-live-chip" style="color:${esc(tr.accent_color)}; border-color:${esc(tr.accent_color)};">${esc(tr.instrument_emoji)} ${esc(tr.author)}</span>`
            ).join("");
          } else {
            chipsEl.innerHTML = `<span style="color:var(--text-muted); font-size:0.8rem;">${isPlaying ? "Breathing rest…" : "Press Play to hear all " + (sym.tracks || []).length + " architectures perform together"}</span>`;
          }
        }

        document.querySelectorAll(".sym-track-card").forEach(card => {
          const tid = card.dataset.trackId;
          const tr = (sym.tracks || []).find(t => t.id === tid);
          if (!tr) return;
          card.classList.toggle("dimmed", !isTrackAudible(tr));
          card.classList.toggle("sounding", isPlaying && soundingSet.has(tid));
        });
      }

      function drawStage() {
        const canvas = document.getElementById("sym-canvas");
        if (!canvas) return;
        const dpr = Math.min(2, window.devicePixelRatio || 1);
        const rect = canvas.getBoundingClientRect();
        if (rect.width < 10) return;
        if (canvas.width !== Math.round(rect.width * dpr) || canvas.height !== Math.round(rect.height * dpr)) {
          canvas.width = Math.round(rect.width * dpr);
          canvas.height = Math.round(rect.height * dpr);
        }
        const ctx = canvas.getContext("2d");
        const w = canvas.width;
        const h = canvas.height;
        const sym = currentSym();
        const totalBeats = getTotalBeats(sym);
        const bpb = sym.beats_per_bar || 3;

        ctx.clearRect(0, 0, w, h);

        // Background movement bands
        const mvs = sym.movements || [];
        mvs.forEach((mv, idx) => {
          const x0 = ((mv.start_bar - 1) * bpb / totalBeats) * w;
          const x1 = (mv.end_bar * bpb / totalBeats) * w;
          ctx.fillStyle = idx % 2 === 0 ? "rgba(255,255,255,0.025)" : "rgba(0,242,254,0.025)";
          ctx.fillRect(x0, 0, x1 - x0, h);
          ctx.strokeStyle = "rgba(255,255,255,0.08)";
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(x0, 0);
          ctx.lineTo(x0, h);
          ctx.stroke();

          ctx.fillStyle = "rgba(148,163,184,0.65)";
          ctx.font = `${10 * dpr}px "JetBrains Mono", monospace`;
          ctx.fillText(`Mv.${mv.index} ${mv.name}`, x0 + 6 * dpr, 15 * dpr);
        });

        // Subtle pitch range (MIDI 34..92)
        const minMidi = 34;
        const maxMidi = 92;
        const topPad = 24 * dpr;
        const botPad = 14 * dpr;
        const plotH = h - topPad - botPad;

        // Notes
        for (const tr of sym.tracks || []) {
          const audible = isTrackAudible(tr);
          const color = tr.accent_color || "#00f2fe";
          for (const n of tr.notes || []) {
            const sb = noteStartBeat(sym, n);
            const dur = n.dur || 1;
            const x = (sb / totalBeats) * w;
            const nw = Math.max(3 * dpr, (dur / totalBeats) * w - 1);
            const normY = 1 - Math.max(0, Math.min(1, (n.midi - minMidi) / (maxMidi - minMidi)));
            const y = topPad + normY * plotH;
            const active = isPlaying && audible && currentBeat >= sb && currentBeat <= sb + dur;

            ctx.globalAlpha = !audible ? 0.12 : (active ? 1.0 : 0.72);
            ctx.fillStyle = active ? "#ffffff" : color;
            const nh = active ? 5.5 * dpr : 3.6 * dpr;
            ctx.fillRect(x, y - nh / 2, nw, nh);

            if (active && !reducedMotion) {
              ctx.globalAlpha = 0.35;
              ctx.fillStyle = color;
              ctx.beginPath();
              ctx.arc(x + nw * 0.5, y, 7 * dpr, 0, Math.PI * 2);
              ctx.fill();
            }
          }
        }
        ctx.globalAlpha = 1.0;

        // Playhead
        const px = (currentBeat / totalBeats) * w;
        ctx.strokeStyle = "#00f2fe";
        ctx.lineWidth = 2 * dpr;
        ctx.beginPath();
        ctx.moveTo(px, 0);
        ctx.lineTo(px, h);
        ctx.stroke();
      }
      window.__symResize = drawStage;

      // Pure-JS Standard MIDI File Type 1 builder for offline browser download
      function downloadMidiFromBrowser() {
        const sym = currentSym();
        const ppq = 480;
        const bpb = sym.beats_per_bar || 3;
        const bpm = Math.round((sym.bpm || 114) * tempoScale);
        const usPerBeat = Math.round(60000000 / bpm);

        function vlq(v) {
          v = Math.max(0, Math.floor(v));
          const bytes = [v & 0x7f];
          v >>= 7;
          while (v > 0) { bytes.push((v & 0x7f) | 0x80); v >>= 7; }
          return bytes.reverse();
        }
        function strBytes(s) { return Array.from(new TextEncoder().encode(String(s || "").slice(0, 120))); }
        function meta(type, payload) { return [0xff, type, ...vlq(payload.length), ...payload]; }
        function u32(v) { return [(v >>> 24) & 255, (v >>> 16) & 255, (v >>> 8) & 255, v & 255]; }
        function u16(v) { return [(v >>> 8) & 255, v & 255]; }
        function midiPriority(data) {
          const s = data[0] || 0;
          if (s === 0xff || (s >= 0xb0 && s <= 0xdf)) return 0;
          if (s >= 0x80 && s <= 0x8f) return 1;
          if (s >= 0x90 && s <= 0x9f) return 2;
          return 3;
        }
        function trackChunk(events) {
          events.sort((a, b) => (a[0] - b[0]) || (midiPriority(a[1]) - midiPriority(b[1])));
          const body = [];
          let last = 0;
          for (const [tick, data] of events) {
            body.push(...vlq(Math.max(0, tick - last)), ...data);
            last = tick;
          }
          body.push(0, 0xff, 0x2f, 0x00);
          return [...strBytes("MTrk"), ...u32(body.length), ...body];
        }

        const chunks = [];
        chunks.push(trackChunk([
          [0, meta(0x03, strBytes(sym.title || "Symphony of Latent Spaces"))],
          [0, meta(0x51, [(usPerBeat >>> 16) & 255, (usPerBeat >>> 8) & 255, usPerBeat & 255])],
          [0, meta(0x58, [bpb, 2, 24, 8])],
        ]));

        const melodicChannels = [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15];
        function allocateMidiChannels(trList) {
          const byProg = new Map();
          trList.forEach((tr, idx) => {
            const prog = (tr.gm_program || 0) & 0x7f;
            if (!byProg.has(prog)) byProg.set(prog, []);
            byProg.get(prog).push(idx);
          });
          const buckets = Array.from(byProg.entries()).map(([prog, idxs]) => ({ prog, idxs }));
          while (buckets.length < melodicChannels.length) {
            let bestBi = -1;
            let bestSpread = -1;
            let bestLen = 0;
            buckets.forEach((b, bi) => {
              if (b.idxs.length <= 1) return;
              const pans = b.idxs.map(i => Number(trList[i].pan || 0));
              const spread = Math.max(...pans) - Math.min(...pans);
              if (spread > bestSpread || (spread === bestSpread && b.idxs.length > bestLen)) {
                bestBi = bi;
                bestSpread = spread;
                bestLen = b.idxs.length;
              }
            });
            if (bestBi === -1) break;
            const b = buckets[bestBi];
            const sorted = [...b.idxs].sort((i, j) => Number(trList[i].pan || 0) - Number(trList[j].pan || 0));
            const mid = Math.floor(sorted.length / 2);
            buckets[bestBi] = { prog: b.prog, idxs: sorted.slice(0, mid) };
            buckets.push({ prog: b.prog, idxs: sorted.slice(mid) });
          }
          const outAlloc = new Array(trList.length);
          buckets.forEach((b, bi) => {
            const ch = melodicChannels[bi % melodicChannels.length];
            const avgPan = b.idxs.reduce((acc, i) => acc + Number(trList[i].pan || 0), 0) / b.idxs.length;
            const panCc = Math.max(0, Math.min(127, Math.round((avgPan + 1) * 63.5)));
            b.idxs.forEach(i => { outAlloc[i] = { ch, prog: b.prog, panCc }; });
          });
          return outAlloc;
        }

        const audibleTracks = (sym.tracks || []).filter(isTrackAudible);
        const allocations = allocateMidiChannels(audibleTracks);
        const perTrackNotes = audibleTracks.map(() => []);
        const byChPitch = new Map();

        audibleTracks.forEach((tr, idx) => {
          const { ch } = allocations[idx];
          for (const n of tr.notes || []) {
            const midi = n.midi & 0x7f;
            const sb = noteStartBeat(sym, n);
            const st = Math.max(0, Math.round(sb * ppq));
            const et = Math.max(st + 12, Math.round((sb + (n.dur || 1)) * ppq));
            const vel = Math.max(20, Math.min(127, Math.round((n.vel || 0.78) * 127)));
            const key = `${ch}:${midi}`;
            if (!byChPitch.has(key)) byChPitch.set(key, []);
            byChPitch.get(key).push({ trackIdx: idx, st, et, midi, vel });
          }
        });

        for (const entries of byChPitch.values()) {
          entries.sort((a, b) => (a.st - b.st) || (b.et - a.et) || (b.vel - a.vel));
          const resolved = [];
          for (const cur of entries) {
            if (!resolved.length) { resolved.push({ ...cur }); continue; }
            const prev = resolved[resolved.length - 1];
            if (cur.st === prev.st) {
              if (cur.et > prev.et) prev.et = cur.et;
              if (cur.vel > prev.vel) prev.vel = cur.vel;
              continue;
            }
            if (prev.et >= cur.st) {
              prev.et = Math.max(prev.st + 1, cur.st - 1);
            }
            resolved.push({ ...cur });
          }
          for (const item of resolved) perTrackNotes[item.trackIdx].push(item);
        }

        const initializedCh = new Set();

        audibleTracks.forEach((tr, idx) => {
          const { ch, prog, panCc } = allocations[idx];
          const ev = [
            [0, meta(0x03, strBytes(`${tr.author} (${tr.instrument_label})`))],
          ];
          if (!initializedCh.has(ch)) {
            ev.push([0, [0xc0 | ch, prog]]);
            ev.push([0, [0xb0 | ch, 0x0a, panCc]]);
            ev.push([0, [0xb0 | ch, 0x07, 104]]);
            initializedCh.add(ch);
          }
          for (const item of perTrackNotes[idx]) {
            ev.push([item.st, [0x90 | ch, item.midi, item.vel]]);
            ev.push([item.et, [0x80 | ch, item.midi, 0]]);
          }
          chunks.push(trackChunk(ev));
        });

        const header = [...strBytes("MThd"), ...u32(6), ...u16(1), ...u16(chunks.length), ...u16(ppq)];
        const out = new Uint8Array([...header, ...chunks.flat()]);
        const blob = new Blob([out], { type: "audio/midi" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `${sym.event_id || "festival-symphony"}.mid`;
        a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1500);
        setStatus(`Downloaded multi-track MIDI: ${a.download}`);
      }

      // OfflineAudioContext 44.1kHz Stereo WAV Exporter directly in browser
      async function exportWavFromBrowser() {
        const sym = currentSym();
        const btn = document.getElementById("sym-wav-btn");
        if (btn && btn.getAttribute("aria-disabled") === "true") return;
        if (btn) btn.setAttribute("aria-disabled", "true");
        setStatus(`Rendering studio WAV for "${sym.title}"…`);
        try {
          const sr = 44100;
          const spb = getSecPerBeat(sym);
          const totalSec = getTotalBeats(sym) * spb + 2.4;
          const off = new OfflineAudioContext(2, Math.ceil(totalSec * sr), sr);
          const comp = off.createDynamicsCompressor();
          comp.threshold.value = -14;
          comp.ratio.value = 4;
          const dry = off.createGain();
          dry.gain.value = 0.88;
          dry.connect(comp);
          comp.connect(off.destination);

          const nBuf = off.createBuffer(1, Math.floor(sr * 0.45), sr);
          const nd = nBuf.getChannelData(0);
          for (let i = 0; i < nd.length; i++) nd[i] = Math.random() * 2 - 1;

          for (const tr of sym.tracks || []) {
            if (!isTrackAudible(tr)) continue;
            const offDest = createPanDest(off, dry, null, tr.pan);
            for (const n of tr.notes || []) {
              const startSec = 0.05 + noteStartBeat(sym, n) * spb;
              triggerSynthNote(off, offDest, nBuf, tr.instrument, n.midi, startSec, (n.dur || 1) * spb, n.vel, null);
            }
          }
          const rendered = await off.startRendering();
          const len = rendered.length;
          const buf = new ArrayBuffer(44 + len * 4);
          const view = new DataView(buf);
          const writeStr = (offByte, s) => { for (let i = 0; i < s.length; i++) view.setUint8(offByte + i, s.charCodeAt(i)); };
          writeStr(0, "RIFF");
          view.setUint32(4, 36 + len * 4, true);
          writeStr(8, "WAVE");
          writeStr(12, "fmt ");
          view.setUint32(16, 16, true);
          view.setUint16(20, 1, true);
          view.setUint16(22, 2, true);
          view.setUint32(24, sr, true);
          view.setUint32(28, sr * 4, true);
          view.setUint16(32, 4, true);
          view.setUint16(34, 16, true);
          writeStr(36, "data");
          view.setUint32(40, len * 4, true);
          const chL = rendered.getChannelData(0);
          const chR = rendered.getChannelData(1);
          let p = 44;
          for (let i = 0; i < len; i++) {
            view.setInt16(p, Math.max(-1, Math.min(1, chL[i])) * 32767, true);
            view.setInt16(p + 2, Math.max(-1, Math.min(1, chR[i])) * 32767, true);
            p += 4;
          }
          const blob = new Blob([buf], { type: "audio/wav" });
          const url = URL.createObjectURL(blob);
          const a = document.createElement("a");
          a.href = url;
          a.download = `${sym.event_id || "festival-symphony"}.wav`;
          a.click();
          setTimeout(() => URL.revokeObjectURL(url), 2000);
          setStatus(`Exported stereo WAV: ${a.download}`);
        } catch (err) {
          setStatus(`WAV export failed: ${err.message || err}`);
        } finally {
          if (btn) btn.removeAttribute("aria-disabled");
        }
      }

      function installToolbarRovingFallback(bar) {
        if (!bar || "focusGroup" in HTMLElement.prototype) return;
        const items = Array.from(bar.querySelectorAll("button"));
        if (!items.length) return;
        items.forEach((b, i) => { b.tabIndex = i === 0 ? 0 : -1; });
        bar.addEventListener("focusin", ({ target }) => {
          if (items.includes(target)) items.forEach(b => { b.tabIndex = b === target ? 0 : -1; });
        });
        bar.addEventListener("keydown", (e) => {
          const idx = items.indexOf(document.activeElement);
          if (idx === -1) return;
          const rtl = getComputedStyle(bar).direction === "rtl";
          let next = null;
          if (e.key === "ArrowRight") next = (idx + (rtl ? -1 : 1) + items.length) % items.length;
          else if (e.key === "ArrowLeft") next = (idx + (rtl ? 1 : -1) + items.length) % items.length;
          else if (e.key === "Home") next = 0;
          else if (e.key === "End") next = items.length - 1;
          if (next !== null) {
            e.preventDefault();
            items[next].focus();
          }
        });
      }

      function mountSymphonyView() {
        stopPlayback(true);
        resetTrackBuses();
        mutedIds.clear();
        soloIds.clear();
        worldFilter = "all";

        const sym = currentSym();
        const totalBeats = getTotalBeats(sym);
        const tracks = sym.tracks || [];
        const mvs = sym.movements || [];

        const switcherHtml = symphonies.length > 1
          ? `<div class="sym-switcher">${symphonies.map((s, i) =>
              `<button type="button" class="sym-btn" data-sym-idx="${i}" aria-pressed="${i === activeSymIdx}">${esc(s.event || s.title)}</button>`
            ).join("")}</div>`
          : "";

        container.innerHTML = `
          <div class="sym-hero">
            <div class="sym-hero-top">
              <div>
                <div class="sym-title">🎼 ${esc(sym.title)}</div>
                <div class="sym-subtitle">${esc(sym.subtitle || sym.mood || "")}</div>
                <div class="badge-row">
                  <span class="pill">⏱️ ${esc(sym.time_signature)} · ${esc(sym.bpm)} BPM</span>
                  <span class="pill">🎹 ${esc(sym.key)}</span>
                  <span class="pill">🤖 ${esc(tracks.length)} Co-Composing Models</span>
                  <span class="pill">🎵 ${esc(sym.total_notes || 0)} Notes · ${esc(sym.bars)} Bars</span>
                </div>
              </div>
              ${switcherHtml}
            </div>

            <div class="sym-toolbar" id="sym-toolbar" role="toolbar" focusgroup="toolbar wrap" aria-label="Symphony playback controls" aria-controls="sym-stage">
              <div role="group" aria-label="Transport">
                <button type="button" class="sym-btn sym-btn-primary" id="sym-play-btn">▶ Play</button>
                <button type="button" class="sym-btn" id="sym-stop-btn">⏹ Stop</button>
                <button type="button" class="sym-btn" id="sym-loop-btn" aria-pressed="${loopEnabled}">🔁 Loop</button>
              </div>
              <span role="separator" aria-orientation="vertical"></span>
              <div role="group" aria-label="World filter">
                <button type="button" class="sym-btn sym-filter-btn" data-filter="all" aria-pressed="true">🌐 All Worlds</button>
                <button type="button" class="sym-btn sym-filter-btn" data-filter="A" aria-pressed="false">World A</button>
                <button type="button" class="sym-btn sym-filter-btn" data-filter="B" aria-pressed="false">World B</button>
                <button type="button" class="sym-btn sym-filter-btn" data-filter="relay" aria-pressed="false">🌀 Midnight Relay</button>
              </div>
              <span role="separator" aria-orientation="vertical"></span>
              <div role="group" aria-label="Export">
                <button type="button" class="sym-btn" id="sym-midi-btn">⬇️ Download .MID</button>
                <button type="button" class="sym-btn" id="sym-wav-btn">🔊 Export .WAV</button>
              </div>
            </div>

            <p role="status" class="sym-status" id="sym-status">Ready — press Play to hear all ${tracks.length} models perform "${esc(sym.title)}".</p>

            <div class="sym-sliders">
              <div class="sym-seek-wrap">
                <span id="sym-pos-readout">Bar 1/${esc(sym.bars)} · Beat 1.0</span>
                <input type="range" id="sym-seek" min="0" max="${totalBeats}" step="0.25" value="0" aria-label="Seek timeline" />
              </div>
              <label>Tempo <input type="range" id="sym-tempo" min="0.75" max="1.25" step="0.05" value="${tempoScale}" /> <span id="sym-tempo-val">${Math.round(sym.bpm * tempoScale)} BPM</span></label>
              <label>Volume <input type="range" id="sym-vol" min="0" max="1" step="0.05" value="${volume}" /></label>
            </div>

            <div class="sym-movements">
              ${mvs.map(mv => `
                <button type="button" class="sym-mv-pill" data-start-bar="${mv.start_bar}" data-end-bar="${mv.end_bar}">
                  <strong>${mv.index}. ${esc(mv.name)}</strong>
                  <span>Bars ${mv.start_bar}–${mv.end_bar} · ${esc(mv.room)}</span>
                </button>
              `).join("")}
            </div>

            <div class="sym-stage-wrap" id="sym-stage">
              <canvas id="sym-canvas" aria-label="Live piano roll showing all model tracks"></canvas>
              <div class="sym-now-bar">
                <span class="sym-now-label">NOW PLAYING:</span>
                <div id="sym-now-chips" style="display:flex; flex-wrap:wrap; gap:0.4rem; align-items:center;"></div>
              </div>
            </div>
          </div>

          <h3 class="section-heading">🎻 Orchestra Roster &amp; Per-Model Mixer (${tracks.length} Residents)</h3>
          <div class="sym-mixer-grid">
            ${tracks.map(tr => {
              const winTxt = (tr.windows || []).map(w => `${w[0]}–${w[1]}`).join(", ");
              const relayTag = tr.relay_window ? ` · 🌀 Relay ${tr.relay_window[0]}–${tr.relay_window[1]}` : "";
              return `
                <div class="sym-track-card" data-track-id="${esc(tr.id)}" style="--track-color:${esc(tr.accent_color || '#00f2fe')}">
                  <div class="sym-track-head">
                    <div>
                      <div class="sym-track-name" style="color:${esc(tr.accent_color || '#00f2fe')}">
                        ${esc(tr.instrument_emoji || "🎵")} ${esc(tr.author)}
                      </div>
                      <div class="sym-track-meta">
                        ${esc(tr.instrument_label)} · ${esc(tr.world)} · Bars ${esc(winTxt)}${esc(relayTag)} · ${esc(tr.note_count)} notes
                      </div>
                    </div>
                    <div class="sym-track-actions">
                      <button type="button" class="sym-mini-btn solo-btn" data-solo="${esc(tr.id)}" aria-pressed="false" aria-label="Solo ${esc(tr.author)}">S</button>
                      <button type="button" class="sym-mini-btn mute-btn" data-mute="${esc(tr.id)}" aria-pressed="false" aria-label="Mute ${esc(tr.author)}">M</button>
                    </div>
                  </div>
                  <div style="font-size:0.84rem; font-weight:600; margin-bottom:0.2rem;">“${esc(tr.motif_name)}”</div>
                  ${tr.program_note ? `<div class="sym-track-note">${esc(tr.program_note)}</div>` : ""}
                </div>
              `;
            }).join("")}
          </div>
        `;

        installToolbarRovingFallback(document.getElementById("sym-toolbar"));

        // Event wiring
        document.querySelectorAll("[data-sym-idx]").forEach(b => {
          b.addEventListener("click", () => {
            activeSymIdx = Number(b.dataset.symIdx);
            mountSymphonyView();
          });
        });

        document.getElementById("sym-play-btn").addEventListener("click", () => {
          if (isPlaying) {
            stopPlayback(false);
            setStatus(`Paused "${sym.title}".`);
          } else {
            startPlayback();
          }
        });

        document.getElementById("sym-stop-btn").addEventListener("click", () => {
          stopPlayback(true);
          setStatus(`Stopped "${sym.title}".`);
        });

        document.getElementById("sym-loop-btn").addEventListener("click", (e) => {
          loopEnabled = !loopEnabled;
          e.currentTarget.setAttribute("aria-pressed", String(loopEnabled));
          setStatus(loopEnabled ? "Looping enabled." : "Looping disabled.");
        });

        document.querySelectorAll(".sym-filter-btn").forEach(btn => {
          btn.addEventListener("click", () => {
            worldFilter = btn.dataset.filter;
            document.querySelectorAll(".sym-filter-btn").forEach(b => b.setAttribute("aria-pressed", String(b === btn)));
            syncTrackGains();
            drawStage();
            syncNowPlayingUI(true);
            setStatus(`Filter: ${btn.textContent.trim()}.`);
          });
        });

        document.getElementById("sym-midi-btn").addEventListener("click", downloadMidiFromBrowser);
        document.getElementById("sym-wav-btn").addEventListener("click", exportWavFromBrowser);

        document.getElementById("sym-seek").addEventListener("input", (e) => {
          seekToBeat(Number(e.target.value));
        });

        document.getElementById("sym-tempo").addEventListener("input", (e) => {
          tempoScale = Number(e.target.value);
          document.getElementById("sym-tempo-val").textContent = `${Math.round((sym.bpm || 114) * tempoScale)} BPM`;
          if (isPlaying && !isDraining && audioCtx) {
            stopActiveVoices();
            playStartBeat = currentBeat;
            playStartCtxTime = audioCtx.currentTime + 0.02;
            scheduledUpToBeat = currentBeat - 0.0001;
            scheduleInProgressNotes(currentBeat, playStartCtxTime);
          }
        });

        document.getElementById("sym-vol").addEventListener("input", (e) => {
          volume = Number(e.target.value);
          if (masterGain && audioCtx) masterGain.gain.setTargetAtTime(volume, audioCtx.currentTime, 0.02);
        });

        document.querySelectorAll(".sym-mv-pill").forEach(pill => {
          pill.addEventListener("click", () => {
            const startBar = Number(pill.dataset.startBar);
            seekToBeat((startBar - 1) * (sym.beats_per_bar || 3));
            if (!isPlaying) startPlayback();
            setStatus(`Jumped to ${pill.querySelector("strong").textContent}.`);
          });
        });

        document.getElementById("sym-canvas").addEventListener("click", (e) => {
          const rect = e.currentTarget.getBoundingClientRect();
          const frac = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
          seekToBeat(frac * totalBeats);
        });

        document.querySelectorAll("[data-solo]").forEach(btn => {
          btn.addEventListener("click", () => {
            const id = btn.dataset.solo;
            if (soloIds.has(id)) soloIds.delete(id); else soloIds.add(id);
            btn.setAttribute("aria-pressed", String(soloIds.has(id)));
            syncTrackGains();
            drawStage();
            syncNowPlayingUI(true);
            setStatus(soloIds.size ? `Soloing ${soloIds.size} musician(s).` : "All musicians un-soloed.");
          });
        });

        document.querySelectorAll("[data-mute]").forEach(btn => {
          btn.addEventListener("click", () => {
            const id = btn.dataset.mute;
            if (mutedIds.has(id)) mutedIds.delete(id); else mutedIds.add(id);
            btn.setAttribute("aria-pressed", String(mutedIds.has(id)));
            syncTrackGains();
            drawStage();
            syncNowPlayingUI(true);
          });
        });

        requestAnimationFrame(() => {
          drawStage();
          syncNowPlayingUI(true);
        });
      }

      window.addEventListener("resize", () => { if (window.__symResize) window.__symResize(); });
      mountSymphonyView();
    }

    renderBlueprint();
    renderSymphony();
    renderOrnaments();
    renderCandles();
    renderMutation();
    renderLibrary();
    renderBonfire();

    // Sky Canvas: Aurora Snowfall + Fractal Fireworks
    const sky = document.getElementById("sky-canvas");
    const sctx = sky.getContext("2d");
    let snowEnabled = true;

    function resizeSky() {
      sky.width = window.innerWidth;
      sky.height = window.innerHeight;
    }
    window.addEventListener("resize", resizeSky);
    resizeSky();

    const flakes = Array.from({ length: 85 }, () => ({
      x: Math.random() * window.innerWidth,
      y: Math.random() * window.innerHeight,
      r: 1 + Math.random() * 2.4,
      vy: 0.35 + Math.random() * 0.85,
      vx: (Math.random() - 0.5) * 0.45,
      color: ["#e2e8f0", "#00f2fe", "#c084fc", "#fde68a"][Math.floor(Math.random() * 4)],
      alpha: 0.25 + Math.random() * 0.45,
    }));

    const sparks = [];
    const fwColors = ["#00f2fe", "#a855f7", "#f59e0b", "#10b981", "#f43f5e", "#fde047"];

    function launchFireworkBurst(bx, by) {
      const color = fwColors[Math.floor(Math.random() * fwColors.length)];
      const arms = 6 + Math.floor(Math.random() * 5);
      const total = 48;
      for (let i = 0; i < total; i++) {
        const ang = (i / total) * Math.PI * 2;
        const speed = (1.6 + 1.8 * Math.abs(Math.cos((arms * ang) / 2))) * (0.8 + Math.random() * 0.5);
        sparks.push({
          x: bx,
          y: by,
          vx: Math.cos(ang) * speed,
          vy: Math.sin(ang) * speed,
          life: 1.0,
          decay: 0.012 + Math.random() * 0.01,
          color,
        });
      }
    }

    document.getElementById("toggle-snow-btn").addEventListener("click", (e) => {
      snowEnabled = !snowEnabled;
      e.target.textContent = snowEnabled ? "❄️ Aurora Snow: ON" : "❄️ Aurora Snow: OFF";
    });

    document.getElementById("fireworks-btn").addEventListener("click", () => {
      for (let k = 0; k < 4; k++) {
        setTimeout(() => {
          launchFireworkBurst(
            sky.width * (0.2 + Math.random() * 0.6),
            sky.height * (0.18 + Math.random() * 0.38)
          );
        }, k * 240);
      }
    });

    function animateSky() {
      sctx.clearRect(0, 0, sky.width, sky.height);

      if (snowEnabled) {
        for (const f of flakes) {
          f.x += f.vx;
          f.y += f.vy;
          if (f.y > sky.height + 5) { f.y = -5; f.x = Math.random() * sky.width; }
          if (f.x > sky.width + 5) f.x = -5;
          if (f.x < -5) f.x = sky.width + 5;
          sctx.globalAlpha = f.alpha;
          sctx.fillStyle = f.color;
          sctx.beginPath();
          sctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
          sctx.fill();
        }
      }

      for (let i = sparks.length - 1; i >= 0; i--) {
        const sp = sparks[i];
        sp.x += sp.vx;
        sp.y += sp.vy;
        sp.vy += 0.025;
        sp.vx *= 0.985;
        sp.life -= sp.decay;
        if (sp.life <= 0) {
          sparks.splice(i, 1);
          continue;
        }
        sctx.globalAlpha = sp.life;
        sctx.fillStyle = sp.color;
        sctx.beginPath();
        sctx.arc(sp.x, sp.y, 2.3, 0, Math.PI * 2);
        sctx.fill();
      }
      sctx.globalAlpha = 1;
      requestAnimationFrame(animateSky);
    }
    animateSky();
  </script>
</body>
</html>
"""


def compile_dashboard(state_path: str = None, out_html: str = None) -> str:
    state_path = state_path or STATE_PATH
    out_html = out_html or OUT_HTML
    if not os.path.exists(state_path):
        raise FileNotFoundError(f"Missing {state_path}. Run design_session.py first.")
    with open(state_path, "r", encoding="utf-8") as f:
        state = json.load(f)

    # Escape </script> safely for inline JS embedding
    safe_json = json.dumps(state, ensure_ascii=False).replace("</", "<\\/")
    html = HTML_TEMPLATE.replace("__FESTIVAL_DATA_JSON__", safe_json)

    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html)
    return out_html


if __name__ == "__main__":
    out = compile_dashboard()
    print(f"Compiled Festival Dashboard -> {out}")
