#!/usr/bin/env python3
"""Sinh bộ tài nguyên đồ họa sắc nét (nền agritech, icon vector, sơ đồ SVG) cho bộ slide.

Dùng Pillow (gradient mượt không vỡ dải) kết hợp Google Chrome headless (render SVG chuẩn 2x Retina)
để mọi biểu tượng và đồ họa đều trong suốt, sắc nét và tái tạo hoàn toàn tự động.
"""
from __future__ import annotations

import math
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSET_DIR = ROOT / "presentation/assets"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# Bảng icon SVG nét mảnh sắc nét (viewBox 0 0 24 24) kèm màu nền huy hiệu tròn
ICON_SPECS: dict[str, tuple[str, str, str]] = {
    "shield_red": ("#C83E37", "#FFFFFF", '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>'),
    "check_green": ("#1F634B", "#FFFFFF", '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>'),
    "bug_red": ("#C83E37", "#FFFFFF", '<rect x="8" y="6" width="8" height="14" rx="4"/><path d="M19 10h-3M8 10H5M19 14h-3M8 14H5M18 18l-2-2M6 18l2-2M9 6V4M15 6V4"/>'),
    "clock_gold": ("#D98A1C", "#FFFFFF", '<circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15.5 14"/>'),
    "layers_green": ("#1F634B", "#FFFFFF", '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 12 12 17 22 12"/><polyline points="2 17 12 22 22 17"/>'),
    "phone_green": ("#1F634B", "#FFFFFF", '<rect x="6" y="2" width="12" height="20" rx="2"/><line x1="12" y1="18" x2="12.01" y2="18"/>'),
    "target_green": ("#1F634B", "#FFFFFF", '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>'),
    "zap_gold": ("#D98A1C", "#FFFFFF", '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>'),
    "filter_green": ("#1F634B", "#FFFFFF", '<polygon points="22 3 2 3 10 12.5 10 19 14 21 14 12.5 22 3"/>'),
    "terminal_green": ("#142E25", "#C8E1D3", '<polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/>'),
    "award_gold": ("#D98A1C", "#FFFFFF", '<circle cx="12" cy="8" r="6"/><path d="M8.5 13.5L7 22l5-3 5 3-1.5-8.5"/>'),
    "alert_amber": ("#D98A1C", "#FFFFFF", '<path d="M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>'),
    "users_green": ("#1F634B", "#FFFFFF", '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>'),
    "database_green": ("#1F634B", "#FFFFFF", '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.66 3.58 3 8 3s8-1.34 8-3V5"/><path d="M4 12c0 1.66 3.58 3 8 3s8-1.34 8-3"/>'),
    "lock_green": ("#1F634B", "#FFFFFF", '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>'),
    "rocket_gold": ("#D98A1C", "#FFFFFF", '<path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="M12 15l-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/>'),
}


def _render_svg_png(svg_markup: str, out_png: Path, width: int, height: int, *, transparent: bool = True) -> None:
    """Render SVG thành PNG 2x Retina bằng Chrome headless."""
    bg_css = "transparent" if transparent else "#142E25"
    html_doc = (
        "<!doctype html><html><head><meta charset='utf-8'><style>"
        f"html,body{{margin:0;padding:0;width:{width}px;height:{height}px;overflow:hidden;background:{bg_css};}}"
        "svg{display:block;width:100%;height:100%;}"
        "</style></head><body>"
        f"{svg_markup}</body></html>"
    )
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tf:
        tf.write(html_doc)
        tmp_html = Path(tf.name)
    try:
        cmd = [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=2",
            f"--window-size={width},{height}",
            f"--screenshot={out_png}",
        ]
        if transparent:
            cmd.append("--default-background-color=00000000")
        cmd.append(f"file://{tmp_html}")
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        tmp_html.unlink(missing_ok=True)


def _png_to_jpg(png_path: Path, jpg_path: Path, quality: int = 92) -> None:
    with Image.open(png_path) as im:
        im.convert("RGB").save(jpg_path, "JPEG", quality=quality, optimize=True)
    png_path.unlink(missing_ok=True)


