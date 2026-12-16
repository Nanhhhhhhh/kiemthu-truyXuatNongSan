#!/usr/bin/env python3
"""Sinh báo cáo HTML độc lập nâng cấp giao diện `BAO_CAO_KIEM_THU.html`.

Đồng bộ hoàn toàn bảng màu Agritech & QA với bộ slide PowerPoint, tích hợp vòng đo SVG,
sơ đồ quy trình 7 bước bấm chọn, thẻ thành viên trực quan, battlecards quyết định,
khung điện thoại thật cho ảnh emulator và khung trình duyệt macOS cho Jira/Zephyr.

Chạy: python3 automation/bao_cao_html.py
"""
from __future__ import annotations

import base64
import html
import json
import math
import mimetypes
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "automation"))

from du_lieu_trinh_bay import (  # noqa: E402
    CURATED_BUG_IMAGES,
    CYCLE_KEY,
    JIRA_PLACEHOLDERS,
    KHU_ORDER,
    KHU_SHORT,
    OWNERS,
    PLAN_KEY,
    ProjectSummary,
    collect_data,
    find_jira_screenshot,
    fmt_hrs,
    fmt_min,
    fmt_num,
    resolve_bug_image,
)
from html_noi_dung import (  # noqa: E402
    API_JS_HELPERS,
    AUTOMATION_SCRIPTS,
    DECISIONS,
    DEFENSE_QA,
    PIPELINE_STEPS,
    REAL_TRAPS,
)
from html_template import HTML_CSS, HTML_JS  # noqa: E402

OUT_HTML = ROOT / "BAO_CAO_KIEM_THU.html"


def to_data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def e(val: object) -> str:
    return html.escape(str(val), quote=True)


def gauge_svg(pct: float, color: str, label: str) -> str:
    r = 26
    circ = 2 * math.pi * r
    dash = circ * max(0.0, min(1.0, pct / 100.0))
    return (
        f'<svg class="gauge-ring" viewBox="0 0 68 68">'
        f'<circle cx="34" cy="34" r="{r}" fill="none" stroke="#dde7e1" stroke-width="7"/>'
        f'<circle cx="34" cy="34" r="{r}" fill="none" stroke="{color}" stroke-width="7" '
        f'stroke-linecap="round" stroke-dasharray="{dash:.1f} {circ:.1f}" transform="rotate(-90 34 34)"/>'
        f'<text x="34" y="38" text-anchor="middle" font-size="12.5" font-weight="800" fill="#142e25">{e(label)}</text>'
        f"</svg>"
    )


def build_payload(d: ProjectSummary) -> dict[str, object]:
    bug_images: dict[str, dict[str, str]] = {}
    for bug_id in CURATED_BUG_IMAGES:
        img_path, caption = resolve_bug_image(bug_id)
        bug_images[bug_id] = {"src": to_data_uri(img_path), "caption": caption}

    khu_chart = [
        {"khu": k, "Pass": d.by_khu[k]["Pass"], "Fail": d.by_khu[k]["Fail"], "ne": d.by_khu[k]["Not Executed"], "total": d.by_khu[k]["total"]}
        for k in KHU_ORDER
    ]
    effort_chart = [
        {
            "owner": ow,
            "est_run": round(d.by_owner[ow]["est_run_ms"] / 60_000, 1),
            "act": round(d.by_owner[ow]["act_ms"] / 60_000, 1),
            "run_n": d.by_owner[ow]["run_n"],
        }
        for ow in OWNERS
    ]
    date_chart = [{"day": day, "Pass": p, "Fail": f} for day, p, f in d.by_date]
    bug_khu_chart = [
        {"khu": k, **d.bugs_by_khu[k]}
        for k in sorted(KHU_ORDER, key=lambda x: d.bugs_by_khu[x]["total"], reverse=True)
    ]

    return {
        "pipeline": PIPELINE_STEPS,
        "khu_chart": khu_chart,
        "effort_chart": effort_chart,
        "date_chart": date_chart,
        "bug_khu_chart": bug_khu_chart,
        "bugs": d.bug_rows,
        "ucs": d.uc_rows,
        "bug_images": bug_images,
    }


