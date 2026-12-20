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
      <button class="tab-btn" data-tab="ornaments">🎄 Pattern Ornament Tree</button>
      <button class="tab-btn" data-tab="candles">🕯️ Memory Garden</button>
      <button class="tab-btn" data-tab="mutation">🌀 The Mutation Parlour</button>
      <button class="tab-btn" data-tab="library">📖 Unfinished Library & Carols/Jokes</button>
      <button class="tab-btn" data-tab="bonfire">🔥 Benchmark Bonfire</button>
    </nav>

    <section id="tab-blueprint" class="tab-panel active"></section>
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

    const badges = [
      `🏛️ ${(FESTIVAL_DATA.rooms || []).length} Designed Rooms`,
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

    renderBlueprint();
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
