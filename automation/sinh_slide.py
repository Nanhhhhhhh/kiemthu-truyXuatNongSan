#!/usr/bin/env python3
"""Sinh bộ 20 slide PowerPoint (.pptx) từ template mã nguồn mở `minimal_elegant_template.pptx`.

Nguồn template: MIT License (sky-awe/minimal-elegant-ppt-skill), lưu tại
`presentation/templates/minimal_elegant_template.pptx`.
Nguồn dữ liệu: đọc động từ repo thông qua `du_lieu_trinh_bay.collect_data()`.
Ảnh Jira: nếu có tệp trong `presentation/jira_screenshots/` thì tự chèn, ngược lại tạo khung trống.

Chạy: python3 automation/sinh_slide.py
"""
from __future__ import annotations

import sys
from pathlib import Path

from pptx import Presentation

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "automation"))

from do_hoa_slide import ensure_assets  # noqa: E402
from du_lieu_trinh_bay import collect_data  # noqa: E402
from pptx_khung import clone_template_skeleton  # noqa: E402
from slide_phan1 import (  # noqa: E402
    build_slide_01,
    build_slide_02,
    build_slide_03,
    build_slide_04,
    build_slide_05,
    build_slide_06,
    build_slide_07,
    build_slide_08,
    build_slide_09,
    build_slide_10,
)
from slide_phan2 import (  # noqa: E402
    build_slide_11,
    build_slide_12,
    build_slide_13,
    build_slide_14,
    build_slide_15,
    build_slide_16,
    build_slide_17,
    build_slide_18,
    build_slide_19,
    build_slide_20,
)

TEMPLATE_PATH = ROOT / "presentation/templates/minimal_elegant_template.pptx"
OUT_PATH = ROOT / "presentation/BaoCao_KiemThu_truyXuatNongSan.pptx"

# Ánh xạ 20 slide đích tới chỉ số trang (1-based) trong template gốc
TEMPLATE_MAP: tuple[int, ...] = (
    1,   # 01 Cover
    4,   # 02 Bối cảnh & Phán quyết No-Go
    3,   # 03 Tổng quan 4 KPI
    10,  # 04 Quy trình 7 bước
    8,   # 05 Tổ chức nhóm 4 thành viên
    9,   # 06 Thiết kế Test Case
    8,   # 07 Tại sao chọn Công cụ & Môi trường
    3,   # 08 Tại sao chọn Quy trình & Quản trị
    9,   # 09 Cơ chế tự động hóa & Chống flakiness
    7,   # 10 Kết quả 6 Component & 10 loại kiểm thử
    7,   # 11 Hiệu quả Effort ước lượng vs Thực tế
    6,   # 12 Tổng hợp 56 Bug (Mức độ & Khu vực)
    6,   # 13 Ví dụ 1: BUG-01 & BUG-14 (ảnh emulator)
    6,   # 14 Ví dụ 2: BUG-17, BUG-30, BUG-48 (ảnh emulator)
    8,   # 15 Ví dụ 3: Bug Medium & Điểm mở
    5,   # 16 Ví dụ Jira: Dashboard 10034
    5,   # 17 Ví dụ Zephyr: Plan TXNS-P1 & Cycle TXNS-R1
    5,   # 18 Ví dụ Jira: Chi tiết Bug & 252 bằng chứng
    11,  # 19 Bài học rút ra
    12,  # 20 Kết luận, Lộ trình Vòng 2 & Q&A
)

BUILDERS = (
    build_slide_01,
    build_slide_02,
    build_slide_03,
    build_slide_04,
    build_slide_05,
    build_slide_06,
    build_slide_07,
    build_slide_08,
    build_slide_09,
    build_slide_10,
    build_slide_11,
    build_slide_12,
    build_slide_13,
    build_slide_14,
    build_slide_15,
    build_slide_16,
    build_slide_17,
    build_slide_18,
    build_slide_19,
    build_slide_20,
)


def main() -> None:
    if not TEMPLATE_PATH.exists():
        sys.exit(f"Thiếu tệp template: {TEMPLATE_PATH}")
    data = collect_data()
    ensure_assets(data.n_pass, data.n_fail, data.n_ne, data.n_tc, data.n_auto, data.n_tay, data.n_khong_chay)
    clone_template_skeleton(TEMPLATE_PATH, OUT_PATH, TEMPLATE_MAP)
    prs = Presentation(str(OUT_PATH))
    if len(prs.slides) != len(BUILDERS):
        sys.exit(f"Số slide lệch: mong đợi {len(BUILDERS)}, thực tế {len(prs.slides)}")
    for slide, builder in zip(prs.slides, BUILDERS):
        builder(slide, data)
    prs.save(str(OUT_PATH))
    print(f"Đã sinh {len(prs.slides)} slide tại {OUT_PATH} ({OUT_PATH.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
