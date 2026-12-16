#!/usr/bin/env python3
"""Thư viện thành phần đồ họa cho bộ slide PowerPoint dựng từ template MIT.

Hỗ trợ 4 kiểu nền luân phiên (Dark Hero, Split Two-Tone, Soft Sage, Pure White),
khung điện thoại giả lập, cửa sổ trình duyệt macOS cho Jira/Zephyr, biểu đồ gốc PowerPoint,
icon vector tròn và thẻ dữ liệu tương phản rõ.
"""
from __future__ import annotations

import zipfile
from pathlib import Path
from typing import Sequence

from defusedxml import minidom
from lxml import etree
from PIL import Image
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.slide import Slide
from pptx.util import Inches, Pt

from do_hoa_slide import ASSET_DIR

# Bảng màu Agritech & QA giàu tương phản (Deep Pine + Emerald + Harvest Gold + Coral Red)
FONT_MAIN = "Arial"
C_DARK_BG = RGBColor(0x14, 0x2E, 0x25)    # Deep Pine đậm
C_DARK_CARD = RGBColor(0x1C, 0x42, 0x35)  # Thẻ nổi trên nền tối
C_DARK_BDR = RGBColor(0x36, 0x70, 0x5B)   # Viền nhẹ trên nền tối
C_SAGE_BG = RGBColor(0xEE, 0xF4, 0xF0)    # Nền xanh xám dịu tạo chiều sâu cho thẻ trắng
C_TITLE = RGBColor(0x14, 0x2E, 0x25)      # Tiêu đề đậm
C_PRIMARY = RGBColor(0x1F, 0x63, 0x4B)    # Emerald chủ đạo
C_ACCENT = RGBColor(0x2E, 0x8B, 0x67)     # Xanh lá tươi
C_MINT = RGBColor(0xD7, 0xEF, 0xE3)       # Chữ phụ trên nền đậm
C_GOLD = RGBColor(0xD9, 0x8A, 0x1C)       # Vàng thu hoạch tạo điểm nhấn ấm
C_GOLD_LIGHT = RGBColor(0xF6, 0xC8, 0x73) # Vàng sáng trên nền tối
C_GOLD_BG = RGBColor(0xFE, 0xF7, 0xEC)
C_BODY = RGBColor(0x25, 0x32, 0x2D)       # Nội dung chính
C_MUTED = RGBColor(0x55, 0x63, 0x5D)      # Phụ đề / chú thích
C_FOOTER = RGBColor(0x6E, 0x7A, 0x74)
C_CARD = RGBColor(0xF7, 0xFA, 0xF8)
C_TINT = RGBColor(0xE4, 0xEE, 0xE8)
C_BORDER = RGBColor(0xCF, 0xDC, 0xD4)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_RED = RGBColor(0xC8, 0x3E, 0x37)        # Coral Red cho High / Fail / No-Go
C_RED_BG = RGBColor(0xFD, 0xF1, 0xF0)
C_GRAY_BAR = RGBColor(0xB4, 0xC1, 0xBA)
C_PHONE_BG = RGBColor(0x18, 0x22, 0x1F)
C_PHONE_RIM = RGBColor(0x46, 0x5B, 0x53)

FOOTER_TEXT = "Kiểm thử App Mobile truyXuatNongSan · Vòng 1 · SUT 0f65843 · Dự án Jira TXNS"