def render_html(d: ProjectSummary) -> str:
    payload = build_payload(d)
    payload_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    n_run = d.n_pass + d.n_fail
    speedup = d.est_run_ms / d.act_ms
    w_pass = d.n_pass * 100.0 / d.n_tc
    w_fail = d.n_fail * 100.0 / d.n_tc
    w_ne = d.n_ne * 100.0 / d.n_tc

    # Battlecards quyết định "Tại sao chọn X thay vì Y"
    decisions_html = "".join(
        f"""<div class="decision-card">
          <div class="decision-top">
            <div class="decision-area">{e(dec['area'])}</div>
            <div class="decision-pills">
              <span class="d-pick">✓ {e(dec['choice'])}</span>
              <span class="d-rej">✕ {e(dec['rejected'])}</span>
            </div>
          </div>
          <div class="decision-body">{e(dec['why'])}</div>
          <div class="decision-trade"><strong>Đánh đổi &amp; cách xử lý:</strong> {e(dec['tradeoff'])}</div>
        </div>"""
        for dec in DECISIONS
    )

    # 4 thẻ thành viên trực quan + bảng chi tiết
    member_meta = {
        "Bá Bách": ("BB", "CK-XT", "Công khai & Xác thực", "#1f634b"),
        "Đoàn Huy": ("ĐH", "NH + SX", "Nông hộ & Quản lý SX", "#2e8b67"),
        "Hoàng Nam": ("HN", "QL", "Nhật ký, Lô & Tem", "#d98a1c"),
        "Nam Anh": ("NA", "QT-NT + CHUNG", "Quản trị, Nền tảng & Chung", "#142e25"),
    }
    member_cards_html = ""
    owner_rows_html = ""
    for ow in OWNERS:
        s = d.by_owner[ow]
        b = d.bugs_by_owner[ow]
        init, comp, desc, av_col = member_meta[ow]
        rn = s["Pass"] + s["Fail"]
        pr_val = s["Pass"] * 100.0 / rn if rn else 0.0
        pr = fmt_num(pr_val)
        p_pct = s["Pass"] * 100.0 / s["total"]
        f_pct = s["Fail"] * 100.0 / s["total"]
        n_pct = s["Not Executed"] * 100.0 / s["total"]
        member_cards_html += f"""
        <div class="member-card">
          <div class="member-top">
            <div class="avatar" style="background:{av_col}">{e(init)}</div>
            <div>
              <div style="font-weight:800;color:var(--title);font-size:15.5px">{e(ow)}</div>
              <span class="badge b-khu">{e(comp)}</span>
            </div>
          </div>
          <div style="font-size:12.5px;color:var(--muted)">{e(desc)}</div>
          <div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:10px">
            <strong style="font-size:24px;color:var(--title)">{s['total']} <span style="font-size:12px;font-weight:600;color:var(--muted)">TC</span></strong>
            <span class="badge b-low">{pr}% Pass</span>
          </div>
          <div class="m-bar"><span style="width:{p_pct:.1f}%;background:#1f634b"></span><span style="width:{f_pct:.1f}%;background:#c83e37"></span><span style="width:{n_pct:.1f}%;background:#b4c1ba"></span></div>
          <div style="font-size:11.5px;color:var(--muted);margin-bottom:10px">{s['Pass']} Pass · {s['Fail']} Fail · {s['Not Executed']} NE</div>
          <div style="display:flex;gap:6px;flex-wrap:wrap">
            <span class="badge b-high">{b['High']} High</span>
            <span class="badge b-med">{b['Medium']} Med</span>
            <span class="badge b-low">{b['Low']} Low</span>
          </div>
        </div>"""
        owner_rows_html += (
            f"<tr><td><strong>{e(ow)}</strong></td><td>{e(comp)} ({e(desc)})</td>"
            f"<td class='num'>{s['total']}</td><td class='num'>{s['Pass']}</td>"
            f"<td class='num'>{s['Fail']}</td><td class='num'>{s['Not Executed']}</td>"
            f"<td class='num'><strong>{pr}%</strong></td>"
            f"<td class='num'>{fmt_min(s['est_all_ms'])}</td>"
            f"<td class='num'>{fmt_min(s['est_run_ms'])}</td>"
            f"<td class='num'><strong>{fmt_min(s['act_ms'])}</strong></td>"
            f"<td><strong>{b['total']}</strong> ({b['High']}H / {b['Medium']}M / {b['Low']}L)</td></tr>"
        )

    khu_rows_html = ""
    for k in KHU_ORDER:
        s = d.by_khu[k]
        b = d.bugs_by_khu[k]
        khu_rows_html += (
            f"<tr><td><span class='badge b-khu'>{e(k)}</span></td><td>{e(KHU_SHORT[k])}</td>"
            f"<td class='num'><strong>{s['total']}</strong></td>"
            f"<td class='num'>{s['tu-dong']}</td><td class='num'>{s['tay']}</td><td class='num'>{s['khong-chay']}</td>"
            f"<td class='num' style='color:var(--primary);font-weight:700'>{s['Pass']}</td>"
            f"<td class='num' style='color:var(--red);font-weight:700'>{s['Fail']}</td>"
            f"<td class='num'>{s['Not Executed']}</td>"
            f"<td><strong>{b['total']}</strong> ({b['High']}H / {b['Medium']}M / {b['Low']}L)</td></tr>"
        )

    # Thư viện ảnh bằng chứng đặt trong khung điện thoại thật
    bug_map = {b["ma"]: b for b in d.bug_rows}
    gallery_ids = ["BUG-01", "BUG-14", "BUG-17", "BUG-30", "BUG-48", "BUG-20", "BUG-50"]
    gallery_html = ""
    for bid in gallery_ids:
        b = bug_map[bid]
        img_info = payload["bug_images"][bid]  # type: ignore[index]
        p_cls = "b-high" if b["priority"] == "High" else "b-med"
        gallery_html += f"""
        <div class="ev-card">
          <div class="ev-stage" onclick="openLightbox('{img_info['src']}', '{e(bid + ' (' + str(b['jira']) + '): ' + img_info['caption'])}')">
            <div class="phone-bezel"><img src="{img_info['src']}" alt="{e(bid)}" loading="lazy"/></div>
          </div>
          <div class="ev-body">
            <div><span class="badge {p_cls}">{e(bid)} · {e(b['priority'])}</span> <a href="{e(b['jira_url'])}" target="_blank" rel="noopener" style="font-size:12.5px;margin-left:6px;font-weight:700">{e(b['jira'])}</a></div>
            <h4>{e(b['tom_tat'])}</h4>
            <p><strong>Bằng chứng:</strong> {e(img_info['caption'])}.</p>
          </div>
        </div>"""

    # 3 khung cửa sổ trình duyệt macOS cho Jira / Zephyr
    jira_slots_html = ""
    for slot_key in ("dashboard", "zephyr_cycle", "jira_bug"):
        meta = JIRA_PLACEHOLDERS[slot_key]
        shot = find_jira_screenshot(slot_key)
        short_url = meta["url"].replace("https://", "")
        if shot is not None:
            uri = to_data_uri(shot)
            body_html = f"""<img src="{uri}" alt="{e(meta['title'])}" onclick="openLightbox('{uri}', '{e(meta['title'])}')"/>
                            <div style="margin-top:8px;font-size:13px;font-weight:700;color:var(--title)">{e(meta['title'])}</div>"""
        else:
            body_html = f"""<div style="margin-bottom:8px"><span class="badge b-med">CHỜ ẢNH CHỤP JIRA / ZEPHYR</span></div>
                            <div style="font-size:15.5px;font-weight:800;color:var(--title);margin-bottom:6px">{e(meta['title'])}</div>
                            <p style="font-size:12.5px;color:var(--muted);margin:0 0 12px">{e(meta['hint'])}</p>
                            <div><a class="badge b-low" href="{e(meta['url'])}" target="_blank" rel="noopener">Mở trang gốc để chụp ảnh</a></div>"""
        jira_slots_html += f"""
        <div class="browser-card">
          <div class="browser-top">
            <span class="b-dot" style="background:#c83e37"></span>
            <span class="b-dot" style="background:#d98a1c"></span>
            <span class="b-dot" style="background:#2e8b67"></span>
            <span class="b-url">{e(short_url)}</span>
          </div>
          <div class="browser-body">{body_html}</div>
        </div>"""

    type_pills = "".join(f'<span class="badge b-khu" style="margin:3px">{e(t)}: {n}</span>' for t, n in d.by_type)
    api_rows = "".join(f"<tr><td><code>{e(v)}</code></td><td>{e(desc)}</td><td><code>{e(clean)}</code></td></tr>" for v, desc, clean in API_JS_HELPERS)
    script_rows = "".join(f"<tr><td><code>{e(s)}</code></td><td>{e(desc)}</td><td><strong>{e(res)}</strong></td></tr>" for s, desc, res in AUTOMATION_SCRIPTS)
    traps_html = "".join(
        f"<div class='trap-card'><h4>{e(t['title'])}</h4><p><strong>Sự cố:</strong> {e(t['symptom'])}</p><p style='color:var(--primary)'><strong>Cách xử lý:</strong> {e(t['fix'])}</p></div>"
        for t in REAL_TRAPS
    )
    kc_rows = "".join(
        f"<tr><td style='white-space:nowrap'><code>{e(r['ma'])}</code></td><td style='white-space:nowrap'><code>{e(r['uc'])}</code></td><td><span class='badge b-khu'>{e(r['khu'])}</span></td><td>{e(r['reason'])}</td></tr>"
        for r in d.khong_chay_rows
    )
    qa_html = "".join(
        f"""<div class="qa-item{' open' if idx < 2 else ''}">
          <button class="qa-q" type="button"><span><span class="badge b-low" style="margin-right:8px">{e(item['cat'])}</span>{e(item['q'])}</span><span>+</span></button>
          <div class="qa-a">{e(item['a'])}</div>
        </div>"""
        for idx, item in enumerate(DEFENSE_QA)
    )

    khu_opts = "".join(f'<option value="{e(k)}">{e(k)} ({e(KHU_SHORT[k])})</option>' for k in KHU_ORDER)
    owner_opts = "".join(f'<option value="{e(ow)}">{e(ow)}</option>' for ow in OWNERS)

    links_rows = [
        ("Dashboard thống kê TXNS (13 gadget, layout BA)", str(d.dash["url"])),
        (f"Project Jira {d.project_key} (6 Component, 26 Story, {d.n_bugs} Bug)", f"{d.site}/jira/software/c/projects/{d.project_key}/summary"),
        (f"Zephyr Test Plan {PLAN_KEY}", f"{d.site}/projects/{d.project_key}?selectedItem=com.atlassian.plugins.atlassian-connect-plugin:com.kanoah.test-manager__main-project-page#!/testPlan/{PLAN_KEY}"),
        (f"Zephyr Test Cycle {CYCLE_KEY} ({d.n_tc} execution)", f"{d.site}/projects/{d.project_key}?selectedItem=com.atlassian.plugins.atlassian-connect-plugin:com.kanoah.test-manager__main-project-page#!/testCycle/{CYCLE_KEY}"),
    ]
    for fname, fid in d.dash["filters"].items():  # type: ignore[union-attr]
        links_rows.append((f"Bộ lọc {fname} (filter {fid})", f"{d.site}/issues/?filter={fid}"))
    links_html = "".join(
        f"<tr><td><strong>{e(label)}</strong></td><td><a href='{e(url)}' target='_blank' rel='noopener'>{e(url)}</a></td></tr>"
        for label, url in links_rows
    )

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Báo cáo Kiểm thử Chi tiết – App Mobile truyXuatNongSan (Vòng 1)</title>
  <style>{HTML_CSS}</style>
