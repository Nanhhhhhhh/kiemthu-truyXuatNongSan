#!/usr/bin/env python3
"""Sinh bộ 25 slide PowerPoint (.pptx) từ template mã nguồn mở `minimal_elegant_template.pptx`.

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
)
from slide_phan2 import (  # noqa: E402
    build_slide_09,
    build_slide_10,
    build_slide_11,
    build_slide_12,
    build_slide_13,
    build_slide_14,
    build_slide_15,
    build_slide_16,
)
from slide_phan3 import (  # noqa: E402
    build_slide_17,
    build_slide_18,
    build_slide_19,
    build_slide_20,
    build_slide_21,
    build_slide_22,
    build_slide_23,
    build_slide_24,
    build_slide_25,
)

TEMPLATE_PATH = ROOT / "presentation/templates/minimal_elegant_template.pptx"
OUT_PATH = ROOT / "presentation/BaoCao_KiemThu_truyXuatNongSan.pptx"

# Ánh xạ 25 slide đích tới chỉ số trang (1-based) trong template gốc
TEMPLATE_MAP: tuple[int, ...] = (
    1,   # 01 Cover
    4,   # 02 Bối cảnh & Phán quyết No-Go
    9,   # 03 Bản đồ hệ thống SUT (4 vai trò · 6 khu · 78 màn)
    3,   # 04 Tổng quan 4 KPI & Donut
    10,  # 05 Quy trình 7 bước
    8,   # 06 Kế hoạch kiểm thử 10 mục (TXNS-P1) & Tiêu chí
    8,   # 07 Tổ chức nhóm 4 thành viên
    9,   # 08 Thiết kế 391 Test Case phủ 100% SRS
    8,   # 09 Tại sao chọn Công cụ & Môi trường
    3,   # 10 Tại sao chọn Quy trình & Quản trị
    10,  # 11 Kiến trúc môi trường cô lập & 10 thao tác api.js
    9,   # 12 Cơ chế tự động hóa & 3 lớp chống lỗi vặt
    7,   # 13 Kết quả 6 Component & 10 loại kiểm thử
    7,   # 14 Tiến độ theo ngày & Minh bạch 130 ca Not Executed
    7,   # 15 Hiệu quả Effort ước lượng vs Thực tế
    6,   # 16 Tổng hợp 56 Bug (Mức độ & Khu vực)
    6,   # 17 Ví dụ 1: BUG-01 & BUG-14 (ảnh emulator)
    6,   # 18 Ví dụ 2: BUG-17, BUG-30, BUG-48 (ảnh emulator)
    8,   # 19 Ví dụ 3: 5 Bug Medium & 2 Điểm mở
    5,   # 20 Ví dụ Jira: Dashboard 10034
    5,   # 21 Ví dụ Zephyr: Plan TXNS-P1 & Cycle TXNS-R1
    5,   # 22 Ví dụ Jira: Chi tiết Bug & 252 bằng chứng
    10,  # 23 Truy vết hai chiều, kiem_tat_ca.py & Demo trực tiếp
    11,  # 24 Bài học thực chiến
    12,  # 25 Kết luận & Lộ trình Vòng 2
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
    build_slide_21,
    build_slide_22,
    build_slide_23,
    build_slide_24,
    build_slide_25,
)


def main() -> None:
    if not TEMPLATE_PATH.exists():
        sys.exit(f"Thiếu tệp template: {TEMPLATE_PATH}")
    data = collect_data()
    ensure_assets(
        data.n_pass,
        data.n_fail,
        data.n_ne,
        data.n_tc,
        data.n_auto,
        data.n_tay,
        data.n_khong_chay,
        data.n_bugs,
    )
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