def clone_template_skeleton(template_path: Path, out_path: Path, template_indices: Sequence[int]) -> None:
    """Nhân bản các trang từ template MIT mã nguồn mở, chuẩn hóa font sang Arial."""
    ns_rel = "http://schemas.openxmlformats.org/package/2006/relationships"
    ns_ct = "http://schemas.openxmlformats.org/package/2006/content-types"
    ns_r = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    slide_type = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide"
    layout_type = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout"
    slide_ct = "application/vnd.openxmlformats-officedocument.presentationml.slide+xml"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(template_path, "r") as zin:
        ct_dom = minidom.parseString(zin.read("[Content_Types].xml"))
        pres_dom = minidom.parseString(zin.read("ppt/presentation.xml"))
        rels_dom = minidom.parseString(zin.read("ppt/_rels/presentation.xml.rels"))

        ct_root = ct_dom.documentElement
        for node in list(ct_root.getElementsByTagName("Override")):
            part = node.getAttribute("PartName")
            if part.startswith("/ppt/slides/slide") or part.startswith("/ppt/notesSlides/notesSlide"):
                ct_root.removeChild(node)

        rels_root = rels_dom.documentElement
        for node in list(rels_root.getElementsByTagName("Relationship")):
            if node.getAttribute("Type") == slide_type:
                rels_root.removeChild(node)

        sld_id_lst = pres_dom.getElementsByTagName("p:sldIdLst")[0]
        for child in list(sld_id_lst.childNodes):
            sld_id_lst.removeChild(child)

        new_slides: dict[str, bytes] = {}
        for dst_idx, src_idx in enumerate(template_indices, 1):
            slide_xml = zin.read(f"ppt/slides/slide{src_idx}.xml").replace(b"Microsoft YaHei", FONT_MAIN.encode("utf-8"))
            new_slides[f"ppt/slides/slide{dst_idx}.xml"] = slide_xml
            s_rels = (
                '<?xml version="1.0" encoding="utf-8"?>'
                f'<Relationships xmlns="{ns_rel}">'
                f'<Relationship Type="{layout_type}" Target="/ppt/slideLayouts/slideLayout6.xml" Id="rId1"/>'
                "</Relationships>"
            ).encode("utf-8")
            new_slides[f"ppt/slides/_rels/slide{dst_idx}.xml.rels"] = s_rels

            rid = f"rIdSlide{dst_idx}"
            ov = ct_dom.createElementNS(ns_ct, "Override")
            ov.setAttribute("PartName", f"/ppt/slides/slide{dst_idx}.xml")
            ov.setAttribute("ContentType", slide_ct)
            ct_root.appendChild(ov)

            rel = rels_dom.createElementNS(ns_rel, "Relationship")
            rel.setAttribute("Type", slide_type)
            rel.setAttribute("Target", f"/ppt/slides/slide{dst_idx}.xml")
            rel.setAttribute("Id", rid)
            rels_root.appendChild(rel)

            sid = pres_dom.createElement("p:sldId")
            sid.setAttribute("id", str(255 + dst_idx))
            sid.setAttribute("r:id", rid)
            sid.setAttribute("xmlns:r", ns_r)
            sld_id_lst.appendChild(sid)

        with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                fn = item.filename
                if fn.startswith("ppt/slides/") or fn.startswith("ppt/notesSlides/"):
                    continue
                if fn == "[Content_Types].xml":
                    zout.writestr(fn, ct_dom.toxml(encoding="utf-8"))
                elif fn == "ppt/presentation.xml":
                    zout.writestr(fn, pres_dom.toxml(encoding="utf-8"))
                elif fn == "ppt/_rels/presentation.xml.rels":
                    zout.writestr(fn, rels_dom.toxml(encoding="utf-8"))
                else:
                    data = zin.read(fn)
                    if fn.endswith(".xml"):
                        data = data.replace(b"Microsoft YaHei", FONT_MAIN.encode("utf-8"))
                    zout.writestr(fn, data)
            for fn, data in new_slides.items():
                zout.writestr(fn, data)


def clear_all_shapes(slide: Slide) -> None:
    for sh in list(slide.shapes):
        el = sh._element
        parent = el.getparent()
        if parent is not None:
            parent.remove(el)


def set_slide_bg(slide: Slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_full_bg(slide: Slide, asset_name: str) -> None:
    slide.shapes.add_picture(str(ASSET_DIR / asset_name), Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))