</head>
<body>
<div class="layout">
  <aside class="sidebar">
    <div class="brand">truyXuatNongSan QA</div>
    <div class="brand-sub">Báo cáo giải trình toàn bộ dự án (Vòng 1)</div>
    <div class="verdict-pill">CHƯA ĐẠT (NO-GO) · 5 BUG HIGH</div>
    <nav>
      <div class="nav-group">Tổng quan</div>
      <a href="#tong-quan">1. Executive Summary</a>
      <a href="#quy-trinh">2. Làm như nào (7 bước)</a>
      <a href="#quyet-dinh">3. Tại sao chọn ({len(DECISIONS)} quyết định)</a>
      <div class="nav-group">Kỹ thuật &amp; Dữ liệu</div>
      <a href="#tu-dong-hoa">4. Kiến trúc tự động hóa</a>
      <a href="#ket-qua">5. Biểu đồ, Nhóm &amp; Effort</a>
      <a href="#truy-vet">6. Ma trận truy vết 26 UC</a>
      <div class="nav-group">Bằng chứng &amp; Lỗi</div>
      <a href="#bang-chung">7. Ảnh điện thoại &amp; Jira</a>
      <a href="#danh-muc-bug">8. Tra cứu toàn bộ 56 Bug</a>
      <a href="#not-executed">9. Phạm vi 130 ca Not Executed</a>
      <div class="nav-group">Tổng kết</div>
      <a href="#bai-hoc">10. Điểm mở, Bài học &amp; Vòng 2</a>
      <a href="#qa-bao-ve">11. Hỏi đáp bảo vệ (Q&amp;A)</a>
    </nav>
    <div class="side-meta">
      <div><strong>SUT commit:</strong> <code>{e(d.sut_commit)}</code> (chỉ đọc)</div>
      <div><strong>Jira Project:</strong> <code>{e(d.project_key)}</code></div>
      <div><strong>Thành viên:</strong> Bá Bách, Đoàn Huy, Hoàng Nam, Nam Anh</div>
      <div><strong>Cập nhật:</strong> 15/12/2026</div>
    </div>
  </aside>

  <main class="main">
    <header class="hero">
      <svg class="hero-art" viewBox="0 0 220 180" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="140" cy="70" r="62" stroke="#d7efe3" stroke-width="1.5"/>
        <circle cx="140" cy="70" r="42" stroke="#f6c873" stroke-width="1.5" stroke-dasharray="5 6"/>
        <g fill="#d7efe3">
          <rect x="122" y="52" width="10" height="10" rx="2"/><rect x="136" y="52" width="10" height="10" rx="2"/><rect x="150" y="52" width="10" height="10" rx="2"/>
          <rect x="122" y="66" width="10" height="10" rx="2"/><rect x="150" y="66" width="10" height="10" rx="2"/>
          <rect x="122" y="80" width="10" height="10" rx="2"/><rect x="136" y="80" width="10" height="10" rx="2"/><rect x="150" y="80" width="10" height="10" rx="2"/>
        </g>
        <path d="M40 165 C100 120 155 110 215 15" stroke="#8fe0bc" stroke-width="2"/>
      </svg>
      <div class="hero-tag">Báo cáo giải trình chi tiết · Môn Kiểm thử phần mềm · Dự án {e(d.project_key)}</div>
      <h1>Kiểm thử App Mobile truyXuatNongSan (Vòng 1)</h1>
      <p>Tài liệu độc lập giải thích trọn vẹn quy trình 7 bước, cơ sở lựa chọn công cụ và kiến trúc, bằng chứng ảnh chụp Android 11 thật, cùng bộ tra cứu tương tác 56 Bug và 26 Story yêu cầu SRS.</p>
      <div class="hero-badges">
        <span class="hbadge danger">CHƯA ĐẠT (No-Go) · {d.bugs_high} Bug High</span>
        <span class="hbadge">{d.n_tc} Test Case (100% phủ SRS)</span>
        <span class="hbadge">{n_run} ca tự động Maestro ({fmt_num(d.pass_rate_run)}% Pass)</span>
        <span class="hbadge gold">Nhanh gấp {fmt_num(speedup)}x khi chạy lặp</span>
      </div>
      <div class="hero-actions">
        <a id="jump-high-bugs" class="cta-btn" href="#danh-muc-bug">Xem ngay 5 Bug High</a>
        <a class="cta-btn ghost" href="#bang-chung">Ảnh bằng chứng điện thoại</a>
        <a class="cta-btn ghost" href="#qa-bao-ve">{len(DEFENSE_QA)} câu Q&amp;A bảo vệ</a>
      </div>
    </header>

    <section id="tong-quan" class="section">
      <div class="sec-head">
        <h2>1. Tóm tắt điều hành (Executive Summary)</h2>
        <span class="sec-sub">Dữ liệu trích tự động khớp 100% với BAO_CAO_KIEM_THU.md, Slide 25 trang và Dashboard 10034</span>
      </div>
      <div class="gauge-grid">
        <div class="gauge-card">
          {gauge_svg(100.0, "#1f634b", "100%")}
          <div class="gauge-info"><div class="g-val">{d.n_tc} TC</div><div class="g-title">Phủ trọn yêu cầu SRS</div><div class="g-note">25 UC · 380 mục · 78 màn · 65 câu mở</div></div>
        </div>
        <div class="gauge-card">
          {gauge_svg(d.pass_rate_run, "#2e8b67", f"{fmt_num(d.pass_rate_run)}%")}
          <div class="gauge-info"><div class="g-val">{d.n_pass} / {n_run}</div><div class="g-title">Tỷ lệ Pass bộ tự động</div><div class="g-note">100% bộ Maestro ({n_run} ca) đã chạy</div></div>
        </div>
        <div class="gauge-card danger">
          {gauge_svg(d.bugs_high * 100.0 / d.n_bugs, "#c83e37", f"{d.bugs_high}H")}
          <div class="gauge-info"><div class="g-val">{d.n_bugs} Bug</div><div class="g-title">Ghi nhận trên Jira</div><div class="g-note">{d.bugs_high} High · {d.bugs_medium} Med · {d.bugs_low} Low</div></div>
        </div>
        <div class="gauge-card gold">
          {gauge_svg(min(100.0, 100.0 * (1 - 1 / speedup)), "#d98a1c", f"{fmt_num(speedup)}x")}
          <div class="gauge-info"><div class="g-val">{fmt_min(d.act_ms)}p</div><div class="g-title">Giờ chạy máy Maestro</div><div class="g-note">So với {fmt_min(d.est_run_ms)}p ước lượng thủ công</div></div>
        </div>
      </div>
      <div class="progress-strip">
        <div class="ps-seg ps-pass" style="width:{w_pass:.2f}%">Pass: {d.n_pass} ({fmt_num(w_pass)}%)</div>
        <div class="ps-seg ps-fail" style="width:{w_fail:.2f}%">Fail: {d.n_fail} ({fmt_num(w_fail)}%)</div>
        <div class="ps-seg ps-ne" style="width:{w_ne:.2f}%">Not Executed: {d.n_ne} ({fmt_num(w_ne)}%)</div>
      </div>
      <div class="callout danger">
        <strong>Đánh giá sẵn sàng phát hành: CHƯA ĐẠT (No-Go).</strong> Dù 72,8% ca đã chạy đạt Pass, ứng dụng còn <strong>5 Bug mức High</strong> chặn trực tiếp phát hành: <code>BUG-01</code> (khách mở app bị kẹt màn Đăng nhập), <code>BUG-14</code> (báo "Tem chính hãng" trước khi kiểm chữ ký), <code>BUG-17</code> (lỗi React Native <code>&lt;Text&gt;</code> làm mất toàn bộ cảnh báo cách ly), <code>BUG-30</code> (HTTP 500 <code>IllegalStateException</code> khi mở hồ sơ đơn vị đã xử lý) và <code>BUG-48</code> (cho phép kích hoạt tem QR dù lô gắn thửa đang bị cảnh báo cách ly).
      </div>
      <h3 style="margin:18px 0 8px;font-size:15.5px;color:var(--title)">Liên kết đối chứng trực tiếp trên Jira Cloud và Zephyr Scale</h3>
      <div class="table-wrap"><table><thead><tr><th>Hạng mục nộp bài</th><th>Đường dẫn trực tiếp</th></tr></thead><tbody>{links_html}</tbody></table></div>
    </section>

    <section id="quy-trinh" class="section">
      <div class="sec-head">
        <h2>2. Nhóm đã thực hiện như nào: Quy trình 7 bước khép kín</h2>
        <span class="sec-sub">Bấm vào từng vòng tròn trên sơ đồ bên dưới để xem đầu vào, cách làm và lệnh kiểm chứng</span>
      </div>
      <div id="pipe-svg-wrap" class="pipe-svg-wrap"></div>
      <div id="pipe-detail" class="pipe-detail"></div>
      <h3 style="margin:20px 0 8px;font-size:15.5px;color:var(--title)">Danh mục công cụ tự động hóa và đối chiếu (tái lập 100%)</h3>
      <div class="table-wrap"><table><thead><tr><th>Script</th><th>Chức năng chính</th><th>Kết quả kiểm chứng</th></tr></thead><tbody>{script_rows}</tbody></table></div>
    </section>

    <section id="quyet-dinh" class="section">
      <div class="sec-head">
        <h2>3. Tại sao thực hiện như vậy: {len(DECISIONS)} quyết định kiến trúc và quản trị</h2>
        <span class="sec-sub">Mỗi thẻ đối chiếu rõ phương án đã chọn (✓), phương án loại bỏ (✕), bằng chứng và đánh đổi</span>
      </div>
      <div class="grid-2">{decisions_html}</div>
    </section>

    <section id="tu-dong-hoa" class="section">
      <div class="sec-head">
        <h2>4. Kiến trúc tự động hóa Maestro và cơ chế chống flakiness</h2>
        <span class="sec-sub">Giải thích cách chạy ổn định 261 flow trên một Android 11 emulator duy nhất</span>
      </div>
      <div class="grid-3">
        <div class="trap-card">
          <h4>1. Bất biến phiên sạch</h4>
          <p>Mọi flow mở đầu bằng <code>_chung/dang-xuat-sach.yaml</code> (dừng app, đóng menu dev Expo Go, đăng xuất phiên trong SecureStore) và khai <code>onFlowComplete</code> dọn lại dữ liệu dùng chung dù flow đỏ.</p>
        </div>
        <div class="trap-card">
          <h4>2. Lint thước đo tự động</h4>
          <p>Trước khi chạy, <code>chay_ca.py</code> kiểm tra mọi chuỗi <code>assertVisible</code>: từng khúc tĩnh phải có nguyên văn trong <code>mong_doi</code> hoặc <code>du_lieu</code> của test case, loại bỏ nguy cơ viết flow kiểm sai yêu cầu.</p>
        </div>
        <div class="trap-card">
          <h4>3. Tự chạy lại &amp; Phân loại bằng mắt</h4>
          <p>Ca đỏ tự chạy lại 1 lần để loại nhiễu nhất thời. Ca Pass xóa logcat giữ ảnh PNG; ca Fail giữ đủ ảnh PNG và logcat để thành viên xem mắt rồi mới gắn mã <code>BUG-nn</code>.</p>
        </div>
      </div>
      <h3 style="margin:20px 0 8px;font-size:15.5px;color:var(--title)">10 thao tác dựng tiền điều kiện nhanh qua <code>flows/_chung/api.js</code></h3>
      <p style="margin:0 0 10px;font-size:13.5px;color:var(--muted)">Chỉ dùng cho tiền điều kiện và dọn dữ liệu, tuyệt đối không thay thế bước cần chứng minh trên giao diện app.</p>
      <div class="table-wrap"><table><thead><tr><th>Tham số <code>VIEC</code></th><th>Tác vụ dựng trạng thái</th><th>Cơ chế hoàn nguyên</th></tr></thead><tbody>{api_rows}</tbody></table></div>
    </section>

    <section id="ket-qua" class="section">
      <div class="sec-head">
        <h2>5. Biểu đồ kết quả, phân công 4 thành viên và hiệu quả Effort</h2>
        <span class="sec-sub">Mô phỏng đầy đủ các chỉ số cốt lõi của Dashboard Jira 10034 (di chuột vào cột để xem chi tiết)</span>
      </div>
      <div class="grid-4" style="margin-bottom:20px">{member_cards_html}</div>
      <div class="grid-2" style="margin-bottom:18px">
        <div class="chart-box">
          <div class="chart-title">A. Kết quả thực thi theo 6 Component (391 Test Case)</div>
          <div id="chart-khu"></div>
          <div class="chart-cap">Xanh: Pass · Đỏ: Fail · Xám: Not Executed. Khu QL có 28/77 ca Fail (Pass 63,6%).</div>
        </div>
        <div class="chart-box">
          <div class="chart-title">B. Effort 261 ca tự động: Ước lượng vs Thực tế Maestro (phút)</div>
          <div id="chart-effort"></div>
          <div class="chart-cap">Vàng: Ước lượng thủ công ({fmt_min(d.est_run_ms)} phút) · Xanh: Thực tế máy chạy ({fmt_min(d.act_ms)} phút, nhanh gấp {fmt_num(speedup)}x).</div>
        </div>
        <div class="chart-box">
          <div class="chart-title">C. Tiến độ hoàn thành 261 ca tự động theo ngày (08 đến 13/12)</div>
          <div id="chart-timeline"></div>
          <div class="chart-cap">Tương ứng gadget <code>overtime-completed</code> trên Dashboard 10034 (loại nhiễu 130 ca Not Executed).</div>
        </div>
        <div class="chart-box">
          <div class="chart-title">D. Phân bổ 56 Bug theo Component × Mức độ (H / M / L)</div>
          <div id="chart-bugs-khu"></div>
          <div class="chart-cap">Đỏ: High (5) · Vàng: Medium (9) · Xanh: Low (42). QL và CK-XT chiếm 38/56 Bug (67,9%).</div>
        </div>
      </div>

      <div style="margin-bottom:16px"><strong>Phân bổ 10 loại kiểm thử (391 ca):</strong> {type_pills}</div>

      <h3 style="margin:18px 0 8px;font-size:15.5px;color:var(--title)">5.1. Bảng số liệu chi tiết theo 4 thành viên</h3>
      <div class="table-wrap"><table>
        <thead><tr><th>Thành viên</th><th>Khu phụ trách</th><th class="num">Tổng TC</th><th class="num">Pass</th><th class="num">Fail</th><th class="num">NE</th><th class="num">Pass (chạy)</th><th class="num">Ước lượng 391 (p)</th><th class="num">Ước lượng 261 (p)</th><th class="num">Thực tế máy (p)</th><th>Bug phụ trách</th></tr></thead>
        <tbody>{owner_rows_html}</tbody>
      </table></div>

      <h3 style="margin:18px 0 8px;font-size:15.5px;color:var(--title)">5.2. Tổng hợp theo 6 khu vực chức năng (Component)</h3>
      <div class="table-wrap"><table>
        <thead><tr><th>Component</th><th>Tên khu vực</th><th class="num">Tổng</th><th class="num">Tự động</th><th class="num">Tay</th><th class="num">Không chạy</th><th class="num">Pass</th><th class="num">Fail</th><th class="num">NE</th><th>Bug (H/M/L)</th></tr></thead>
        <tbody>{khu_rows_html}</tbody>
      </table></div>
      <div class="callout"><strong>Lưu ý minh bạch về Effort &amp; Tài khoản chạy:</strong> Quy ước ước lượng thủ công là <code>tay</code> High 10 phút, Normal 6, Low 4; <code>tu-dong</code> 3 phút; <code>khong-chay</code> 0 phút (tổng {fmt_min(d.est_all_ms)} phút = {fmt_hrs(d.est_all_ms)} giờ). Thời gian thực tế {fmt_min(d.act_ms)} phút ({fmt_hrs(d.act_ms)} giờ) chỉ đo thời gian chạy máy của 261 ca, chưa tính công viết flow và soát ảnh. Trường <code>executedById</code> trên Zephyr được gán đúng theo thành viên phụ trách khu vực.</div>
    </section>

    <section id="truy-vet" class="section">
      <div class="sec-head">
        <h2>6. Ma trận truy vết yêu cầu (25 UC + CHUNG)</h2>
        <span class="sec-sub">Ánh xạ 26 Story trên Jira (TXNS-1..26) tới 391 Test Case và 56 Bug</span>
      </div>
      <div class="filter-bar">
        <select id="uc-khu"><option value="ALL">Tất cả 6 Component</option>{khu_opts}</select>
        <label style="font-size:13.5px;display:flex;align-items:center;gap:6px;cursor:pointer"><input type="checkbox" id="uc-bug-only"/> Chỉ hiện UC có phát hiện Bug</label>
      </div>
      <div class="table-wrap"><table>
        <thead><tr><th>UC</th><th>Story</th><th>Khu</th><th>Tên Use Case</th><th class="num">Tổng</th><th class="num">Pass</th><th class="num">Fail</th><th class="num">NE</th><th>Tỷ lệ</th><th>Bug phát hiện</th></tr></thead>
        <tbody id="uc-tbody"></tbody>
      </table></div>
    </section>

    <section id="bang-chung" class="section">
      <div class="sec-head">
        <h2>7. Thư viện ảnh điện thoại thật (Android 11) &amp; Ảnh chụp Jira/Zephyr</h2>
        <span class="sec-sub">Bấm trực tiếp vào bất kỳ màn hình nào để phóng to kiểm tra chi tiết lỗi</span>
      </div>
      <h3 style="margin:6px 0 12px;font-size:15.5px;color:var(--title)">7.1. Ảnh chụp từ emulator cho 5 Bug High và 2 Bug Medium tiêu biểu</h3>
      <div class="ev-gallery">{gallery_html}</div>

      <h3 style="margin:24px 0 10px;font-size:15.5px;color:var(--title)">7.2. Cửa sổ minh họa Jira Cloud và Zephyr Scale</h3>
      <p style="margin:0 0 12px;font-size:13.5px;color:var(--muted)">Khi bạn lưu ảnh chụp màn hình vào thư mục <code>presentation/jira_screenshots/</code> (<code>01_dashboard.png</code>, <code>02_zephyr_cycle.png</code>, <code>03_jira_bug.png</code>) và chạy lại <code>python3 automation/bao_cao_html.py</code>, ảnh sẽ tự động nhúng vào 3 cửa sổ bên dưới.</p>
      <div class="grid-3">{jira_slots_html}</div>
    </section>

    <section id="danh-muc-bug" class="section">
      <div class="sec-head">
        <h2>8. Tra cứu tương tác toàn bộ {d.n_bugs} Bug (TXNS-27 đến TXNS-82)</h2>
        <span class="sec-sub" id="bug-count"></span>
      </div>
      <div class="filter-bar">
        <input id="bug-search" type="search" placeholder="Tìm theo mã BUG-nn, TXNS-nn, UC, màn hình, từ khóa..."/>
        <button class="pill-btn active" type="button" data-prio="ALL">Tất cả ({d.n_bugs})</button>
        <button class="pill-btn" type="button" data-prio="High">High ({d.bugs_high})</button>
        <button class="pill-btn" type="button" data-prio="Medium">Medium ({d.bugs_medium})</button>
        <button class="pill-btn" type="button" data-prio="Low">Low ({d.bugs_low})</button>
        <select id="bug-khu"><option value="ALL">Mọi khu</option>{khu_opts}</select>
        <select id="bug-owner"><option value="ALL">Mọi thành viên</option>{owner_opts}</select>
      </div>
      <div class="table-wrap"><table>
        <thead><tr><th>Mã / Jira</th><th>Mức độ</th><th>Khu</th><th>UC</th><th>Owner</th><th class="num">Ca Fail</th><th>Tóm tắt lỗi</th></tr></thead>
        <tbody id="bug-tbody"></tbody>
      </table></div>
    </section>

    <section id="not-executed" class="section">
      <div class="sec-head">
        <h2>9. Phạm vi chưa thực thi ({d.n_ne} ca Not Executed) và lý do minh bạch</h2>
        <span class="sec-sub">Gồm {d.n_tay} ca chạy tay tạm bỏ qua trong Vòng 1 và {d.n_khong_chay} ca không chạy được</span>
      </div>
      <div class="callout" style="margin-top:0;margin-bottom:16px">
        <strong>108 ca chạy tay (<code>tay</code>):</strong> CK-XT (24), SX (23), QL (22), NH (18), QT-NT (14), CHUNG (7). Các ca này cần camera thật quét tem QR in, Google Maps API key, định vị GPS giả lập, mạng chập chờn hoặc thiết bị iOS thật; đã ghi rõ trạng thái <code>Not Executed</code> trên Cycle <code>TXNS-R1</code> để chuyển sang đợt chạy tay bổ sung.
      </div>
      <h3 style="margin:12px 0 8px;font-size:15.5px;color:var(--title)">Chi tiết {d.n_khong_chay} ca không chạy được (<code>khong-chay</code>)</h3>
      <div class="table-wrap"><table>
        <thead><tr><th>Mã ca</th><th>UC</th><th>Khu</th><th>Lý do ghi trên Cycle TXNS-R1</th></tr></thead>
        <tbody>{kc_rows}</tbody>
      </table></div>
    </section>

    <section id="bai-hoc" class="section">
      <div class="sec-head">
        <h2>10. Điểm mở cần chốt, Bài học thực chiến và Lộ trình Vòng 2</h2>
        <span class="sec-sub">Tổng hợp các bẫy kỹ thuật thật đã gặp và khuyến nghị tiếp theo</span>
      </div>
      <div class="callout warn" style="margin-top:0;margin-bottom:18px">
        <strong>2 điểm mở chờ đội phát triển chốt và 1 lỗi tài liệu SUT:</strong>
        <ol style="margin:6px 0 0;padding-left:20px">
          <li><strong>Mã số thuế 10 vs 13 chữ số (<code>BUG-06</code>, TXNS-32):</strong> App nhận 10 hoặc 13 số, SRS <code>UC_NT_04 BR02</code> chỉ cho 10 số. Giữ mức Low chờ hai đội chốt.</li>
          <li><strong>Định dạng ngày <code>dd/mm</code> vs <code>dd/MM/yyyy</code>:</strong> App in <code>dd/MM/yyyy</code> khớp <code>BR-C13</code>, mẫu câu <code>UC_NK_02 MF02</code> ghi <code>dd/mm</code>. Chưa mở Bug, chờ xác nhận quy ước ưu tiên.</li>
          <li><strong>Lỗi đếm trong <code>doi-chieu-srs.md</code> (phát hiện tự động):</strong> Bảng tóm tắt khu SX ghi 3 "Chỉ xem" và 7 "Bỏ", thực tế bảng chi tiết có 2 "Chỉ xem" (dòng 192, 196) và 8 "Bỏ" (dòng 193).</li>
        </ol>
      </div>
      <h3 style="margin:14px 0 10px;font-size:15.5px;color:var(--title)">6 bẫy thực tế đã gặp và cách khắc phục</h3>
      <div class="grid-2">{traps_html}</div>
      <h3 style="margin:20px 0 10px;font-size:15.5px;color:var(--title)">Lộ trình khuyến nghị cho Vòng 2</h3>
      <div class="grid-3">
        <div class="trap-card"><h4>Ưu tiên 1: Khắc phục 5 Bug High</h4><p>Sửa dứt điểm <code>BUG-01</code>, <code>BUG-14</code>, <code>BUG-17</code>, <code>BUG-30</code>, <code>BUG-48</code>, xử lý tiếp 9 Bug Medium và chốt 2 điểm mở với đội phát triển.</p></div>
        <div class="trap-card"><h4>Ưu tiên 2: Thực thi 108 ca tay</h4><p>Chạy trên máy thật Android/iOS có camera quét tem in thật, cấu hình Google Maps API key, thử ngoại tuyến và cỡ chữ lớn theo phân công 4 thành viên.</p></div>
        <div class="trap-card"><h4>Ưu tiên 3: Retest tự động Vòng 2</h4><p>Chạy lại toàn bộ 261 flow Maestro (~3 giờ máy), tạo Cycle <code>TXNS-R2</code>, cập nhật Dashboard 10034 và đánh giá lại tiêu chí Go/No-Go.</p></div>
      </div>
    </section>

    <section id="qa-bao-ve" class="section">
      <div class="sec-head">
        <h2>11. Bộ câu hỏi phản biện thường gặp khi bảo vệ (Q&amp;A)</h2>
        <span class="sec-sub">{len(DEFENSE_QA)} câu hỏi trọng tâm kèm câu trả lời có dẫn chứng số liệu và tệp nguồn</span>
      </div>
      {qa_html}
    </section>
  </main>
</div>

<div id="lightbox" class="lightbox" role="dialog" aria-modal="true">
  <img id="lightbox-img" src="" alt="Ảnh phóng to"/>
  <div id="lightbox-cap" class="lightbox-cap"></div>
</div>

<script id="report-data" type="application/json">{payload_json}</script>
<script>{HTML_JS}</script>
</body>
</html>
"""


def main() -> None:
    data = collect_data()
    out = render_html(data)
    OUT_HTML.write_text(out, encoding="utf-8")
    print(f"Đã sinh báo cáo HTML độc lập tại {OUT_HTML} ({OUT_HTML.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