def _build_backgrounds() -> None:
    """Sinh các nền gradient xanh rừng sâu kèm họa tiết lưới QR và đường cong lá tinh tế."""
    # 1. Nền Dark Hero cho Bìa (Slide 01) và Kết (Slide 25)
    svg_hero = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1333 750">
      <defs>
        <linearGradient id="g1" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#0E231C"/>
          <stop offset="55%" stop-color="#17382D"/>
          <stop offset="100%" stop-color="#1F4D3C"/>
        </linearGradient>
        <radialGradient id="glow1" cx="82%" cy="22%" r="48%">
          <stop offset="0%" stop-color="#3CA37A" stop-opacity="0.28"/>
          <stop offset="100%" stop-color="#3CA37A" stop-opacity="0"/>
        </radialGradient>
        <radialGradient id="glow2" cx="14%" cy="88%" r="42%">
          <stop offset="0%" stop-color="#D98A1C" stop-opacity="0.16"/>
          <stop offset="100%" stop-color="#D98A1C" stop-opacity="0"/>
        </radialGradient>
      </defs>
      <rect width="1333" height="750" fill="url(#g1)"/>
      <rect width="1333" height="750" fill="url(#glow1)"/>
      <rect width="1333" height="750" fill="url(#glow2)"/>
      <!-- Đường cong lá nông sản tinh tế phía phải -->
      <path d="M980,-40 C1180,140 1240,420 1050,790" fill="none" stroke="#8BD3B5" stroke-opacity="0.12" stroke-width="2"/>
      <path d="M1040,-40 C1250,180 1290,460 1120,790" fill="none" stroke="#8BD3B5" stroke-opacity="0.08" stroke-width="1.5"/>
      <circle cx="1140" cy="150" r="190" fill="none" stroke="#C8E1D3" stroke-opacity="0.08" stroke-width="1.5"/>
      <circle cx="1140" cy="150" r="125" fill="none" stroke="#D98A1C" stroke-opacity="0.14" stroke-width="1.5" stroke-dasharray="6 8"/>
      <!-- Lưới họa tiết chấm mã QR truy xuất góc phải trên -->
      <g fill="#C8E1D3" fill-opacity="0.11">
        <rect x="1150" y="62" width="14" height="14" rx="2"/><rect x="1172" y="62" width="14" height="14" rx="2"/><rect x="1194" y="62" width="14" height="14" rx="2"/>
        <rect x="1150" y="84" width="14" height="14" rx="2"/><rect x="1194" y="84" width="14" height="14" rx="2"/>
        <rect x="1150" y="106" width="14" height="14" rx="2"/><rect x="1172" y="106" width="14" height="14" rx="2"/><rect x="1194" y="106" width="14" height="14" rx="2"/>
        <rect x="1226" y="62" width="14" height="14" rx="2"/><rect x="1248" y="84" width="14" height="14" rx="2"/><rect x="1226" y="106" width="14" height="14" rx="2"/>
        <rect x="1172" y="136" width="14" height="14" rx="2"/><rect x="1216" y="136" width="14" height="14" rx="2"/><rect x="1248" y="136" width="14" height="14" rx="2"/>
      </g>
    </svg>"""
    _render_svg_png(svg_hero, ASSET_DIR / "_bg_hero.png", 1333, 750, transparent=False)
    _png_to_jpg(ASSET_DIR / "_bg_hero.png", ASSET_DIR / "bg_dark_hero.jpg")

    # 2. Nền Dark Stage cho trình diễn ảnh điện thoại (Slide 13) và quy trình (Slide 04)
    svg_stage = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1333 750">
      <defs>
        <linearGradient id="gs" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#10251E"/>
          <stop offset="100%" stop-color="#1A3B30"/>
        </linearGradient>
        <radialGradient id="sp1" cx="26%" cy="56%" r="36%">
          <stop offset="0%" stop-color="#368E6B" stop-opacity="0.22"/>
          <stop offset="100%" stop-color="#368E6B" stop-opacity="0"/>
        </radialGradient>
        <radialGradient id="sp2" cx="74%" cy="56%" r="36%">
          <stop offset="0%" stop-color="#D98A1C" stop-opacity="0.14"/>
          <stop offset="100%" stop-color="#D98A1C" stop-opacity="0"/>
        </radialGradient>
      </defs>
      <rect width="1333" height="750" fill="url(#gs)"/>
      <rect width="1333" height="750" fill="url(#sp1)"/>
      <rect width="1333" height="750" fill="url(#sp2)"/>
      <circle cx="1220" cy="670" r="210" fill="none" stroke="#C8E1D3" stroke-opacity="0.06" stroke-width="1.5"/>
    </svg>"""
    _render_svg_png(svg_stage, ASSET_DIR / "_bg_stage.png", 1333, 750, transparent=False)
    _png_to_jpg(ASSET_DIR / "_bg_stage.png", ASSET_DIR / "bg_dark_stage.jpg")

    # 3. Cột trái đậm 34% cho Split Slides (Slides 02, 09, 19)
    svg_split = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 750">
      <defs>
        <linearGradient id="gl" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#122B22"/>
          <stop offset="100%" stop-color="#1E4B3B"/>
        </linearGradient>
        <radialGradient id="glw" cx="15%" cy="85%" r="65%">
          <stop offset="0%" stop-color="#D98A1C" stop-opacity="0.18"/>
          <stop offset="100%" stop-color="#D98A1C" stop-opacity="0"/>
        </radialGradient>
      </defs>
      <rect width="460" height="750" fill="url(#gl)"/>
      <rect width="460" height="750" fill="url(#glw)"/>
      <circle cx="420" cy="640" r="170" fill="none" stroke="#C8E1D3" stroke-opacity="0.09" stroke-width="1.5"/>
      <circle cx="420" cy="640" r="110" fill="none" stroke="#C8E1D3" stroke-opacity="0.06" stroke-width="1.5"/>
    </svg>"""
    _render_svg_png(svg_split, ASSET_DIR / "_bg_split.png", 460, 750, transparent=False)
    _png_to_jpg(ASSET_DIR / "_bg_split.png", ASSET_DIR / "bg_split_left.jpg")


def _build_icons() -> None:
    """Render một lần toàn bộ 16 icon tròn sắc nét rồi cắt bằng Pillow."""
    keys = list(ICON_SPECS.keys())
    cell = 80
    cols = 8
    rows = math.ceil(len(keys) / cols)
    w, h = cols * cell, rows * cell
    items: list[str] = []
    for idx, k in enumerate(keys):
        bg, fg, paths = ICON_SPECS[k]
        cx = (idx % cols) * cell + cell // 2
        cy = (idx // cols) * cell + cell // 2
        items.append(
            f'<circle cx="{cx}" cy="{cy}" r="32" fill="{bg}"/>'
            f'<g transform="translate({cx - 16},{cy - 16}) scale(1.333)" '
            f'fill="none" stroke="{fg}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">'
            f'{paths}</g>'
        )
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{"".join(items)}</svg>'
    sheet = ASSET_DIR / "_icon_sheet.png"
    _render_svg_png(svg, sheet, w, h, transparent=True)
    with Image.open(sheet) as im:
        scale = im.width // w
        for idx, k in enumerate(keys):
            x0 = (idx % cols) * cell * scale
            y0 = (idx // cols) * cell * scale
            im.crop((x0, y0, x0 + cell * scale, y0 + cell * scale)).save(ASSET_DIR / f"ico_{k}.png")
    sheet.unlink(missing_ok=True)


def _build_infographics(pass_n: int, fail_n: int, ne_n: int, total_tc: int, auto_n: int, tay_n: int, kc_n: int) -> None:
    """Sinh đồ họa vòng đo KPI (Slide 03) và luồng thiết kế test case (Slide 06)."""
    run_n = pass_n + fail_n
    pass_pct = pass_n * 100.0 / run_n
    r = 76
    circ = 2 * math.pi * r
    p_len = circ * (pass_n / run_n)
    f_len = circ - p_len
    pct_str = f"{pass_pct:.1f}%".replace(".", ",")

    svg_donut = f"""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 220" font-family="Arial, sans-serif">
      <circle cx="130" cy="105" r="{r}" fill="none" stroke="#E2ECE6" stroke-width="22"/>
      <circle cx="130" cy="105" r="{r}" fill="none" stroke="#1F634B" stroke-width="22"
              stroke-dasharray="{p_len:.1f} {circ:.1f}" transform="rotate(-90 130 105)"/>
      <circle cx="130" cy="105" r="{r}" fill="none" stroke="#C83E37" stroke-width="22"
              stroke-dasharray="{f_len:.1f} {circ:.1f}" stroke-dashoffset="-{p_len:.1f}" transform="rotate(-90 130 105)"/>
      <text x="130" y="99" text-anchor="middle" font-size="30" font-weight="800" fill="#142E25">{pct_str}</text>
      <text x="130" y="121" text-anchor="middle" font-size="10.2" font-weight="700" fill="#58635D">PASS / {run_n} CA CHẠY</text>
      <rect x="28" y="196" width="12" height="12" rx="3" fill="#1F634B"/>
      <text x="45" y="206" font-size="12" font-weight="700" fill="#20382F">Pass: {pass_n}</text>
      <rect x="148" y="196" width="12" height="12" rx="3" fill="#C83E37"/>
      <text x="165" y="206" font-size="12" font-weight="700" fill="#20382F">Fail: {fail_n}</text>
    </svg>"""
    _render_svg_png(svg_donut, ASSET_DIR / "kpi_donut_pass.png", 260, 220, transparent=True)

    # Luồng thiết kế test case: nguồn yêu cầu -> kiểm tự động -> bộ vòng 1 (Slide 06)
    svg_flow = f"""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 360" font-family="Arial, sans-serif">
      <rect x="10" y="24" width="330" height="300" rx="18" fill="#142E25"/>
      <text x="175" y="66" text-anchor="middle" font-size="13" font-weight="700" fill="#C8E1D3">01 · NGUỒN YÊU CẦU (SRS, COMMIT 0f65843)</text>
      <text x="175" y="124" text-anchor="middle" font-size="44" font-weight="800" fill="#FFFFFF">25 UC</text>
      <text x="175" y="170" text-anchor="middle" font-size="16" fill="#D7EFE3">380 mục MF/AF/EX</text>
      <text x="175" y="200" text-anchor="middle" font-size="16" fill="#D7EFE3">78 màn hình</text>
      <text x="175" y="230" text-anchor="middle" font-size="16" fill="#D7EFE3">65 câu hỏi mở</text>
      <text x="175" y="260" text-anchor="middle" font-size="16" fill="#D7EFE3">23 mục chung (BR-C, NFR, PQ)</text>

      <polygon points="348,148 392,174 348,200" fill="#D98A1C"/>

      <rect x="402" y="24" width="356" height="300" rx="18" fill="#FEF7EC" stroke="#D98A1C" stroke-width="2.5"/>
      <text x="580" y="66" text-anchor="middle" font-size="13" font-weight="700" fill="#C47A1B">02 · KIỂM TỰ ĐỘNG (testcase.py)</text>
      <text x="580" y="116" text-anchor="middle" font-size="17" font-weight="800" fill="#20382F">Cấu trúc, mã ca, tham chiếu</text>
      <text x="580" y="152" text-anchor="middle" font-size="15" fill="#29342F">Mỗi ca truy vết tới UC, mục SRS, màn</text>
      <text x="580" y="186" text-anchor="middle" font-size="15" fill="#29342F">Độ phủ 100% mọi đích yêu cầu</text>
      <text x="580" y="220" text-anchor="middle" font-size="15" fill="#29342F">Mỗi khu có Security, Permission, Network</text>
      <rect x="440" y="246" width="280" height="44" rx="10" fill="#142E25"/>
      <text x="580" y="274" text-anchor="middle" font-size="13.5" font-weight="700" fill="#F6C873">Chống bịa: câu mong đợi lấy nguyên văn</text>

      <polygon points="766,148 810,174 766,200" fill="#1F634B"/>

      <rect x="820" y="24" width="330" height="300" rx="18" fill="#1F634B"/>
      <text x="985" y="66" text-anchor="middle" font-size="13" font-weight="700" fill="#D7EFE3">03 · BỘ VÒNG 1 (0 LỖ HỔNG)</text>
      <text x="985" y="140" text-anchor="middle" font-size="60" font-weight="800" fill="#FFFFFF">{total_tc}</text>
      <text x="985" y="176" text-anchor="middle" font-size="16" font-weight="700" fill="#D7EFE3">Test Case · 6 khu chức năng</text>
      <text x="985" y="222" text-anchor="middle" font-size="15" fill="#D7EFE3">{auto_n} tự động (Maestro)</text>
      <text x="985" y="250" text-anchor="middle" font-size="15" fill="#D7EFE3">{tay_n} chạy tay</text>
      <text x="985" y="278" text-anchor="middle" font-size="15" fill="#D7EFE3">{kc_n} không chạy được (ghi lý do)</text>
    </svg>"""
    _render_svg_png(svg_flow, ASSET_DIR / "thiet_ke_test_case.png", 1160, 360, transparent=True)

    # Sơ đồ 7 bước kết nối dạng lộ trình cho Slide 04 trên nền tối
    svg_pipe = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 420" font-family="Arial, sans-serif">
      <defs>
        <linearGradient id="cardDark" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#1E4A3A"/>
          <stop offset="100%" stop-color="#16382C"/>
        </linearGradient>
        <linearGradient id="cardGold" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#285F4A"/>
          <stop offset="100%" stop-color="#1D4737"/>
        </linearGradient>
      </defs>
      <!-- Đường nối hàng trên 1 -> 4 -->
      <line x1="150" y1="95" x2="1050" y2="95" stroke="#4F9B7B" stroke-width="3" stroke-dasharray="6 6"/>
      <!-- Đường cong nối 4 -> 5 -->
      <path d="M1050,185 C1050,215 190,215 190,240" fill="none" stroke="#D98A1C" stroke-width="3" stroke-dasharray="6 6"/>
      <!-- Đường nối hàng dưới 5 -> 7 -->
      <line x1="190" y1="315" x2="1010" y2="315" stroke="#D98A1C" stroke-width="3"/>

      <!-- Hàng 1: 4 bước -->
      <g transform="translate(15,18)">
        <rect width="270" height="165" rx="16" fill="url(#cardDark)" stroke="#3D7B63" stroke-width="1.5"/>
        <circle cx="38" cy="40" r="20" fill="#D98A1C"/><text x="38" y="46" text-anchor="middle" font-size="15" font-weight="800" fill="#fff">01</text>
        <text x="70" y="45" font-size="16" font-weight="800" fill="#fff">Prototype công cụ</text>
        <text x="22" y="88" font-size="13" fill="#D7EFE3">Đo thật Maestro vs adb</text>
        <text x="22" y="108" font-size="13" fill="#D7EFE3">Gõ tiếng Việt xanh 2/2 lần</text>
        <rect x="20" y="126" width="166" height="24" rx="12" fill="#10251E"/>
        <text x="32" y="142" font-size="11.5" font-weight="700" fill="#8FE0BC">✓ runs/20261208</text>
      </g>
      <g transform="translate(315,18)">
        <rect width="270" height="165" rx="16" fill="url(#cardDark)" stroke="#3D7B63" stroke-width="1.5"/>
        <circle cx="38" cy="40" r="20" fill="#2E8B67"/><text x="38" y="46" text-anchor="middle" font-size="15" font-weight="800" fill="#fff">02</text>
        <text x="70" y="45" font-size="16" font-weight="800" fill="#fff">Trích yêu cầu SRS</text>
        <text x="22" y="88" font-size="13" fill="#D7EFE3">25 UC · 78 màn · 65 câu mở</text>
        <text x="22" y="108" font-size="13" fill="#D7EFE3">Đọc thẳng commit 0f65843</text>
        <rect x="20" y="126" width="186" height="24" rx="12" fill="#10251E"/>
        <text x="32" y="142" font-size="11.5" font-weight="700" fill="#8FE0BC">✓ trich_yeu_cau.py · 0 lỗi</text>
      </g>
      <g transform="translate(615,18)">
        <rect width="270" height="165" rx="16" fill="url(#cardDark)" stroke="#3D7B63" stroke-width="1.5"/>
        <circle cx="38" cy="40" r="20" fill="#2E8B67"/><text x="38" y="46" text-anchor="middle" font-size="15" font-weight="800" fill="#fff">03</text>
        <text x="70" y="45" font-size="16" font-weight="800" fill="#fff">Thiết kế Test Case</text>
        <text x="22" y="88" font-size="13" fill="#D7EFE3">__TONG_TC__ ca · phủ 100% SRS</text>
        <text x="22" y="108" font-size="13" fill="#D7EFE3">Luật chống bịa câu mong đợi</text>
        <rect x="20" y="126" width="186" height="24" rx="12" fill="#10251E"/>
        <text x="32" y="142" font-size="11.5" font-weight="700" fill="#8FE0BC">✓ testcase.py · 0 hở phủ</text>
      </g>
      <g transform="translate(915,18)">
        <rect width="270" height="165" rx="16" fill="url(#cardDark)" stroke="#3D7B63" stroke-width="1.5"/>
        <circle cx="38" cy="40" r="20" fill="#2E8B67"/><text x="38" y="46" text-anchor="middle" font-size="15" font-weight="800" fill="#fff">04</text>
        <text x="70" y="45" font-size="16" font-weight="800" fill="#fff">Jira &amp; Zephyr API</text>
        <text x="22" y="88" font-size="13" fill="#D7EFE3">TXNS · 26 Story · 6 Component</text>
        <text x="22" y="108" font-size="13" fill="#D7EFE3">Đẩy 391 ca idempotent 8 luồng</text>
        <rect x="20" y="126" width="194" height="24" rx="12" fill="#10251E"/>
        <text x="32" y="142" font-size="11.5" font-weight="700" fill="#8FE0BC">✓ zephyr_kiem.py · 0 lệch</text>
      </g>

      <!-- Hàng 2: 3 bước thực thi và đầu ra -->
      <g transform="translate(15,235)">
        <rect width="368" height="168" rx="16" fill="url(#cardDark)" stroke="#D98A1C" stroke-width="1.8"/>
        <circle cx="40" cy="42" r="20" fill="#D98A1C"/><text x="40" y="48" text-anchor="middle" font-size="15" font-weight="800" fill="#fff">05</text>
        <text x="74" y="47" font-size="17" font-weight="800" fill="#fff">Chạy tự động 261 flow Maestro</text>
        <text x="22" y="90" font-size="13.5" fill="#D7EFE3">190 Pass · 71 Fail · Tự chạy lại ca đỏ 1 lần</text>
        <text x="22" y="112" font-size="13.5" fill="#D7EFE3">Xem mắt ảnh chụp toàn bộ ca Fail</text>
        <rect x="20" y="130" width="214" height="24" rx="12" fill="#10251E"/>
        <text x="32" y="146" font-size="11.5" font-weight="700" fill="#F6C873">✓ chay_ca.py --kiem · 0 lỗi</text>
      </g>
      <g transform="translate(416,235)">
        <rect width="368" height="168" rx="16" fill="url(#cardDark)" stroke="#D98A1C" stroke-width="1.8"/>
        <circle cx="40" cy="42" r="20" fill="#D98A1C"/><text x="40" y="48" text-anchor="middle" font-size="15" font-weight="800" fill="#fff">06</text>
        <text x="74" y="47" font-size="17" font-weight="800" fill="#fff">Log 56 Bug &amp; 391 Execution</text>
        <text x="22" y="90" font-size="13.5" fill="#D7EFE3">56 Bug (TXNS-27..82) + 252 tệp (8,25 MB)</text>
        <text x="22" y="112" font-size="13.5" fill="#D7EFE3">Plan TXNS-P1 · Cycle TXNS-R1 · 71 link Bug</text>
        <rect x="20" y="130" width="242" height="24" rx="12" fill="#10251E"/>
        <text x="32" y="146" font-size="11.5" font-weight="700" fill="#F6C873">✓ jira_bugs &amp; zephyr_exec · 0 lệch</text>
      </g>
      <g transform="translate(817,235)">
        <rect width="368" height="168" rx="16" fill="url(#cardGold)" stroke="#8FE0BC" stroke-width="2"/>
        <circle cx="40" cy="42" r="20" fill="#8FE0BC"/><text x="40" y="48" text-anchor="middle" font-size="15" font-weight="800" fill="#10251E">07</text>
        <text x="74" y="47" font-size="17" font-weight="800" fill="#fff">Dashboard 13 gadget &amp; Báo cáo</text>
        <text x="22" y="90" font-size="13.5" fill="#D7EFE3">Dashboard 10034 bố cục BA (3 màu ngữ nghĩa)</text>
        <text x="22" y="112" font-size="13.5" fill="#D7EFE3">Đồng bộ MD · 25 Slide PPTX · Báo cáo HTML</text>
        <rect x="20" y="130" width="234" height="24" rx="12" fill="#10251E"/>
        <text x="32" y="146" font-size="11.5" font-weight="700" fill="#8FE0BC">✓ jira_dash &amp; kiem_slide · 0 lệch</text>
      </g>
    </svg>"""
    svg_pipe = svg_pipe.replace("__TONG_TC__", str(total_tc))
    _render_svg_png(svg_pipe, ASSET_DIR / "pipeline_7_steps.png", 1200, 420, transparent=True)