def add_split_left(slide: Slide, width: float = 4.55) -> None:
    set_slide_bg(slide, C_SAGE_BG)
    slide.shapes.add_picture(str(ASSET_DIR / "bg_split_left.jpg"), Inches(0), Inches(0), width=Inches(width), height=Inches(7.5))


def add_icon(slide: Slide, name: str, x: float, y: float, size: float = 0.50) -> None:
    slide.shapes.add_picture(str(ASSET_DIR / f"ico_{name}.png"), Inches(x), Inches(y), width=Inches(size), height=Inches(size))


def add_shadow(shape: object, *, blur_pt: float = 8.0, dist_pt: float = 2.5, alpha_pct: int = 12) -> None:
    """Đổ bóng mềm tự nhiên bằng OOXML effectLst (tạo chiều sâu cho thẻ trắng trên nền sage)."""
    spPr = shape._element.find(qn("p:spPr"))
    if spPr is None:
        return
    old = spPr.find(qn("a:effectLst"))
    if old is not None:
        spPr.remove(old)
    eff = etree.SubElement(spPr, qn("a:effectLst"))
    shdw = etree.SubElement(
        eff,
        qn("a:outerShdw"),
        blurRad=str(int(blur_pt * 12700)),
        dist=str(int(dist_pt * 12700)),
        dir="5400000",
        algn="ctr",
        rotWithShape="0",
    )
    clr = etree.SubElement(shdw, qn("a:srgbClr"), val="142E25")
    etree.SubElement(clr, qn("a:alpha"), val=str(alpha_pct * 1000))


def set_shape_text(
    shape: object,
    lines: str | Sequence[str],
    *,
    size: float = 14,
    bold: bool = False,
    color: RGBColor = C_BODY,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
    space_after: float = 4,
) -> None:
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    items = [lines] if isinstance(lines, str) else list(lines)
    tf.clear()
    for idx, line in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after if idx < len(items) - 1 else 0)
        run = p.add_run()
        run.text = line
        run.font.name = FONT_MAIN
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color


def add_textbox(
    slide: Slide,
    x: float,
    y: float,
    w: float,
    h: float,
    lines: str | Sequence[str],
    *,
    size: float = 14,
    bold: bool = False,
    color: RGBColor = C_BODY,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
    space_after: float = 4,
    margin: float = 0.02,
) -> object:
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    set_shape_text(box, lines, size=size, bold=bold, color=color, align=align, valign=valign, space_after=space_after)
    return box


def add_card(
    slide: Slide,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    fill: RGBColor = C_WHITE,
    border: RGBColor | None = C_BORDER,
    radius: float = 0.06,
    dashed: bool = False,
    shadow: bool = False,
) -> object:
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = radius
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if border is not None:
        sh.line.color.rgb = border
        sh.line.width = Pt(1.25 if dashed else 0.9)
        if dashed:
            sh.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    else:
        sh.line.fill.background()
    if shadow:
        add_shadow(sh)
    return sh


