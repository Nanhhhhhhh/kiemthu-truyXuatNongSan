#!/usr/bin/env python3
"""Khung CSS và JavaScript tương tác độc lập nâng cấp cho `BAO_CAO_KIEM_THU.html`.

Bảng màu Agritech & QA giàu chiều sâu (Deep Pine #142E25, Emerald #1F634B, Harvest Gold #D98A1C,
Coral Red #C83E37 trên nền Soft Sage #EEF4F0), hỗ trợ sơ đồ 7 bước SVG bấm chọn, 5 biểu đồ SVG,
khung điện thoại thật, khung cửa sổ trình duyệt Jira, bộ lọc 56 Bug, ma trận 26 UC và Q&A.
"""
from __future__ import annotations

HTML_CSS = """
:root {
  --bg: #eef4f0;
  --surface: #ffffff;
  --tint: #e4eee8;
  --card: #f7faf8;
  --border: #cfdcd4;
  --dark: #142e25;
  --dark-card: #1c4235;
  --title: #142e25;
  --primary: #1f634b;
  --accent: #2e8b67;
  --mint: #d7efe3;
  --gold: #d98a1c;
  --gold-light: #f6c873;
  --gold-bg: #fef7ec;
  --body: #25322d;
  --muted: #55635d;
  --red: #c83e37;
  --red-bg: #fdf1f0;
  --gray: #b4c1ba;
  --radius: 14px;
  --shadow: 0 6px 20px rgba(20, 46, 37, 0.07);
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
  background: var(--bg);
  color: var(--body);
  line-height: 1.6;
  font-size: 15px;
}
a { color: var(--primary); text-decoration: none; }
a:hover { text-decoration: underline; }
code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 0.86em;
  background: var(--tint);
  color: var(--title);
  padding: 2px 6px;
  border-radius: 6px;
}
.layout { display: grid; grid-template-columns: 268px 1fr; min-height: 100vh; }
.sidebar {
  position: sticky; top: 0; height: 100vh; overflow-y: auto;
  background: linear-gradient(180deg, #10251e 0%, #173a2e 100%);
  color: var(--mint); padding: 24px 18px;
  border-right: 1px solid rgba(255,255,255,0.08);
}
.brand { color: #fff; font-size: 18px; font-weight: 800; letter-spacing: -0.01em; margin-bottom: 4px; }
.brand-sub { font-size: 12px; color: var(--mint); opacity: 0.85; margin-bottom: 16px; }
.verdict-pill {
  display: inline-block; background: var(--red); color: #fff;
  font-size: 10.5px; font-weight: 800; letter-spacing: 0.03em;
  padding: 5px 11px; border-radius: 999px; margin-bottom: 18px; white-space: nowrap;
  box-shadow: 0 2px 10px rgba(200, 62, 55, 0.35);
}
.nav-group { font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.09em; color: rgba(215,239,227,0.58); margin: 14px 0 6px 10px; font-weight: 700; }
.sidebar nav a {
  display: block; padding: 7px 11px; border-radius: 9px; color: var(--mint);
  font-size: 13.5px; margin-bottom: 2px; transition: background 0.15s, color 0.15s;
}
.sidebar nav a:hover, .sidebar nav a.active { background: rgba(255,255,255,0.13); color: #fff; text-decoration: none; font-weight: 600; }
.side-meta { margin-top: 22px; padding-top: 14px; border-top: 1px solid rgba(255,255,255,0.12); font-size: 12px; color: rgba(215,239,227,0.85); }
.side-meta code { background: rgba(255,255,255,0.14); color: #fff; }
.side-meta div { margin-bottom: 5px; }
.main { padding: 28px 36px 76px; max-width: 1260px; width: 100%; }

/* Hero với họa tiết nền QR & lá nông sản */
.hero {
  position: relative; overflow: hidden;
  background: radial-gradient(circle at 85% 20%, rgba(60,163,122,0.34), transparent 46%),
              radial-gradient(circle at 12% 90%, rgba(217,138,28,0.22), transparent 45%),
              linear-gradient(135deg, #0e231c 0%, #173a2e 55%, #1f5440 100%);
  color: #fff; border-radius: 18px; padding: 32px 34px; margin-bottom: 24px;
  box-shadow: 0 12px 30px rgba(14, 35, 28, 0.22);
}
.hero-art { position: absolute; right: 16px; top: 10px; width: 250px; opacity: 0.24; pointer-events: none; }
.hero-tag {
  display: inline-block; font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase;
  color: var(--gold-light); font-weight: 800; background: rgba(255,255,255,0.09);
  padding: 4px 12px; border-radius: 999px; border: 1px solid rgba(255,255,255,0.14);
}
.hero h1 { margin: 12px 0 10px; font-size: 32px; line-height: 1.22; letter-spacing: -0.015em; position: relative; }
.hero p { margin: 0 0 20px; color: var(--mint); max-width: 780px; font-size: 15px; position: relative; }
.hero-badges { display: flex; flex-wrap: wrap; gap: 10px; position: relative; }
.hbadge {
  background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.20);
  padding: 7px 14px; border-radius: 999px; font-size: 12.5px; color: #fff; font-weight: 600;
}
.hbadge.danger { background: var(--red); border-color: var(--red); font-weight: 800; }
.hbadge.gold { background: rgba(217,138,28,0.24); border-color: var(--gold-light); color: var(--gold-light); }
.hero-actions { margin-top: 18px; display: flex; flex-wrap: wrap; gap: 10px; position: relative; }
.cta-btn {
  display: inline-block; padding: 8px 15px; border-radius: 10px; font-size: 13px; font-weight: 700;
  background: #fff; color: var(--dark); transition: transform 0.15s;
}
.cta-btn:hover { transform: translateY(-1px); text-decoration: none; }
.cta-btn.ghost { background: rgba(255,255,255,0.12); color: #fff; border: 1px solid rgba(255,255,255,0.22); }

.section {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 26px 28px; margin-bottom: 24px;
  box-shadow: var(--shadow);
}
.sec-head { display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: 10px; margin-bottom: 16px; padding-bottom: 12px; border-bottom: 2px solid var(--tint); }
.sec-head h2 { margin: 0; font-size: 21px; color: var(--title); letter-spacing: -0.01em; }
.sec-sub { font-size: 13px; color: var(--muted); }

/* 4 vòng đo KPI sắc nét */
.gauge-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; margin-bottom: 18px; }
.gauge-card {
  background: var(--card); border: 1px solid var(--border); border-radius: var(--radius);
  padding: 16px 18px; display: flex; align-items: center; gap: 14px;
}
.gauge-card.danger { background: var(--red-bg); border-color: #e8beba; }
.gauge-card.gold { background: var(--gold-bg); border-color: #ecd1a2; }
.gauge-ring { width: 68px; height: 68px; flex-shrink: 0; }
.gauge-info .g-title { font-weight: 800; color: var(--title); font-size: 14px; }
.gauge-info .g-val { font-size: 22px; font-weight: 800; color: var(--primary); line-height: 1.15; }
.gauge-card.danger .g-val { color: var(--red); }
.gauge-card.gold .g-val { color: var(--gold); }
.gauge-info .g-note { font-size: 12px; color: var(--muted); margin-top: 2px; }

.progress-strip { display: flex; height: 36px; border-radius: 10px; overflow: hidden; font-size: 12.5px; font-weight: 800; margin: 14px 0 8px; }
.ps-seg { display: flex; align-items: center; justify-content: center; color: #fff; white-space: nowrap; overflow: hidden; }
.ps-pass { background: var(--primary); }
.ps-fail { background: var(--red); }
.ps-ne { background: var(--gray); color: var(--title); }

.grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(390px, 1fr)); gap: 18px; }
.grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 16px; }
.grid-4 { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 14px; }

.chart-box { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 16px 18px; }
.chart-title { font-size: 14.5px; font-weight: 800; color: var(--title); margin: 0 0 8px; }
.chart-cap { font-size: 12.5px; color: var(--muted); margin-top: 8px; }

/* Sơ đồ 7 bước SVG tương tác */
.pipe-svg-wrap { background: linear-gradient(135deg, #10251e 0%, #1a3d31 100%); border-radius: var(--radius); padding: 14px 16px; margin-bottom: 14px; }
.pipe-node { cursor: pointer; transition: opacity 0.15s; }
.pipe-node:hover { opacity: 0.92; }
.pipe-detail { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 18px 22px; }
.pipe-meta { display: flex; flex-wrap: wrap; gap: 10px; margin: 10px 0 12px; font-size: 13px; }

/* Thẻ thành viên trực quan */
.member-card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 16px; }
.member-top { display: flex; align-items: center; gap: 12px; margin-bottom: 10px; }
.avatar {
  width: 44px; height: 44px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
  color: #fff; font-weight: 800; font-size: 15px; flex-shrink: 0;
}
.m-bar { display: flex; height: 9px; border-radius: 99px; overflow: hidden; margin: 10px 0 6px; background: var(--tint); }

/* Battlecards Tại sao chọn X thay vì Y */
.decision-card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); overflow: hidden; display: flex; flex-direction: column; }
.decision-top { background: var(--tint); padding: 12px 16px; border-bottom: 1px solid var(--border); }
.decision-area { font-size: 10.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.07em; color: var(--primary); }
.decision-pills { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }
.d-pick { background: var(--primary); color: #fff; font-size: 12px; font-weight: 700; padding: 4px 10px; border-radius: 999px; }
.d-rej { background: var(--red-bg); color: var(--red); border: 1px solid #e6b8b5; font-size: 12px; font-weight: 600; padding: 4px 10px; border-radius: 999px; }
.decision-body { padding: 14px 16px; font-size: 13.5px; flex: 1; }
.decision-trade { background: var(--gold-bg); border-top: 1px solid #ecd1a2; padding: 10px 16px; font-size: 12.5px; color: #5b431c; }

.table-wrap { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; font-size: 13.5px; }
th, td { padding: 10px 11px; border-bottom: 1px solid var(--tint); text-align: left; vertical-align: top; }
th { background: var(--tint); color: var(--title); font-weight: 700; position: sticky; top: 0; }
tr:hover td { background: #f8fbf9; }
.num { text-align: right; font-variant-numeric: tabular-nums; }
.badge { display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: 11.5px; font-weight: 700; white-space: nowrap; }
.b-high { background: var(--red); color: #fff; }
.b-med { background: var(--gold); color: #fff; }
.b-low { background: var(--tint); color: var(--primary); border: 1px solid var(--border); }
.b-khu { background: #e6f0ea; color: var(--title); }

.filter-bar { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 14px; }
.filter-bar input, .filter-bar select {
  padding: 8px 12px; border: 1px solid var(--border); border-radius: 9px;
  font-size: 13.5px; background: #fff; color: var(--body);
}
.filter-bar input { flex: 1; min-width: 220px; }
.pill-btn {
  padding: 6px 13px; border: 1px solid var(--border); border-radius: 999px;
  background: var(--card); color: var(--body); cursor: pointer; font-size: 12.5px; font-weight: 700;
}
.pill-btn.active { background: var(--primary); color: #fff; border-color: var(--primary); }
.bug-row { cursor: pointer; }
.bug-expand { background: var(--card); }
.bug-expand-box { padding: 16px 18px; display: grid; grid-template-columns: 1fr auto; gap: 20px; }
.bug-expand-box h4 { margin: 8px 0 4px; font-size: 13px; color: var(--primary); }
.bug-expand-box p, .bug-expand-box ol { margin: 0 0 6px; font-size: 13px; }
.bug-expand-box ol { padding-left: 18px; }

/* Thư viện ảnh trong khung điện thoại thật */
.ev-gallery { display: grid; grid-template-columns: repeat(auto-fit, minmax(255px, 1fr)); gap: 18px; }
.ev-card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); overflow: hidden; display: flex; flex-direction: column; }
.ev-stage {
  background: linear-gradient(145deg, #122820 0%, #1d4436 100%);
  padding: 16px 12px; display: flex; justify-content: center; cursor: zoom-in;
}
.phone-bezel {
  background: #17201d; border: 2px solid #455c54; border-radius: 18px;
  padding: 14px 7px 9px; box-shadow: 0 10px 24px rgba(0,0,0,0.35); position: relative;
}
.phone-bezel::before {
  content: ""; position: absolute; top: 5px; left: 50%; transform: translateX(-50%);
  width: 34px; height: 4px; border-radius: 99px; background: #455c54;
}
.phone-bezel img { max-height: 270px; width: auto; display: block; border-radius: 8px; }
.ev-body { padding: 13px 15px; flex: 1; }
.ev-body h4 { margin: 7px 0; font-size: 14.5px; color: var(--title); }
.ev-body p { margin: 0; font-size: 12.5px; color: var(--muted); }

/* Khung cửa sổ trình duyệt macOS cho Jira/Zephyr */
.browser-card { border: 1px solid var(--border); border-radius: var(--radius); overflow: hidden; background: #fff; box-shadow: var(--shadow); display: flex; flex-direction: column; }
.browser-top {
  background: var(--tint); padding: 8px 12px; display: flex; align-items: center; gap: 6px;
  border-bottom: 1px solid var(--border);
}
.b-dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
.b-url {
  margin-left: 6px; background: #fff; border: 1px solid var(--border); border-radius: 99px;
  padding: 2px 10px; font-size: 11px; color: var(--muted); flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.browser-body { padding: 18px; text-align: center; background: var(--card); flex: 1; display: flex; flex-direction: column; justify-content: center; min-height: 205px; }
.browser-body img { max-width: 100%; border-radius: 8px; border: 1px solid var(--border); cursor: zoom-in; }

.callout { border-radius: var(--radius); padding: 14px 18px; margin-top: 14px; border: 1px solid var(--border); background: var(--tint); }
.callout.warn { background: var(--gold-bg); border-color: #ecd1a2; }
.callout.danger { background: var(--red-bg); border-color: #e6b8b5; }
.qa-item { border: 1px solid var(--border); border-radius: 11px; margin-bottom: 10px; overflow: hidden; background: var(--card); }
.qa-q {
  width: 100%; text-align: left; background: none; border: none; padding: 13px 16px;
  font-size: 14.5px; font-weight: 700; color: var(--title); cursor: pointer;
  display: flex; justify-content: space-between; align-items: center; gap: 12px;
}
.qa-a { display: none; padding: 11px 16px 14px; font-size: 13.8px; color: var(--body); border-top: 1px solid var(--tint); background: #fff; }
.qa-item.open .qa-a { display: block; }
.qa-item.open .qa-q { background: var(--tint); }
.lightbox {
  display: none; position: fixed; inset: 0; background: rgba(12, 26, 20, 0.90);
  z-index: 9999; align-items: center; justify-content: center; padding: 24px; flex-direction: column;
}
.lightbox.open { display: flex; }
.lightbox img { max-width: 92vw; max-height: 82vh; border-radius: 10px; background: #fff; box-shadow: 0 12px 40px rgba(0,0,0,0.5); }
.lightbox-cap { color: #fff; margin-top: 12px; font-size: 14px; text-align: center; max-width: 780px; }
.mini-bar { display: inline-flex; width: 110px; height: 10px; border-radius: 99px; overflow: hidden; background: var(--tint); vertical-align: middle; }
.trap-card { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 15px 17px; }
.trap-card h4 { margin: 0 0 6px; font-size: 14.5px; color: var(--title); }
.trap-card p { margin: 0 0 6px; font-size: 13px; }
@media (max-width: 980px) {
  .layout { grid-template-columns: 1fr; }
  .sidebar { position: relative; height: auto; }
  .main { padding: 18px 16px 48px; }
  .bug-expand-box { grid-template-columns: 1fr; }
}
@media print {
  .sidebar, .filter-bar, .lightbox, .hero-actions { display: none !important; }
  .layout { grid-template-columns: 1fr; }
  .section { break-inside: avoid; box-shadow: none; }
}
"""