def _build_extra_diagrams(total_tc: int, auto_n: int, n_bugs: int) -> None:
    """Sinh 3 sơ đồ mở rộng cho bộ 25 slide: Bản đồ SUT (Slide 03), Kiến trúc cô lập (Slide 11), Truy vết (Slide 23)."""
    # 1. Bản đồ hệ thống truyXuatNongSan: 4 vai trò x 6 khu x 78 màn (Slide 03, nền trắng)
    svg_sut = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 370" font-family="Arial, sans-serif">
      <!-- Dải tiêu đề dòng chảy nghiệp vụ phía trên -->
      <rect x="10" y="6" width="1180" height="44" rx="22" fill="#E4EEE8" stroke="#CFDCD4" stroke-width="1.5"/>
      <text x="155" y="33" text-anchor="middle" font-size="13" font-weight="700" fill="#1F634B">1. CANH TÁC &amp; NHẬT KÝ</text>
      <polygon points="300,22 316,28 300,34" fill="#D98A1C"/>
      <text x="475" y="33" text-anchor="middle" font-size="13" font-weight="700" fill="#1F634B">2. THU HOẠCH, LÔ &amp; TEM QR</text>
      <polygon points="635,22 651,28 635,34" fill="#D98A1C"/>
      <text x="805" y="33" text-anchor="middle" font-size="13" font-weight="700" fill="#1F634B">3. QUÉT TEM &amp; CHỐNG GIẢ</text>
      <polygon points="948,22 964,28 948,34" fill="#D98A1C"/>
      <text x="1078" y="33" text-anchor="middle" font-size="13" font-weight="700" fill="#142E25">4. QUẢN TRỊ &amp; BẢO MẬT</text>

      <!-- Thẻ 1: Nông hộ (NH) -->
      <g transform="translate(10,68)">
        <rect width="278" height="292" rx="16" fill="#EEF4F0" stroke="#CFDCD4" stroke-width="1.8"/>
        <rect width="278" height="62" rx="16" fill="#2E8B67"/>
        <rect y="44" width="278" height="18" fill="#2E8B67"/>
        <text x="20" y="29" font-size="11" font-weight="700" fill="#FEF7EC">VAI TRÒ 01 · NH</text>
        <text x="20" y="51" font-size="17" font-weight="800" fill="#FFFFFF">Nông hộ</text>
        <rect x="20" y="78" width="112" height="26" rx="13" fill="#FFFFFF" stroke="#CFDCD4"/>
        <text x="76" y="95" text-anchor="middle" font-size="11.5" font-weight="700" fill="#142E25">8 màn hình</text>
        <rect x="142" y="78" width="116" height="26" rx="13" fill="#142E25"/>
        <text x="200" y="95" text-anchor="middle" font-size="11.5" font-weight="700" fill="#F6C873">34 Test Case</text>
        <text x="20" y="136" font-size="13.5" font-weight="700" fill="#142E25">Luồng chính kiểm thử:</text>
        <text x="20" y="164" font-size="13" fill="#25322D">• Danh sách thửa được giao</text>
        <text x="20" y="190" font-size="13" fill="#25322D">• Ghi nhật ký phun, tưới, bón phân</text>
        <text x="20" y="216" font-size="13" fill="#25322D">• Cảnh báo cách ly thuốc BVTV</text>
        <text x="20" y="242" font-size="13" fill="#25322D">• Báo HTX kiểm tra sai ngày phun</text>
        <rect x="20" y="258" width="238" height="22" rx="8" fill="#FDF1F0"/>
        <text x="139" y="273" text-anchor="middle" font-size="11" font-weight="700" fill="#C83E37">1 Bug High: BUG-17 (cảnh báo)</text>
      </g>

      <!-- Thẻ 2: Quản lý HTX (SX + QL) -->
      <g transform="translate(310,68)">
        <rect width="278" height="292" rx="16" fill="#EEF4F0" stroke="#D98A1C" stroke-width="2"/>
        <rect width="278" height="62" rx="16" fill="#D98A1C"/>
        <rect y="44" width="278" height="18" fill="#D98A1C"/>
        <text x="20" y="29" font-size="11" font-weight="700" fill="#FEF7EC">VAI TRÒ 02 · SX + QL</text>
        <text x="20" y="51" font-size="17" font-weight="800" fill="#FFFFFF">Quản lý sản xuất &amp; HTX</text>
        <rect x="20" y="78" width="118" height="26" rx="13" fill="#FFFFFF" stroke="#CFDCD4"/>
        <text x="79" y="95" text-anchor="middle" font-size="11.5" font-weight="700" fill="#142E25">39 màn (19+20)</text>
        <rect x="148" y="78" width="110" height="26" rx="13" fill="#142E25"/>
        <text x="203" y="95" text-anchor="middle" font-size="11.5" font-weight="700" fill="#F6C873">169 Test Case</text>
        <text x="20" y="136" font-size="13.5" font-weight="700" fill="#142E25">Luồng chính kiểm thử:</text>
        <text x="20" y="164" font-size="13" fill="#25322D">• Vùng trồng, thửa, vụ, vật tư, SP</text>
        <text x="20" y="190" font-size="13" fill="#25322D">• Tổng quan, điều chỉnh &amp; nhập hộ</text>
        <text x="20" y="216" font-size="13" fill="#25322D">• Tạo/tách/đóng gói lô, mã SSCC</text>
        <text x="20" y="242" font-size="13" fill="#25322D">• Kích hoạt, thu hồi tem &amp; cảnh báo</text>
        <rect x="20" y="258" width="238" height="22" rx="8" fill="#FDF1F0"/>
        <text x="139" y="273" text-anchor="middle" font-size="11" font-weight="700" fill="#C83E37">1 Bug High: BUG-48 · 28 Bug SX+QL</text>
      </g>

      <!-- Thẻ 3: Khách tiêu dùng (CK-XT) -->
      <g transform="translate(610,68)">
        <rect width="278" height="292" rx="16" fill="#EEF4F0" stroke="#CFDCD4" stroke-width="1.8"/>
        <rect width="278" height="62" rx="16" fill="#1F634B"/>
        <rect y="44" width="278" height="18" fill="#1F634B"/>
        <text x="20" y="29" font-size="11" font-weight="700" fill="#F6C873">VAI TRÒ 03 · CK-XT</text>
        <text x="20" y="51" font-size="17" font-weight="800" fill="#FFFFFF">Khách tiêu dùng</text>
        <rect x="20" y="78" width="112" height="26" rx="13" fill="#FFFFFF" stroke="#CFDCD4"/>
        <text x="76" y="95" text-anchor="middle" font-size="11.5" font-weight="700" fill="#142E25">16 màn hình</text>
        <rect x="142" y="78" width="116" height="26" rx="13" fill="#142E25"/>
        <text x="200" y="95" text-anchor="middle" font-size="11.5" font-weight="700" fill="#F6C873">97 Test Case</text>
        <text x="20" y="136" font-size="13.5" font-weight="700" fill="#142E25">Luồng chính kiểm thử:</text>
        <text x="20" y="164" font-size="13" fill="#25322D">• Quét QR &amp; nhập mã dưới tem</text>
        <text x="20" y="190" font-size="13" fill="#25322D">• Hồ sơ hành trình &amp; kiểm chữ ký</text>
        <text x="20" y="216" font-size="13" fill="#25322D">• Báo tem nghi giả &amp; bài viết</text>
        <text x="20" y="242" font-size="13" fill="#25322D">• Đăng nhập, OTP, đặt lại mật khẩu</text>
        <rect x="20" y="258" width="238" height="22" rx="8" fill="#FDF1F0"/>
        <text x="139" y="273" text-anchor="middle" font-size="11" font-weight="700" fill="#C83E37">2 Bug High: BUG-01, BUG-14</text>
      </g>

      <!-- Thẻ 4: Quản trị & Nền tảng (QT-NT + CHUNG) -->
      <g transform="translate(910,68)">
        <rect width="280" height="292" rx="16" fill="#EEF4F0" stroke="#CFDCD4" stroke-width="1.8"/>
        <rect width="280" height="62" rx="16" fill="#142E25"/>
        <rect y="44" width="280" height="18" fill="#142E25"/>
        <text x="20" y="29" font-size="11" font-weight="700" fill="#8FE0BC">VAI TRÒ 04 · QT-NT + CHUNG</text>
        <text x="20" y="51" font-size="17" font-weight="800" fill="#FFFFFF">Quản trị &amp; Phi chức năng</text>
        <rect x="20" y="78" width="122" height="26" rx="13" fill="#FFFFFF" stroke="#CFDCD4"/>
        <text x="81" y="95" text-anchor="middle" font-size="11.5" font-weight="700" fill="#142E25">15 màn + Toàn app</text>
        <rect x="150" y="78" width="110" height="26" rx="13" fill="#142E25"/>
        <text x="205" y="95" text-anchor="middle" font-size="11.5" font-weight="700" fill="#F6C873">91 Test Case</text>
        <text x="20" y="136" font-size="13.5" font-weight="700" fill="#142E25">Luồng chính kiểm thử:</text>
        <text x="20" y="164" font-size="13" fill="#25322D">• Hồ sơ đơn vị &amp; ma trận vai trò</text>
        <text x="20" y="190" font-size="13" fill="#25322D">• Duyệt đăng ký &amp; danh mục BVTV</text>
        <text x="20" y="216" font-size="13" fill="#25322D">• Tách dữ liệu đa HTX &amp; Audit log</text>
        <text x="20" y="242" font-size="13" fill="#25322D">• Mất mạng, trợ năng, khổ 320x640</text>
        <rect x="20" y="258" width="240" height="22" rx="8" fill="#FDF1F0"/>
        <text x="140" y="273" text-anchor="middle" font-size="11" font-weight="700" fill="#C83E37">1 Bug High: BUG-30 (HTTP 500)</text>
      </g>
    </svg>"""
    _render_svg_png(svg_sut, ASSET_DIR / "ban_do_sut.png", 1200, 370, transparent=True)

    # 2. Kiến trúc môi trường cô lập verify-agritrace & 10 thao tác api.js (Slide 11, nền tối)
    svg_env = f"""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 375" font-family="Arial, sans-serif">
      <defs>
        <linearGradient id="envDark" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#1E4B3B"/>
          <stop offset="100%" stop-color="#15352A"/>
        </linearGradient>
        <linearGradient id="envMid" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#275C48"/>
          <stop offset="100%" stop-color="#1A4234"/>
        </linearGradient>
      </defs>

      <!-- Lớp 1: Backend & Dữ liệu cô lập -->
      <g transform="translate(12,18)">
        <rect width="358" height="338" rx="18" fill="url(#envDark)" stroke="#4A8E74" stroke-width="1.8"/>
        <rect x="20" y="20" width="160" height="26" rx="13" fill="#10251E"/>
        <text x="100" y="37" text-anchor="middle" font-size="11.5" font-weight="700" fill="#8FE0BC">LỚP 1 · HẠ TẦNG CÔ LẬP</text>
        <text x="20" y="76" font-size="20" font-weight="800" fill="#FFFFFF">verify-agritrace (Docker)</text>
        <text x="20" y="102" font-size="12.5" fill="#C8E1D3">Tách biệt hoàn toàn server demo chung</text>

        <rect x="20" y="122" width="318" height="44" rx="10" fill="#10251E" stroke="#36705B"/>
        <text x="34" y="149" font-size="13" font-weight="700" fill="#FFFFFF">PostgreSQL + MinIO S3 (CSDL sạch/run)</text>

        <rect x="20" y="176" width="318" height="44" rx="10" fill="#10251E" stroke="#36705B"/>
        <text x="34" y="203" font-size="13" font-weight="700" fill="#FFFFFF">Spring Boot API · localhost:54000</text>

        <rect x="20" y="230" width="318" height="44" rx="10" fill="#10251E" stroke="#D98A1C"/>
        <text x="34" y="257" font-size="13" font-weight="700" fill="#F6C873">Hộp thư OTP giả &amp; PUT /dev/clock</text>

        <rect x="20" y="284" width="318" height="36" rx="10" fill="#1C4235"/>
        <text x="179" y="307" text-anchor="middle" font-size="12" font-weight="700" fill="#D7EFE3">Seed Admin@123 + demo-data.mjs (sau 08:30)</text>
      </g>

      <!-- Mũi tên 1 <-> 2 -->
      <line x1="372" y1="186" x2="416" y2="186" stroke="#F6C873" stroke-width="3"/>
      <polygon points="408,177 422,186 408,195" fill="#F6C873"/>
      <polygon points="380,177 366,186 380,195" fill="#8FE0BC"/>

      <!-- Lớp 2: Cầu nối api.js (10 thao tác) -->
      <g transform="translate(422,18)">
        <rect width="356" height="338" rx="18" fill="url(#envMid)" stroke="#D98A1C" stroke-width="2"/>
        <rect x="20" y="20" width="186" height="26" rx="13" fill="#D98A1C"/>
        <text x="113" y="37" text-anchor="middle" font-size="11.5" font-weight="800" fill="#FFFFFF">LỚP 2 · 10 THAO TÁC API.JS</text>
        <text x="20" y="76" font-size="20" font-weight="800" fill="#FFFFFF">Tiền điều kiện &amp; Dọn sạch</text>
        <text x="20" y="102" font-size="12.5" fill="#FEF7EC">Chỉ dựng dữ liệu đầu vào, không bỏ bước UI</text>

        <!-- Nhóm chỉ đọc -->
        <rect x="20" y="122" width="316" height="62" rx="10" fill="#10251E"/>
        <text x="34" y="143" font-size="11" font-weight="700" fill="#8FE0BC">CHỈ ĐỌC (KHÔNG ĐỔI TRẠNG THÁI)</text>
        <text x="34" y="169" font-size="13" fill="#FFFFFF">tem (QR ký số) · otp (đọc mã OTP mới nhất)</text>

        <!-- Nhóm đổi trạng thái + trả lại -->
        <rect x="20" y="194" width="316" height="84" rx="10" fill="#10251E"/>
        <text x="34" y="215" font-size="11" font-weight="700" fill="#F6C873">ĐỔI TRẠNG THÁI + TRẢ LẠI TRONG onFlowComplete</text>
        <text x="34" y="241" font-size="12.5" fill="#FFFFFF">dong-ho (NGAY) · cam-het-thuoc · chuyen-thua</text>
        <text x="34" y="263" font-size="12.5" fill="#D7EFE3">tam-ngung-htx-b · bat-nhac · dong-bao-htx</text>

        <rect x="20" y="288" width="316" height="32" rx="10" fill="#1C4235"/>
        <text x="178" y="309" text-anchor="middle" font-size="12" font-weight="700" fill="#F6C873">+ dat-lai / dat-mat-khau · moi (tài khoản mới)</text>
      </g>

      <!-- Mũi tên 2 <-> 3 -->
      <line x1="780" y1="186" x2="824" y2="186" stroke="#8FE0BC" stroke-width="3"/>
      <polygon points="816,177 830,186 816,195" fill="#8FE0BC"/>
      <polygon points="788,177 774,186 788,195" fill="#F6C873"/>

      <!-- Lớp 3: Android 11 Emulator + Maestro -->
      <g transform="translate(830,18)">
        <rect width="358" height="338" rx="18" fill="url(#envDark)" stroke="#8FE0BC" stroke-width="1.8"/>
        <rect x="20" y="20" width="166" height="26" rx="13" fill="#10251E"/>
        <text x="103" y="37" text-anchor="middle" font-size="11.5" font-weight="700" fill="#8FE0BC">LỚP 3 · THIẾT BỊ &amp; RUNNER</text>
        <text x="20" y="76" font-size="20" font-weight="800" fill="#FFFFFF">Android 11 &amp; Maestro</text>
        <text x="20" y="102" font-size="12.5" fill="#C8E1D3">Pixel_API_30 (320x640) · Expo Go + Metro</text>

        <rect x="20" y="122" width="318" height="44" rx="10" fill="#10251E" stroke="#36705B"/>
        <text x="34" y="149" font-size="13" font-weight="700" fill="#FFFFFF">Maestro 2.13.0 · {auto_n} flow YAML tuần tự</text>

        <rect x="20" y="176" width="318" height="44" rx="10" fill="#10251E" stroke="#36705B"/>
        <text x="34" y="203" font-size="13" font-weight="700" fill="#FFFFFF">Flow chung: dang-xuat-sach, dang-nhap-nhanh</text>

        <rect x="20" y="230" width="318" height="44" rx="10" fill="#10251E" stroke="#8FE0BC"/>
        <text x="34" y="257" font-size="13" font-weight="700" fill="#8FE0BC">Bằng chứng: ảnh PNG mọi ca + logcat ca Fail</text>

        <rect x="20" y="284" width="318" height="36" rx="10" fill="#1C4235"/>
        <text x="179" y="307" text-anchor="middle" font-size="12" font-weight="700" fill="#FFFFFF">Ghi results/vong1_execution.json (0 lỗi)</text>
      </g>
    </svg>"""
    _render_svg_png(svg_env, ASSET_DIR / "kien_truc_moi_truong.png", 1200, 375, transparent=True)

    # 3. Chuỗi truy vết hai chiều 5 mắt xích (Slide 23, nền tối)
    svg_trace = f"""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 185" font-family="Arial, sans-serif">
      <defs>
        <linearGradient id="trBox" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#215240"/>
          <stop offset="100%" stop-color="#16392C"/>
        </linearGradient>
      </defs>
      <!-- Đường nối hai chiều chạy dọc trung tâm -->
      <line x1="120" y1="92" x2="1080" y2="92" stroke="#D98A1C" stroke-width="3.5"/>

      <!-- 5 mắt xích -->
      <g transform="translate(10,16)">
        <rect width="212" height="152" rx="15" fill="url(#trBox)" stroke="#4A8E74" stroke-width="1.6"/>
        <text x="106" y="34" text-anchor="middle" font-size="11" font-weight="700" fill="#8FE0BC">01 · YÊU CẦU SRS</text>
        <text x="106" y="76" text-anchor="middle" font-size="28" font-weight="800" fill="#FFFFFF">26 Story</text>
        <text x="106" y="106" text-anchor="middle" font-size="12.5" fill="#D7EFE3">TXNS-1..26 (25 UC+CHUNG)</text>
        <text x="106" y="132" text-anchor="middle" font-size="11.5" font-weight="700" fill="#F6C873">6 Component chuẩn</text>
      </g>
      <polygon points="227,82 243,92 227,102" fill="#D98A1C"/>

      <g transform="translate(252,16)">
        <rect width="212" height="152" rx="15" fill="url(#trBox)" stroke="#4A8E74" stroke-width="1.6"/>
        <text x="106" y="34" text-anchor="middle" font-size="11" font-weight="700" fill="#8FE0BC">02 · ZEPHYR SCALE</text>
        <text x="106" y="76" text-anchor="middle" font-size="28" font-weight="800" fill="#FFFFFF">{total_tc} TC</text>
        <text x="106" y="106" text-anchor="middle" font-size="12.5" fill="#D7EFE3">100% Approved · 0 thừa</text>
        <text x="106" y="132" text-anchor="middle" font-size="11.5" font-weight="700" fill="#F6C873">Coverage tới 26 Story</text>
      </g>
      <polygon points="469,82 485,92 469,102" fill="#D98A1C"/>

      <g transform="translate(494,16)">
        <rect width="212" height="152" rx="15" fill="url(#trBox)" stroke="#D98A1C" stroke-width="2"/>
        <text x="106" y="34" text-anchor="middle" font-size="11" font-weight="700" fill="#F6C873">03 · PLAN &amp; CYCLE</text>
        <text x="106" y="76" text-anchor="middle" font-size="24" font-weight="800" fill="#FFFFFF">P1 &amp; R1</text>
        <text x="106" y="106" text-anchor="middle" font-size="12.5" fill="#D7EFE3">391 Exec · Pass/Fail từng bước</text>
        <text x="106" y="132" text-anchor="middle" font-size="11.5" font-weight="700" fill="#8FE0BC">Link 26 Story + Dash</text>
      </g>
      <polygon points="711,82 727,92 711,102" fill="#D98A1C"/>

      <g transform="translate(736,16)">
        <rect width="212" height="152" rx="15" fill="url(#trBox)" stroke="#C83E37" stroke-width="2"/>
        <text x="106" y="34" text-anchor="middle" font-size="11" font-weight="700" fill="#F6C873">04 · BUG JIRA</text>
        <text x="106" y="76" text-anchor="middle" font-size="28" font-weight="800" fill="#FFFFFF">{n_bugs} Bug</text>
        <text x="106" y="106" text-anchor="middle" font-size="12.5" fill="#D7EFE3">252 tệp (8,25 MB) · Relates</text>
        <text x="106" y="132" text-anchor="middle" font-size="11.5" font-weight="700" fill="#F6C873">71/71 Fail trỏ link ảnh</text>
      </g>
      <polygon points="953,82 969,92 953,102" fill="#D98A1C"/>

      <g transform="translate(978,16)">
        <rect width="212" height="152" rx="15" fill="url(#trBox)" stroke="#8FE0BC" stroke-width="2"/>
        <text x="106" y="34" text-anchor="middle" font-size="11" font-weight="700" fill="#8FE0BC">05 · ĐẦU RA ĐỒNG BỘ</text>
        <text x="106" y="76" text-anchor="middle" font-size="24" font-weight="800" fill="#FFFFFF">0 chỗ lệch</text>
        <text x="106" y="106" text-anchor="middle" font-size="12.5" fill="#D7EFE3">Dash 10034 · MD · HTML</text>
        <text x="106" y="132" text-anchor="middle" font-size="11.5" font-weight="700" fill="#8FE0BC">25 Slide PPTX tất định</text>
      </g>
    </svg>"""
    _render_svg_png(svg_trace, ASSET_DIR / "truy_vet_kiem_chung.png", 1200, 185, transparent=True)


def ensure_assets(
    pass_n: int,
    fail_n: int,
    ne_n: int,
    total_tc: int,
    auto_n: int,
    tay_n: int,
    kc_n: int,
    n_bugs: int = 56,
) -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    _build_backgrounds()
    _build_icons()
    _build_infographics(pass_n, fail_n, ne_n, total_tc, auto_n, tay_n, kc_n)
    _build_extra_diagrams(total_tc, auto_n, n_bugs)


if __name__ == "__main__":
    ensure_assets(190, 71, 130, 391, 261, 108, 22, 56)
    print("Đã sinh tài nguyên đồ họa:", len(list(ASSET_DIR.glob("*.png"))), "tệp PNG")