def add_pill(
    slide: Slide,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    *,
    fill: RGBColor = C_PRIMARY,
    color: RGBColor = C_WHITE,
    size: float = 11,
    border: RGBColor | None = None,
) -> object:
    sh = add_card(slide, x, y, w, h, fill=fill, border=border, radius=0.45)
    tf = sh.text_frame
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    set_shape_text(sh, text, size=size, bold=True, color=color, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    return sh


def add_circle_avatar(slide: Slide, x: float, y: float, size: float, text: str, fill: RGBColor) -> object:
    sh = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(size), Inches(size))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.fill.background()
    tf = sh.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    set_shape_text(sh, text, size=16, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    return sh


def add_chrome(
    slide: Slide,
    kicker: str,
    title: str,
    subtitle: str,
    page_num: int,
    *,
    dark: bool = False,
    kicker_bg: RGBColor | None = None,
    kicker_fg: RGBColor | None = None,
) -> None:
    """Tiêu đề có nhãn phần (kicker pill) + tiêu đề chính + phụ đề + chân trang đồng bộ."""
    kb = kicker_bg or (C_DARK_CARD if dark else C_TINT)
    kf = kicker_fg or (C_GOLD_LIGHT if dark else C_PRIMARY)
    kw = max(1.85, min(3.4, len(kicker) * 0.095 + 0.45))
    add_pill(slide, 0.58, 0.30, kw, 0.28, kicker.upper(), fill=kb, color=kf, size=9.5, border=C_DARK_BDR if dark else None)
    add_textbox(slide, 0.58, 0.64, 12.15, 0.52, title, size=27, bold=True, color=C_WHITE if dark else C_TITLE)
    if subtitle:
        add_textbox(slide, 0.58, 1.18, 12.15, 0.34, subtitle, size=13.5, color=C_MINT if dark else C_MUTED)
    add_footer(slide, page_num, dark=dark)


def add_footer(slide: Slide, page_num: int, *, dark: bool = False, split_left: float = 0.0) -> None:
    f_col = C_MINT if dark else C_FOOTER
    fx = split_left + 0.38 if split_left > 0 else 0.58
    fw = 11.4 - split_left if split_left > 0 else 11.1
    add_textbox(slide, fx, 7.06, fw, 0.26, FOOTER_TEXT, size=9.5, color=f_col)
    add_pill(slide, 12.22, 7.03, 0.52, 0.26, f"{page_num:02d}", fill=C_DARK_CARD if dark else C_TINT, color=C_MINT if dark else C_PRIMARY, size=9.5)


def add_takeaway_banner(
    slide: Slide,
    text: str,
    *,
    x: float = 0.58,
    y: float = 6.38,
    w: float = 12.15,
    dark: bool = False,
    alert: bool = False,
) -> None:
    if dark:
        bg, bdr, fg = C_DARK_CARD, C_DARK_BDR, C_GOLD_LIGHT
    elif alert:
        bg, bdr, fg = C_RED_BG, RGBColor(0xE6, 0xB8, 0xB5), C_RED
    else:
        bg, bdr, fg = C_TINT, C_BORDER, C_TITLE
    sh = add_card(slide, x, y, w, 0.48, fill=bg, border=bdr, radius=0.22)
    tf = sh.text_frame
    tf.margin_left = Inches(0.18)
    tf.margin_right = Inches(0.18)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    set_shape_text(sh, text, size=13, bold=True, color=fg, valign=MSO_ANCHOR.MIDDLE)


def add_phone_mockup(slide: Slide, img_path: Path, x: float, y: float, w: float, h: float) -> None:
    """Khung điện thoại hiện đại ôm sát ảnh chụp Android 11 thật (tỷ lệ 1:2)."""
    outer = add_card(slide, x, y, w, h, fill=C_PHONE_BG, border=C_PHONE_RIM, radius=0.11, shadow=True)
    outer.line.width = Pt(1.5)
    # Thanh loa mảnh trên đỉnh viền điện thoại
    sp_w = w * 0.26
    add_card(slide, x + (w - sp_w) / 2.0, y + 0.08, sp_w, 0.045, fill=C_PHONE_RIM, border=None, radius=0.5)

    pad_x, pad_top, pad_bot = 0.08, 0.19, 0.12
    box_w, box_h = w - 2 * pad_x, h - pad_top - pad_bot
    with Image.open(img_path) as im:
        iw, ih = im.size
    scale = min(box_w / iw, box_h / ih)
    pw, ph = iw * scale, ih * scale
    px = x + (w - pw) / 2.0
    py = y + pad_top + (box_h - ph) / 2.0
    slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(pw), height=Inches(ph))


