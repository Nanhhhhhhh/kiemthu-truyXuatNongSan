#!/usr/bin/env python3
"""Kiểm chứng chất lượng OOXML, nội dung chữ và xuất ảnh PNG từng slide để duyệt trực quan.

Chạy:
  python3 automation/kiem_slide.py
  python3 automation/kiem_slide.py --xuat-anh /duong/dan/thu/muc
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from defusedxml import minidom
from lxml import etree
from pptx import Presentation

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "automation"))
from sinh_slide import BUILDERS  # noqa: E402

DECK = ROOT / "presentation/BaoCao_KiemThu_truyXuatNongSan.pptx"
EXPECTED_SLIDES = len(BUILDERS)

RE_CJK = re.compile(r"[\u4e00-\u9fff]")
RE_LEFTOVER = re.compile(r"(lorem|ipsum|\bTODO\b|\[insert|\bx{3,}\b|Microsoft YaHei)", re.I)


def validate_ooxml(path: Path) -> list[str]:
    errs: list[str] = []
    with zipfile.ZipFile(path, "r") as z:
        names = set(z.namelist())
        for fn in names:
            if fn.endswith((".xml", ".rels")):
                try:
                    etree.fromstring(z.read(fn))
                except etree.XMLSyntaxError as exc:
                    errs.append(f"XML hỏng tại {fn}: {exc}")

        # Kiểm tra không dùng outEnd trên biểu đồ cột chồng (lỗi làm PowerPoint báo hỏng file)
        for fn in names:
            if fn.startswith("ppt/charts/chart") and fn.endswith(".xml"):
                raw = z.read(fn).decode("utf-8", errors="ignore")
                if 'val="stacked"' in raw and 'val="outEnd"' in raw:
                    errs.append(f"Biểu đồ chồng {fn} dùng dataLabelPosition=outEnd (PowerPoint sẽ từ chối)")

        # Kiểm tra mọi target nội bộ trong .rels đều tồn tại trong ZIP
        for fn in names:
            if not fn.endswith(".rels"):
                continue
            root = etree.fromstring(z.read(fn))
            base = Path(fn).parent.parent
            for rel in root:
                if rel.get("TargetMode") == "External":
                    continue
                target = rel.get("Target", "")
                if not target:
                    continue
                if target.startswith("/"):
                    resolved = target.lstrip("/")
                else:
                    parts = (base / target).parts
                    stack: list[str] = []
                    for p in parts:
                        if p == "..":
                            if stack:
                                stack.pop()
                        elif p != ".":
                            stack.append(p)
                    resolved = "/".join(stack)
                if resolved not in names:
                    errs.append(f"Liên kết gãy trong {fn}: {target} -> {resolved}")
    return errs


def audit_content(path: Path) -> tuple[list[str], list[tuple[int, int, int]]]:
    prs = Presentation(str(path))
    errs: list[str] = []
    stats: list[tuple[int, int, int]] = []
    if len(prs.slides) != EXPECTED_SLIDES:
        errs.append(f"Số slide phải là {EXPECTED_SLIDES}, hiện có {len(prs.slides)}")

    for idx, slide in enumerate(prs.slides, 1):
        chunks: list[str] = []
        for sh in slide.shapes:
            if sh.has_text_frame:
                chunks.append(sh.text_frame.text)
            if sh.has_table:
                for row in sh.table.rows:
                    for cell in row.cells:
                        chunks.append(cell.text)
        full_text = " ".join(chunks)
        words = len(full_text.split())
        notes_text = slide.notes_slide.notes_text_frame.text.strip() if slide.has_notes_slide else ""
        notes_words = len(notes_text.split())
        stats.append((idx, words, notes_words))

        if RE_CJK.search(full_text):
            errs.append(f"Slide {idx:02d} còn sót ký tự tiếng Trung của template gốc")
        if RE_LEFTOVER.search(full_text):
            errs.append(f"Slide {idx:02d} còn chuỗi cấm/placeholder: {RE_LEFTOVER.findall(full_text)}")
        if notes_words < 15:
            errs.append(f"Slide {idx:02d} thiếu Speaker Notes chi tiết ({notes_words} từ)")
    return errs, stats


def render_all_slides(path: Path, out_dir: Path, size: int = 1280) -> list[Path]:
    """Tách tạm từng slide thành file 1 trang và gọi qlmanage của macOS để xuất ảnh kiểm tra."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("slide_*.png"):
        old.unlink()

    prs = Presentation(str(path))
    n_slides = len(prs.slides)
    rendered: list[Path] = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for idx in range(1, n_slides + 1):
            single = tmp_dir / f"slide_{idx:02d}.pptx"
            with zipfile.ZipFile(path, "r") as zin, zipfile.ZipFile(single, "w", zipfile.ZIP_DEFLATED) as zout:
                for item in zin.infolist():
                    data = zin.read(item.filename)
                    if item.filename == "ppt/presentation.xml":
                        dom = minidom.parseString(data)
                        sld_lst = dom.getElementsByTagName("p:sldIdLst")[0]
                        nodes = [n for n in sld_lst.childNodes if n.nodeType == n.ELEMENT_NODE]
                        for i, node in enumerate(nodes, 1):
                            if i != idx:
                                sld_lst.removeChild(node)
                        data = dom.toxml(encoding="utf-8")
                    zout.writestr(item, data)
            subprocess.run(
                ["qlmanage", "-t", "-s", str(size), "-o", str(out_dir), str(single)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            src_png = out_dir / f"slide_{idx:02d}.pptx.png"
            dst_png = out_dir / f"slide_{idx:02d}.png"
            if src_png.exists():
                src_png.rename(dst_png)
                rendered.append(dst_png)
    return rendered


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--xuat-anh", type=Path, help="Thư mục xuất ảnh PNG từng slide để kiểm trực quan")
    args = ap.parse_args()

    if not DECK.exists():
        sys.exit(f"Không tìm thấy {DECK}")

    ooxml_errs = validate_ooxml(DECK)
    content_errs, stats = audit_content(DECK)
    all_errs = ooxml_errs + content_errs

    for idx, words, nwords in stats:
        print(f"Slide {idx:02d}: {words:3d} từ trên trang | {nwords:3d} từ Speaker Notes")
    avg_words = sum(w for _, w, _ in stats) / len(stats)
    print(f"Trung bình: {avg_words:.1f} từ/slide (tổng {len(stats)} slide)")

    if args.xuat_anh:
        imgs = render_all_slides(DECK, args.xuat_anh)
        print(f"Đã xuất {len(imgs)} ảnh PNG kiểm trực quan tại {args.xuat_anh}")

    if all_errs:
        print("PHÁT HIỆN LỖI:")
        for e in all_errs:
            print(" -", e)
        sys.exit(1)
    print("KIỂM CHỨNG SLIDE: OK (0 lỗi OOXML, 0 lỗi nội dung)")


if __name__ == "__main__":
    main()
