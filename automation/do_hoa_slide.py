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
    # 1. Nền Dark Hero cho Bìa (Slide 01) và Kết (Slide 20)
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


def _build_infographics(pass_n: int, fail_n: int, ne_n: int, total_tc: int) -> None:
    """Sinh đồ họa vòng đo KPI (Slide 03) và phễu rút gọn Set Cover (Slide 06)."""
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

    # Phễu trực quan 1.043 -> 391 (Slide 06)
    svg_funnel = f"""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 360" font-family="Arial, sans-serif">
      <!-- Bước 1: Tập gốc 1.043 -->
      <rect x="10" y="24" width="290" height="240" rx="18" fill="#142E25"/>
      <text x="155" y="70" text-anchor="middle" font-size="13" font-weight="700" fill="#C8E1D3">01 · THIẾT KẾ GỐC (6 KHU)</text>
      <text x="155" y="142" text-anchor="middle" font-size="60" font-weight="800" fill="#FFFFFF">1.043</text>
      <text x="155" y="176" text-anchor="middle" font-size="15" font-weight="700" fill="#C8E1D3">Test Case ban đầu</text>
      <text x="155" y="216" text-anchor="middle" font-size="13" fill="#9FC5B3">Trích từ SRS + Chống bịa 100%</text>
      <text x="155" y="236" text-anchor="middle" font-size="13" fill="#9FC5B3">25 UC · 78 màn · 65 câu hỏi mở</text>

      <!-- Mũi tên phễu 1 -> 2 -->
      <polygon points="308,118 352,144 308,170" fill="#D98A1C"/>

      <!-- Bước 2: Bộ lọc Set Cover -->
      <rect x="362" y="42" width="350" height="204" rx="18" fill="#FEF7EC" stroke="#D98A1C" stroke-width="2.5"/>
      <text x="537" y="82" text-anchor="middle" font-size="13" font-weight="700" fill="#C47A1B">02 · THUẬT TOÁN SET COVER (rut_gon.py)</text>
      <text x="537" y="122" text-anchor="middle" font-size="17" font-weight="800" fill="#20382F">Gộp 23 ca "Bỏ" theo từng UC</text>
      <text x="537" y="156" text-anchor="middle" font-size="14.5" fill="#29342F">Chọn tham lam ca phủ nhiều đích nhất</text>
      <text x="537" y="184" text-anchor="middle" font-size="14.5" fill="#29342F">Ưu tiên High &gt; Normal &gt; Low và Tự động</text>
      <text x="537" y="214" text-anchor="middle" font-size="13.5" font-weight="700" fill="#1F634B">Ép giữ Security + Permission + Network</text>

      <!-- Nhánh dự phòng xuống dưới -->
      <line x1="537" y1="248" x2="537" y2="286" stroke="#9AA8A0" stroke-width="2.5" stroke-dasharray="5 5"/>
      <rect x="387" y="288" width="300" height="54" rx="12" fill="#FFFFFF" stroke="#B5C0BA" stroke-width="1.8"/>
      <text x="537" y="313" text-anchor="middle" font-size="14" font-weight="800" fill="#58635D">656 ca bảo lưu tại _du-phong/</text>
      <text x="537" y="332" text-anchor="middle" font-size="12" fill="#747C76">Không xóa · Sẵn sàng dùng lại cho đợt sau</text>

      <!-- Mũi tên phễu 2 -> 3 -->
      <polygon points="722,118 766,144 722,170" fill="#1F634B"/>

      <!-- Bước 3: Tập tối ưu 391 -->
      <rect x="776" y="24" width="374" height="240" rx="18" fill="#1F634B"/>
      <text x="963" y="70" text-anchor="middle" font-size="13" font-weight="700" fill="#D7EFE3">03 · TẬP VÒNG 1 TỐI ƯU (0 LỖ HỔNG)</text>
      <text x="963" y="142" text-anchor="middle" font-size="60" font-weight="800" fill="#FFFFFF">{total_tc}</text>
      <text x="963" y="176" text-anchor="middle" font-size="16" font-weight="700" fill="#D7EFE3">Test Case · Phủ 100% mục SRS</text>
      <rect x="812" y="198" width="302" height="44" rx="10" fill="#142E25"/>
      <text x="963" y="225" text-anchor="middle" font-size="13.5" font-weight="700" fill="#F6C873">Giảm 62,5% khối lượng · 380/380 mục</text>
    </svg>"""
    _render_svg_png(svg_funnel, ASSET_DIR / "funnel_set_cover.png", 1160, 360, transparent=True)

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
        <text x="22" y="88" font-size="13" fill="#D7EFE3">1.043 rút còn 391 (Set Cover)</text>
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
        <text x="22" y="112" font-size="13.5" fill="#D7EFE3">Đồng bộ MD · 20 Slide PPTX · Báo cáo HTML</text>
        <rect x="20" y="130" width="234" height="24" rx="12" fill="#10251E"/>
        <text x="32" y="146" font-size="11.5" font-weight="700" fill="#8FE0BC">✓ jira_dash &amp; kiem_slide · 0 lệch</text>
      </g>
    </svg>"""
    _render_svg_png(svg_pipe, ASSET_DIR / "pipeline_7_steps.png", 1200, 420, transparent=True)


def ensure_assets(pass_n: int, fail_n: int, ne_n: int, total_tc: int) -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    _build_backgrounds()
    _build_icons()
    _build_infographics(pass_n, fail_n, ne_n, total_tc)


if __name__ == "__main__":
    ensure_assets(190, 71, 130, 391)
    print("Đã sinh tài nguyên đồ họa:", len(list(ASSET_DIR.glob("*.png"))), "tệp PNG")