def add_browser_jira_slot(
    slide: Slide,
    img_path: Path | None,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    slot_title: str,
    url: str,
    hint: str,
    schematic: str,
) -> None:
    """Cửa sổ trình duyệt macOS hiện đại: tự nạp ảnh thật nếu có, hoặc hiện wireframe mô phỏng + hướng dẫn."""
    add_card(slide, x, y, w, h, fill=C_WHITE, border=C_BORDER, radius=0.04, shadow=True)
    # Thanh tiêu đề trình duyệt
    top_h = 0.44
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + 0.01), Inches(y + 0.01), Inches(w - 0.02), Inches(top_h))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_TINT
    bar.line.fill.background()

    for idx, col in enumerate((C_RED, C_GOLD, C_ACCENT)):
        dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.16 + idx * 0.20), Inches(y + 0.16), Inches(0.12), Inches(0.12))
        dot.fill.solid()
        dot.fill.fore_color.rgb = col
        dot.line.fill.background()

    short_url = url.replace("https://", "")
    if len(short_url) > 64:
        short_url = short_url[:61] + "..."
    url_pill = add_card(slide, x + 0.90, y + 0.09, w - 1.10, 0.26, fill=C_WHITE, border=C_BORDER, radius=0.4)
    tf = url_pill.text_frame
    tf.margin_left = Inches(0.12)
    tf.margin_top = tf.margin_bottom = Inches(0)
    set_shape_text(url_pill, short_url, size=9.5, color=C_MUTED, valign=MSO_ANCHOR.MIDDLE)

    vx, vy, vw, vh = x + 0.14, y + top_h + 0.12, w - 0.28, h - top_h - 0.24
    if img_path is not None and img_path.exists():
        with Image.open(img_path) as im:
            iw, ih = im.size
        # Lấp đầy khung: ảnh cao hơn thì cắt đáy (giữ đầu trang), ảnh rộng hơn thì cắt đều hai bên.
        pic = slide.shapes.add_picture(str(img_path), Inches(vx), Inches(vy), width=Inches(vw), height=Inches(vh))
        thua = 1 - (vw / vh) / (iw / ih)
        if thua > 0:
            pic.crop_left = pic.crop_right = thua / 2
        else:
            pic.crop_bottom = 1 - (iw / ih) / (vw / vh)
        return

    # Khung wireframe mờ mô phỏng cấu trúc trang thật bên dưới thẻ hướng dẫn
    add_card(slide, vx, vy, vw, vh, fill=C_CARD, border=C_PRIMARY, radius=0.03, dashed=True)
    if schematic == "dashboard":
        lw = vw * 0.62
        rw = vw - lw - 0.30
        add_card(slide, vx + 0.12, vy + 0.12, lw, vh * 0.34, fill=C_TINT, border=None, radius=0.04)
        add_card(slide, vx + 0.12, vy + vh * 0.50, lw, vh * 0.44, fill=C_TINT, border=None, radius=0.04)
        add_card(slide, vx + lw + 0.20, vy + 0.12, rw, vh * 0.26, fill=C_TINT, border=None, radius=0.04)
        add_card(slide, vx + lw + 0.20, vy + vh * 0.42, rw, vh * 0.24, fill=C_RED_BG, border=None, radius=0.04)
        add_card(slide, vx + lw + 0.20, vy + vh * 0.70, rw, vh * 0.24, fill=C_TINT, border=None, radius=0.04)
    elif schematic == "cycle":
        add_card(slide, vx + 0.16, vy + 0.16, vw - 0.32, 0.36, fill=C_TINT, border=None, radius=0.15)
        for r in range(4):
            add_card(slide, vx + 0.16, vy + 0.70 + r * 0.66, vw - 0.32, 0.52, fill=C_TINT, border=None, radius=0.04)
    else:
        add_card(slide, vx + 0.14, vy + 0.14, vw * 0.60, vh - 0.28, fill=C_TINT, border=None, radius=0.04)
        add_card(slide, vx + vw * 0.64, vy + 0.14, vw * 0.34, vh - 0.28, fill=C_RED_BG, border=None, radius=0.04)

    # Thẻ hướng dẫn nổi chính giữa
    cw, ch = vw - 1.10, 2.15
    cx, cy = vx + 0.55, vy + (vh - ch) / 2.0
    add_card(slide, cx, cy, cw, ch, fill=C_WHITE, border=C_PRIMARY, radius=0.07, shadow=True)
    add_pill(slide, cx + (cw - 3.30) / 2, cy + 0.18, 3.30, 0.28, "CHỜ CHÈN ẢNH CHỤP JIRA / ZEPHYR", fill=C_GOLD_BG, color=C_GOLD, size=9.5, border=C_GOLD)
    add_textbox(slide, cx + 0.25, cy + 0.56, cw - 0.50, 0.42, slot_title, size=15.5, bold=True, color=C_TITLE, align=PP_ALIGN.CENTER)
    add_textbox(slide, cx + 0.30, cy + 1.04, cw - 0.60, 0.92, hint, size=11, color=C_MUTED, align=PP_ALIGN.CENTER)