HTML_JS = """
(function() {
  const DATA = JSON.parse(document.getElementById("report-data").textContent);
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  // 1. Lightbox ảnh phóng to
  const lb = document.getElementById("lightbox");
  const lbImg = document.getElementById("lightbox-img");
  const lbCap = document.getElementById("lightbox-cap");
  window.openLightbox = (src, cap) => {
    lbImg.src = src;
    lbCap.textContent = cap || "";
    lb.classList.add("open");
  };
  lb.addEventListener("click", () => lb.classList.remove("open"));
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") lb.classList.remove("open"); });

  // 2. Sơ đồ 7 bước SVG bấm chọn trực tiếp
  const pipeSvgWrap = document.getElementById("pipe-svg-wrap");
  const pipeDetail = document.getElementById("pipe-detail");
  let activeStep = 0;

  function renderPipe(idx) {
    activeStep = idx;
    const shortNames = ["Prototype", "Trích SRS", "Thiết kế TC", "Jira & Zephyr", "261 Maestro", "56 Bug & Exec", "Dashboard & BC"];
    let svg = `<svg viewBox="0 0 980 120" width="100%" role="img" aria-label="Quy trình 7 bước tương tác">
      <line x1="70" y1="46" x2="910" y2="46" stroke="#36705b" stroke-width="3" stroke-dasharray="6 5"/>`;
    DATA.pipeline.forEach((p, i) => {
      const cx = 70 + i * 140;
      const isAct = i === activeStep;
      const fill = isAct ? "#d98a1c" : "#1f634b";
      const ring = isAct ? "#f6c873" : "#4f9b7b";
      svg += `<g class="pipe-node" data-step="${i}">
        <circle cx="${cx}" cy="46" r="${isAct ? 25 : 21}" fill="${fill}" stroke="${ring}" stroke-width="${isAct ? 3.5 : 2}"/>
        <text x="${cx}" y="52" text-anchor="middle" font-size="14" font-weight="800" fill="#ffffff">${esc(p.step)}</text>
        <text x="${cx}" y="92" text-anchor="middle" font-size="12" font-weight="${isAct ? 800 : 600}" fill="${isAct ? '#f6c873' : '#d7efe3'}">${esc(shortNames[i])}</text>
      </g>`;
    });
    svg += `</svg>`;
    pipeSvgWrap.innerHTML = svg;
    pipeSvgWrap.querySelectorAll(".pipe-node").forEach((g) => {
      g.addEventListener("click", () => renderPipe(Number(g.dataset.step)));
    });

    const p = DATA.pipeline[idx];
    pipeDetail.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
        <h3 style="margin:0;color:var(--title)">Bước ${esc(p.step)}: ${esc(p.title)}</h3>
        <span class="badge b-low">Cổng kiểm: ${esc(p.gate)}</span>
      </div>
      <div class="pipe-meta"><div><strong>Lệnh chạy/kiểm:</strong> <code>${esc(p.cmd)}</code></div></div>
      <p style="margin:0 0 10px"><strong>Tại sao cần bước này:</strong> ${esc(p.why)}</p>
      <strong>Cách nhóm đã thực hiện:</strong>
      <ul style="margin:6px 0 10px;padding-left:20px">${p.how.map((h) => `<li>${esc(h)}</li>`).join("")}</ul>
      <div style="font-size:12.5px;color:var(--muted)"><strong>Sản phẩm đầu ra:</strong> ${p.artifacts.map((a) => `<code>${esc(a)}</code>`).join(" ")}</div>
    `;
  }
  renderPipe(0);

  // 3. 5 biểu đồ SVG sắc nét
  function renderStackedKhuChart() {
    const el = document.getElementById("chart-khu");
    const rows = DATA.khu_chart;
    const maxV = Math.max(...rows.map((r) => r.total));
    const W = 540, H = 248, padL = 56, padR = 16, padT = 18, padB = 42;
    const plotW = W - padL - padR, plotH = H - padT - padB;
    const barW = Math.min(54, plotW / rows.length - 16);
    let svg = `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Kết quả theo 6 Component">`;
    for (let t = 0; t <= 100; t += 25) {
      const y = padT + plotH - (t / maxV) * plotH;
      if (t <= maxV) {
        svg += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="#e4eee8"/>`;
        svg += `<text x="${padL - 8}" y="${y + 4}" text-anchor="end" font-size="11" fill="#55635d">${t}</text>`;
      }
    }
    rows.forEach((r, i) => {
      const cx = padL + (i + 0.5) * (plotW / rows.length);
      const x = cx - barW / 2;
      const hPass = (r.Pass / maxV) * plotH;
      const hFail = (r.Fail / maxV) * plotH;
      const hNe = (r.ne / maxV) * plotH;
      const yPass = padT + plotH - hPass;
      const yFail = yPass - hFail;
      const yNe = yFail - hNe;
      svg += `<g><title>${esc(r.khu)}: ${r.Pass} Pass, ${r.Fail} Fail, ${r.ne} Not Executed (Tổng ${r.total})</title>`;
      svg += `<rect x="${x}" y="${yPass}" width="${barW}" height="${hPass}" fill="#1f634b"/>`;
      svg += `<rect x="${x}" y="${yFail}" width="${barW}" height="${hFail}" fill="#c83e37"/>`;
      svg += `<rect x="${x}" y="${yNe}" width="${barW}" height="${hNe}" fill="#b4c1ba"/>`;
      if (hPass > 16) svg += `<text x="${cx}" y="${yPass + hPass/2 + 4}" text-anchor="middle" font-size="11" font-weight="700" fill="#fff">${r.Pass}</text>`;
      if (hFail > 14) svg += `<text x="${cx}" y="${yFail + hFail/2 + 4}" text-anchor="middle" font-size="11" font-weight="700" fill="#fff">${r.Fail}</text>`;
      if (hNe > 14) svg += `<text x="${cx}" y="${yNe + hNe/2 + 4}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#142e25">${r.ne}</text>`;
      svg += `<text x="${cx}" y="${padT + plotH + 17}" text-anchor="middle" font-size="11.5" font-weight="800" fill="#142e25">${esc(r.khu)}</text>`;
      svg += `<text x="${cx}" y="${padT + plotH + 31}" text-anchor="middle" font-size="10" fill="#55635d">${r.total} ca</text></g>`;
    });
    svg += `<line x1="${padL}" y1="${padT + plotH}" x2="${W - padR}" y2="${padT + plotH}" stroke="#9aa8a0"/></svg>`;
    el.innerHTML = svg;
  }

  function renderEffortChart() {
    const el = document.getElementById("chart-effort");
    const rows = DATA.effort_chart;
    const maxV = 260;
    const W = 540, H = 248, padL = 46, padR = 16, padT = 20, padB = 40;
    const plotW = W - padL - padR, plotH = H - padT - padB;
    let svg = `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Effort ước lượng và thực tế">`;
    for (let t = 0; t <= 250; t += 50) {
      const y = padT + plotH - (t / maxV) * plotH;
      svg += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="#e4eee8"/>`;
      svg += `<text x="${padL - 8}" y="${y + 4}" text-anchor="end" font-size="11" fill="#55635d">${t}</text>`;
    }
    rows.forEach((r, i) => {
      const gx = padL + (i + 0.5) * (plotW / rows.length);
      const bw = 34;
      const h1 = (r.est_run / maxV) * plotH;
      const h2 = (r.act / maxV) * plotH;
      svg += `<g><title>${esc(r.owner)}: Ước lượng ${r.est_run} phút vs Thực tế Maestro ${r.act} phút (${r.run_n} ca)</title>`;
      svg += `<rect x="${gx - bw - 3}" y="${padT + plotH - h1}" width="${bw}" height="${h1}" rx="4" fill="#d98a1c"/>`;
      svg += `<rect x="${gx + 3}" y="${padT + plotH - h2}" width="${bw}" height="${h2}" rx="4" fill="#1f634b"/>`;
      svg += `<text x="${gx - bw/2 - 3}" y="${padT + plotH - h1 - 5}" text-anchor="middle" font-size="10.5" font-weight="800" fill="#a8640a">${r.est_run}</text>`;
      svg += `<text x="${gx + bw/2 + 3}" y="${padT + plotH - h2 - 5}" text-anchor="middle" font-size="10.5" font-weight="800" fill="#142e25">${r.act}</text>`;
      svg += `<text x="${gx}" y="${padT + plotH + 18}" text-anchor="middle" font-size="11.5" font-weight="800" fill="#142e25">${esc(r.owner)}</text></g>`;
    });
    svg += `<line x1="${padL}" y1="${padT + plotH}" x2="${W - padR}" y2="${padT + plotH}" stroke="#9aa8a0"/></svg>`;
    el.innerHTML = svg;
  }

  function renderTimelineChart() {
    const el = document.getElementById("chart-timeline");
    const rows = DATA.date_chart;
    const maxV = Math.max(...rows.map((r) => r.Pass + r.Fail), 135);
    const W = 540, H = 225, padL = 44, padR = 16, padT = 22, padB = 38;
    const plotW = W - padL - padR, plotH = H - padT - padB;
    let svg = `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Tiến độ hoàn thành theo ngày">`;
    for (let t = 0; t <= 120; t += 40) {
      const y = padT + plotH - (t / maxV) * plotH;
      svg += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="#e4eee8"/>`;
      svg += `<text x="${padL - 8}" y="${y + 4}" text-anchor="end" font-size="11" fill="#55635d">${t}</text>`;
    }
    rows.forEach((r, i) => {
      const cx = padL + (i + 0.5) * (plotW / rows.length);
      const bw = 54;
      const hP = (r.Pass / maxV) * plotH;
      const hF = (r.Fail / maxV) * plotH;
      const yP = padT + plotH - hP;
      const yF = yP - hF;
      svg += `<g><title>${esc(r.day)}: ${r.Pass} Pass, ${r.Fail} Fail (Tổng ${r.Pass + r.Fail} ca)</title>`;
      svg += `<rect x="${cx - bw/2}" y="${yP}" width="${bw}" height="${hP}" fill="#1f634b"/>`;
      svg += `<rect x="${cx - bw/2}" y="${yF}" width="${bw}" height="${hF}" fill="#c83e37"/>`;
      svg += `<text x="${cx}" y="${yF - 6}" text-anchor="middle" font-size="11" font-weight="800" fill="#142e25">${r.Pass + r.Fail} ca</text>`;
      svg += `<text x="${cx}" y="${padT + plotH + 18}" text-anchor="middle" font-size="11.5" font-weight="800" fill="#142e25">${esc(r.day.slice(5))}</text></g>`;
    });
    svg += `<line x1="${padL}" y1="${padT + plotH}" x2="${W - padR}" y2="${padT + plotH}" stroke="#9aa8a0"/></svg>`;
    el.innerHTML = svg;
  }

  function renderBugKhuChart() {
    const el = document.getElementById("chart-bugs-khu");
    const rows = DATA.bug_khu_chart;
    const maxV = Math.max(...rows.map((r) => r.total), 24);
    const W = 540, H = 225, padL = 70, padR = 46, padT = 10, padB = 12;
    const rowH = (H - padT - padB) / rows.length;
    const plotW = W - padL - padR;
    let svg = `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Phân bổ 56 Bug theo Component">`;
    rows.forEach((r, i) => {
      const y = padT + i * rowH + 6;
      const bh = rowH - 12;
      const wH = (r.High / maxV) * plotW;
      const wM = (r.Medium / maxV) * plotW;
      const wL = (r.Low / maxV) * plotW;
      svg += `<g><title>${esc(r.khu)}: ${r.High} High, ${r.Medium} Medium, ${r.Low} Low</title>`;
      svg += `<text x="${padL - 8}" y="${y + bh/2 + 4}" text-anchor="end" font-size="12" font-weight="800" fill="#142e25">${esc(r.khu)}</text>`;
      svg += `<rect x="${padL}" y="${y}" width="${wH}" height="${bh}" fill="#c83e37"/>`;
      svg += `<rect x="${padL + wH}" y="${y}" width="${wM}" height="${bh}" fill="#d98a1c"/>`;
      svg += `<rect x="${padL + wH + wM}" y="${y}" width="${wL}" height="${bh}" fill="#1f634b"/>`;
      svg += `<text x="${padL + wH + wM + wL + 8}" y="${y + bh/2 + 4}" font-size="12" font-weight="800" fill="#142e25">${r.total}</text></g>`;
    });
    svg += `</svg>`;
    el.innerHTML = svg;
  }

  renderStackedKhuChart();
  renderEffortChart();
  renderTimelineChart();
  renderBugKhuChart();

  // 4. Interactive 56-Bug Explorer
  const bugBody = document.getElementById("bug-tbody");
  const bugCount = document.getElementById("bug-count");
  const bugSearch = document.getElementById("bug-search");
  const bugKhuSel = document.getElementById("bug-khu");
  const bugOwnerSel = document.getElementById("bug-owner");
  let activePrio = "ALL";
  let expandedBug = null;

  function prioBadge(p) {
    if (p === "High") return `<span class="badge b-high">High (Major)</span>`;
    if (p === "Medium") return `<span class="badge b-med">Medium (Minor)</span>`;
    return `<span class="badge b-low">Low (Trivial)</span>`;
  }

  function renderBugs() {
    const q = bugSearch.value.trim().toLowerCase();
    const fk = bugKhuSel.value;
    const fo = bugOwnerSel.value;
    const list = DATA.bugs.filter((b) => {
      if (activePrio !== "ALL" && b.priority !== activePrio) return false;
      if (fk !== "ALL" && b.khu !== fk) return false;
      if (fo !== "ALL" && b.owner !== fo) return false;
      if (q) {
        const hay = `${b.ma} ${b.jira} ${b.uc} ${b.khu} ${b.owner} ${b.tom_tat} ${b.man.join(" ")} ${b.ca.join(" ")}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
    bugCount.textContent = `Hiển thị ${list.length} / ${DATA.bugs.length} Bug (bấm từng dòng để xem chi tiết tái hiện)`;
    bugBody.innerHTML = list.map((b) => {
      const isOpen = expandedBug === b.ma;
      const imgSrc = DATA.bug_images[b.ma];
      const imgBlock = imgSrc
        ? `<div style="text-align:center"><div class="phone-bezel" style="display:inline-block;cursor:zoom-in" onclick="event.stopPropagation();openLightbox('${imgSrc.src}', '${esc(b.ma + ': ' + imgSrc.caption)}')"><img src="${imgSrc.src}" alt="${esc(b.ma)}" style="max-height:300px"/></div><div style="font-size:11.5px;color:var(--muted);margin-top:6px">Bấm ảnh để phóng to</div></div>`
        : "";
      const expandRow = isOpen ? `
        <tr class="bug-expand"><td colspan="7">
          <div class="bug-expand-box">
            <div>
              <h4>Bước tái hiện</h4>
              <ol>${b.buoc_tai_hien.map((s) => `<li>${esc(s)}</li>`).join("")}</ol>
              <h4>Kết quả thực tế</h4><p>${esc(b.thuc_te)}</p>
              <h4>Kết quả mong đợi (SRS)</h4><p>${esc(b.mong_doi)}</p>
              <h4>Ảnh hưởng</h4><p>${esc(b.anh_huong)}</p>
              ${b.nguyen_nhan ? `<h4>Nguyên nhân nghi ngờ (đọc mã nguồn SUT)</h4><p>${esc(b.nguyen_nhan)}</p>` : ""}
              ${b.ghi_chu ? `<h4>Ghi chú</h4><p>${esc(b.ghi_chu)}</p>` : ""}
              <p style="font-size:12px;color:var(--muted)"><strong>Màn hình:</strong> ${esc(b.man.join(", "))} · <strong>Test case Fail:</strong> ${esc(b.ca.length ? b.ca.join(", ") : "Phát hiện khi chạy (ca: [])")}</p>
            </div>
            ${imgBlock}
          </div>
        </td></tr>` : "";
      return `
        <tr class="bug-row" data-ma="${esc(b.ma)}">
          <td style="white-space:nowrap"><strong>${esc(b.ma)}</strong><br><a href="${esc(b.jira_url)}" target="_blank" rel="noopener" onclick="event.stopPropagation()">${esc(b.jira)}</a></td>
          <td>${prioBadge(b.priority)}</td>
          <td><span class="badge b-khu">${esc(b.khu)}</span></td>
          <td style="white-space:nowrap"><code>${esc(b.uc)}</code></td>
          <td style="white-space:nowrap">${esc(b.owner)}</td>
          <td class="num">${b.ca.length}</td>
          <td>${esc(b.tom_tat)} ${b.has_curated_img ? '<span class="badge b-low" style="margin-left:4px">Có ảnh</span>' : ""}</td>
        </tr>${expandRow}`;
    }).join("");
    bugBody.querySelectorAll(".bug-row").forEach((tr) => {
      tr.addEventListener("click", () => {
        const ma = tr.dataset.ma;
        expandedBug = expandedBug === ma ? null : ma;
        renderBugs();
      });
    });
  }

  document.querySelectorAll("[data-prio]").forEach((btn) => {
    btn.addEventListener("click", () => {
      activePrio = btn.dataset.prio;
      document.querySelectorAll("[data-prio]").forEach((x) => x.classList.toggle("active", x === btn));
      renderBugs();
    });
  });
  bugSearch.addEventListener("input", renderBugs);
  bugKhuSel.addEventListener("change", renderBugs);
  bugOwnerSel.addEventListener("change", renderBugs);
  renderBugs();

  // Cho phép nút trên Hero nhảy thẳng tới bộ lọc High
  const btnHigh = document.getElementById("jump-high-bugs");
  if (btnHigh) {
    btnHigh.addEventListener("click", () => {
      const highPill = document.querySelector('[data-prio="High"]');
      if (highPill) highPill.click();
    });
  }

  // 5. Interactive 26-UC Traceability Table
  const ucBody = document.getElementById("uc-tbody");
  const ucKhu = document.getElementById("uc-khu");
  const ucBugOnly = document.getElementById("uc-bug-only");
  function renderUcs() {
    const fk = ucKhu.value;
    const onlyBug = ucBugOnly.checked;
    const list = DATA.ucs.filter((u) => {
      if (fk !== "ALL" && u.khu !== fk) return false;
      if (onlyBug && u.bugs.length === 0) return false;
      return true;
    });
    ucBody.innerHTML = list.map((u) => {
      const pPct = (u.Pass * 100 / u.total).toFixed(1);
      const fPct = (u.Fail * 100 / u.total).toFixed(1);
      const nPct = (u["Not Executed"] * 100 / u.total).toFixed(1);
      const bugsHtml = u.bugs.length
        ? u.bugs.map((m) => `<span class="badge b-low" style="margin:1px 2px">${esc(m)}</span>`).join("")
        : '<span style="color:var(--muted)">Không có</span>';
      return `<tr>
        <td style="white-space:nowrap"><code>${esc(u.uc)}</code></td>
        <td style="white-space:nowrap"><a href="${esc(u.story_url)}" target="_blank" rel="noopener">${esc(u.story)}</a></td>
        <td><span class="badge b-khu">${esc(u.khu)}</span></td>
        <td>${esc(u.name)}</td>
        <td class="num"><strong>${u.total}</strong></td>
        <td class="num" style="color:var(--primary);font-weight:700">${u.Pass}</td>
        <td class="num" style="color:${u.Fail ? 'var(--red)' : 'var(--muted)'};font-weight:700">${u.Fail}</td>
        <td class="num">${u["Not Executed"]}</td>
        <td><div class="mini-bar" title="Pass ${pPct}%, Fail ${fPct}%, NE ${nPct}%"><span style="width:${pPct}%;background:#1f634b"></span><span style="width:${fPct}%;background:#c83e37"></span><span style="width:${nPct}%;background:#b4c1ba"></span></div></td>
        <td>${bugsHtml}</td>
      </tr>`;
    }).join("");
  }
  ucKhu.addEventListener("change", renderUcs);
  ucBugOnly.addEventListener("change", renderUcs);
  renderUcs();

  // 6. Accordion Q&A bảo vệ
  document.querySelectorAll(".qa-q").forEach((btn) => {
    btn.addEventListener("click", () => {
      btn.parentElement.classList.toggle("open");
    });
  });

  // 7. Highlight mục đang xem trên thanh bên
  const navLinks = Array.from(document.querySelectorAll(".sidebar nav a"));
  const sections = navLinks.map((a) => document.querySelector(a.getAttribute("href"))).filter(Boolean);
  const obs = new IntersectionObserver((entries) => {
    entries.forEach((en) => {
      if (en.isIntersecting) {
        navLinks.forEach((a) => a.classList.toggle("active", a.getAttribute("href") === "#" + en.target.id));
      }
    });
  }, { rootMargin: "-20% 0px -70% 0px" });
  sections.forEach((s) => obs.observe(s));
})();
"""