def add_native_bar_chart(
    slide: Slide,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    chart_type: XL_CHART_TYPE,
    categories: Sequence[str],
    series: Sequence[tuple[str, Sequence[float | int], RGBColor]],
    title: str = "",
    show_legend: bool = True,
    stacked: bool = False,
    number_format: str = "0",
    max_val: float | None = None,
    major_unit: float | None = None,
) -> object:
    data = CategoryChartData()
    data.categories = list(categories)
    for name, vals, _ in series:
        data.add_series(name, list(vals))

    chart = slide.shapes.add_chart(chart_type, Inches(x), Inches(y), Inches(w), Inches(h), data).chart
    chart.has_title = bool(title)
    if title:
        chart.chart_title.text_frame.text = title
        for p in chart.chart_title.text_frame.paragraphs:
            for r in p.runs:
                r.font.name = FONT_MAIN
                r.font.size = Pt(12.5)
                r.font.bold = True
                r.font.color.rgb = C_TITLE

    chart.has_legend = show_legend
    if show_legend:
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False
        chart.legend.font.name = FONT_MAIN
        chart.legend.font.size = Pt(10)
        chart.legend.font.color.rgb = C_MUTED

    plot = chart.plots[0]
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.font.name = FONT_MAIN
    dl.font.size = Pt(10)
    dl.font.bold = True
    dl.number_format = number_format
    if stacked:
        dl.position = XL_LABEL_POSITION.CENTER
        dl.font.color.rgb = C_WHITE
    else:
        dl.position = XL_LABEL_POSITION.OUTSIDE_END
        dl.font.color.rgb = C_TITLE

    for idx, (_, _, rgb) in enumerate(series):
        s = plot.series[idx]
        s.format.fill.solid()
        s.format.fill.fore_color.rgb = rgb
        s.format.line.fill.background()

    for ax_name in ("category_axis", "value_axis"):
        if hasattr(chart, ax_name):
            ax = getattr(chart, ax_name)
            ax.tick_labels.font.name = FONT_MAIN
            ax.tick_labels.font.size = Pt(10)
            ax.tick_labels.font.color.rgb = C_MUTED
            ax.has_major_gridlines = ax_name == "value_axis"
            if ax_name == "value_axis":
                ax.minimum_scale = 0.0
                if max_val is not None:
                    ax.maximum_scale = float(max_val)
                if major_unit is not None:
                    ax.major_unit = float(major_unit)
                ax.major_gridlines.format.line.color.rgb = C_TINT

    spPr = chart._chartSpace.find(qn("c:spPr"))
    if spPr is None:
        spPr = etree.SubElement(chart._chartSpace, qn("c:spPr"))
    ln = spPr.find(qn("a:ln"))
    if ln is None:
        ln = etree.SubElement(spPr, qn("a:ln"))
    if ln.find(qn("a:noFill")) is None:
        etree.SubElement(ln, qn("a:noFill"))
    return chart


def add_notes(slide: Slide, notes_text: str) -> None:
    slide.notes_slide.notes_text_frame.text = notes_text.strip()
