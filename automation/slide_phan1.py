#!/usr/bin/env python3
"""Nội dung Slide 01 đến Slide 08: Bối cảnh, Bản đồ SUT, KPI, Quy trình, Kế hoạch, Nhân sự và Thiết kế Test Case."""
from __future__ import annotations

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.slide import Slide
from pptx.util import Inches

from do_hoa_slide import ASSET_DIR
from du_lieu_trinh_bay import OWNERS, ProjectSummary, fmt_num
from pptx_khung import (
    C_ACCENT,
    C_BODY,
    C_BORDER,
    C_DARK_BDR,
    C_DARK_CARD,
    C_GOLD,
    C_GOLD_BG,
    C_GOLD_LIGHT,
    C_GRAY_BAR,
    C_MINT,
    C_MUTED,
    C_PRIMARY,
    C_RED,
    C_RED_BG,
    C_SAGE_BG,
    C_TINT,
    C_TITLE,
    C_WHITE,
    add_card,
    add_chrome,
    add_circle_avatar,
    add_footer,
    add_full_bg,
    add_icon,
    add_notes,
    add_pill,
    add_split_left,
    add_takeaway_banner,
    add_textbox,
    clear_all_shapes,
    set_shape_text,
    set_slide_bg,
)


def build_slide_01(slide: Slide, d: ProjectSummary) -> None:
    """Slide 01: Dark Hero với nền gradient QR/lá + 4 thẻ KPI kính tối bên phải."""
    clear_all_shapes(slide)
    add_full_bg(slide, "bg_dark_hero.jpg")

    add_pill(slide, 0.62, 0.72, 3.85, 0.34, "BÁO CÁO BÀI TẬP NHÓM · KIỂM THỬ PHẦN MỀM", fill=C_DARK_CARD, color=C_GOLD_LIGHT, size=10, border=C_DARK_BDR)
    add_textbox(slide, 0.60, 1.38, 7.20, 1.55, "Kiểm thử App Mobile\ntruyXuatNongSan", size=44, bold=True, color=C_WHITE, space_after=4)
    add_textbox(slide, 0.62, 3.08, 6.95, 0.85, "Đánh giá độc lập toàn bộ 78 màn hình theo chuẩn SRS bằng quy trình 7 bước tự động hóa với Maestro, Zephyr Scale và Jira Cloud.", size=15.5, color=C_MINT)

    add_pill(slide, 0.62, 4.25, 2.75, 0.40, f"PHÁN QUYẾT: NO-GO ({d.bugs_high} HIGH)", fill=C_RED, color=C_WHITE, size=11)
    add_pill(slide, 3.52, 4.25, 2.25, 0.40, f"SUT COMMIT {d.sut_commit}", fill=C_DARK_CARD, color=C_MINT, size=11, border=C_DARK_BDR)
    add_pill(slide, 5.92, 4.25, 1.65, 0.40, f"JIRA {d.project_key}", fill=C_DARK_CARD, color=C_GOLD_LIGHT, size=11, border=C_DARK_BDR)

    tiles = [
        (8.35, 1.65, f"{d.n_tc}", "Test Case", "Phủ 100% 25 UC", "target_green", C_WHITE),
        (10.65, 1.65, f"{d.n_auto}", "Flow tự động", f"{fmt_num(d.pass_rate_run)}% đạt Pass", "zap_gold", C_GOLD_LIGHT),
        (8.35, 3.65, f"{d.n_bugs}", "Bug Jira", f"{d.bugs_high} High · {d.bugs_medium} Med", "bug_red", C_WHITE),
        (10.65, 3.65, "252", "Tệp bằng chứng", "Ảnh thật & logcat", "check_green", C_WHITE),
    ]
    for tx, ty, num, lab, sub, ico, ncol in tiles:
        add_card(slide, tx, ty, 2.12, 1.80, fill=C_DARK_CARD, border=C_DARK_BDR, radius=0.09)
        add_icon(slide, ico, tx + 1.52, ty + 0.16, 0.42)
        add_textbox(slide, tx + 0.18, ty + 0.18, 1.30, 0.68, num, size=32, bold=True, color=ncol)
        add_textbox(slide, tx + 0.18, ty + 0.96, 1.78, 0.32, lab, size=13, bold=True, color=C_WHITE)
        add_textbox(slide, tx + 0.18, ty + 1.30, 1.78, 0.34, sub, size=11, color=C_MINT)

    add_textbox(slide, 0.62, 6.28, 8.80, 0.36, "Nhóm thực hiện: Bá Bách · Đoàn Huy · Hoàng Nam · Nam Anh", size=14, bold=True, color=C_WHITE)
    add_textbox(slide, 0.62, 6.66, 8.80, 0.30, "Vòng 1 (08 đến 14/12/2026)  ·  Báo cáo ngày 15/12/2026", size=12, color=C_MINT)
    add_pill(slide, 12.22, 6.95, 0.52, 0.28, "01", fill=C_DARK_CARD, color=C_MINT, size=10)

    add_notes(slide, (
        "Chào thầy cô và các bạn. Nhóm 4 thành viên gồm Bá Bách, Đoàn Huy, Hoàng Nam và Nam Anh trình bày kết quả kiểm thử Vòng 1 "
        "cho toàn bộ app mobile truyXuatNongSan tại commit 0f65843. "
        "Bài thuyết trình dài 25 trang trả lời đủ bốn trọng tâm: kiểm thử hệ thống gì và làm như nào, tại sao chọn công cụ và quy trình này, bằng chứng thật trên Android cùng Jira/Zephyr, và bài học rút ra."
    ))


def build_slide_02(slide: Slide, d: ProjectSummary) -> None:
    """Slide 02: Split Two-Tone — Trái Deep Pine (Phán quyết & Phạm vi), Phải 5 thẻ rủi ro High."""
    clear_all_shapes(slide)
    add_split_left(slide, width=4.65)

    add_pill(slide, 0.52, 0.48, 2.25, 0.30, "PHẦN 1 · BỐI CẢNH", fill=C_DARK_CARD, color=C_GOLD_LIGHT, size=9.5, border=C_DARK_BDR)
    add_icon(slide, "shield_red", 0.52, 1.00, 0.64)
    add_textbox(slide, 0.52, 1.76, 3.68, 1.15, "CHƯA ĐẠT\n(NO-GO)", size=34, bold=True, color=C_WHITE)
    add_textbox(slide, 0.52, 3.12, 3.68, 0.85, f"Dù {fmt_num(d.pass_rate_run)}% ca đã chạy đạt Pass, {d.bugs_high} lỗi mức High trực tiếp chặn phát hành công khai.", size=13.5, color=C_MINT)

    add_card(slide, 0.52, 4.18, 3.62, 2.45, fill=C_DARK_CARD, border=C_DARK_BDR, radius=0.08)
    add_textbox(slide, 0.72, 4.35, 3.22, 0.30, "PHẠM VI KIỂM THỬ ĐỘC LẬP", size=10.5, bold=True, color=C_GOLD_LIGHT)
    add_textbox(slide, 0.72, 4.72, 3.22, 1.75, [
        "78 màn hình · 25 Use Case SRS",
        "4 vai trò: Khách, Nông hộ, HTX, Nền tảng",
        f"SUT chỉ đọc tại commit {d.sut_commit}",
        "Thước đo chuẩn: docs/srs/srs.md",
    ], size=12.5, color=C_WHITE, space_after=8)

    add_textbox(slide, 5.05, 0.45, 7.75, 0.46, "5 lỗi High chặn phát hành công khai", size=25, bold=True, color=C_TITLE)
    add_textbox(slide, 5.05, 0.96, 7.75, 0.32, "Mỗi lỗi đều có ảnh chụp Android 11 tái hiện 100% và liên kết Story trên Jira", size=13, color=C_MUTED)

    highs = [
        ("BUG-01", "TXNS-27", "CK-XT", "Mở app khi chưa đăng nhập bị kẹt tại Đăng nhập, khách không có lối về Trang chủ."),
        ("BUG-14", "TXNS-40", "CK-XT", "Hồ sơ hành trình hiện sẵn 'Tem chính hãng' trước khi kiểm chữ ký chống giả."),
        ("BUG-17", "TXNS-43", "NH", "Lỗi React Native '<Text>' làm mất toàn bộ cảnh báo cách ly thuốc của nông hộ."),
        ("BUG-30", "TXNS-56", "QT-NT", "Mở hồ sơ đơn vị đã duyệt hoặc từ chối làm sập API backend HTTP 500."),
        ("BUG-48", "TXNS-74", "QL", "Vẫn cho kích hoạt tem QR dù lô sản phẩm thuộc thửa đang bị cảnh báo cách ly."),
    ]
    for idx, (bid, jkey, khu, desc) in enumerate(highs):
        y = 1.48 + idx * 1.03
        add_card(slide, 5.05, y, 7.72, 0.88, fill=C_WHITE, border=C_BORDER, radius=0.09, shadow=True)
        add_pill(slide, 5.22, y + 0.14, 1.12, 0.30, bid, fill=C_RED, size=10.5)
        add_pill(slide, 5.22, y + 0.50, 1.12, 0.24, f"{jkey} · {khu}", fill=C_TINT, color=C_PRIMARY, size=8.5)
        add_textbox(slide, 6.50, y + 0.15, 6.10, 0.62, desc, size=13, bold=False, color=C_BODY, valign=MSO_ANCHOR.MIDDLE)

    add_footer(slide, 2, split_left=4.65)
    add_notes(slide, (
        "Nhóm tiến hành kiểm thử độc lập trên bản mã nguồn đóng băng tại commit 0f65843 gồm 78 màn hình và 25 Use Case cho 4 nhóm người dùng. "
        "Phán quyết Vòng 1 là CHƯA ĐẠT (No-Go) vì 5 lỗi High bên phải ảnh hưởng trực tiếp tới luồng khách, mục tiêu chống giả, hiển thị cảnh báo cách ly, ổn định máy chủ và an toàn thực phẩm."
    ))


def build_slide_03(slide: Slide, d: ProjectSummary) -> None:
    """Slide 03 (MỚI): Pure White Canvas — Bản đồ hệ thống SUT theo chuỗi nông sản (4 vai trò · 6 khu · 78 màn)."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_WHITE)
    add_chrome(slide, "PHẦN 1 · SẢN PHẨM ĐƯỢC KIỂM (SUT)", "Bản đồ app mobile truyXuatNongSan", "4 nhóm người dùng nối tiếp từ canh tác đến chống giả trên 78 màn hình và 2 thành phần dùng chung", 3)

    slide.shapes.add_picture(str(ASSET_DIR / "ban_do_sut.png"), Inches(0.58), Inches(1.66), width=Inches(12.16))

    chips = [
        ("layers_green", "Kiến trúc kỹ thuật SUT", "App React Native (Expo Go) gọi Spring Boot API cục bộ và lưu trữ PostgreSQL + MinIO S3."),
        ("target_green", "2 thành phần dùng chung", "Bản đồ vẽ ranh thửa đất (TP-BĐ) và tệp đính kèm ảnh/PDF (TP-TEP) dùng xuyên khu SX."),
        ("lock_green", "Ranh giới 2 kho độc lập", f"Mã SUT tại commit {d.sut_commit} ở chế độ chỉ đọc; toàn bộ test case, flow và báo cáo tách riêng."),
    ]
    for idx, (ico, head, desc) in enumerate(chips):
        x = 0.58 + idx * 4.12
        add_card(slide, x, 5.54, 3.92, 1.24, fill=C_SAGE_BG, border=C_BORDER, radius=0.09)
        add_icon(slide, ico, x + 0.16, 5.72, 0.44)
        add_textbox(slide, x + 0.72, 5.66, 3.05, 0.30, head, size=13, bold=True, color=C_TITLE)
        add_textbox(slide, x + 0.72, 6.00, 3.05, 0.68, desc, size=11, color=C_BODY)

    add_notes(slide, (
        "Trước khi đi vào số liệu, sơ đồ này tóm tắt chuỗi nghiệp vụ của app truyXuatNongSan gồm 4 vai trò và 6 Component. "
        "Nông hộ ghi nhật ký canh tác và nhận cảnh báo cách ly trên 8 màn hình. Quản lý HTX quản trị vùng trồng, lô đóng gói và tem QR trên 39 màn hình. "
        "Khách tiêu dùng quét QR kiểm tra hàng chính hãng trên 16 màn, còn Quản trị và Nền tảng kiểm soát đơn vị, phân quyền và yêu cầu phi chức năng trên 15 màn cùng toàn ứng dụng."
    ))


def build_slide_04(slide: Slide, d: ProjectSummary) -> None:
    """Slide 04: Soft Sage Canvas — Trái vòng đo Donut 72,8%, Phải 2x2 thẻ KPI có icon + thanh tỷ lệ."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_SAGE_BG)
    add_chrome(slide, "PHẦN 1 · TỔNG QUAN", "Bức tranh thực thi Vòng 1", "Số liệu đọc trực tiếp từ nguồn chuẩn, khớp 100% với Zephyr Cycle TXNS-R1 và Dashboard 10034", 4)

    add_card(slide, 0.58, 1.65, 4.15, 3.70, fill=C_WHITE, border=C_BORDER, radius=0.06, shadow=True)
    add_textbox(slide, 0.80, 1.82, 3.70, 0.32, "TỶ LỆ ĐẠT TRÊN BỘ TỰ ĐỘNG", size=11, bold=True, color=C_PRIMARY, align=PP_ALIGN.CENTER)
    slide.shapes.add_picture(str(ASSET_DIR / "kpi_donut_pass.png"), Inches(0.82), Inches(2.15), width=Inches(3.65))

    cards = [
        (5.00, 1.65, f"{d.n_tc}", "Test Case đã duyệt", "Phủ 25 UC · 78 màn · 65 câu mở", "target_green", C_PRIMARY),
        (8.98, 1.65, f"{d.n_auto}", "Đã chạy tự động (66,8%)", "100% bộ tự động Maestro", "zap_gold", C_GOLD),
        (5.00, 3.60, f"{d.n_bugs}", "Bug ghi nhận trên Jira", f"{d.bugs_high} High · {d.bugs_medium} Medium · {d.bugs_low} Low", "bug_red", C_RED),
        (8.98, 3.60, f"{d.n_ne}", "Chưa thực thi (trung thực)", f"{d.n_khong_chay} bỏ/hạ tầng · {d.n_tay} ca tay", "lock_green", C_MUTED),
    ]
    for cx, cy, num, title, sub, ico, col in cards:
        add_card(slide, cx, cy, 3.76, 1.75, fill=C_WHITE, border=C_BORDER, radius=0.08, shadow=True)
        add_icon(slide, ico, cx + 3.06, cy + 0.20, 0.48)
        add_textbox(slide, cx + 0.22, cy + 0.16, 2.70, 0.68, num, size=38, bold=True, color=col)
        add_textbox(slide, cx + 0.22, cy + 0.90, 3.30, 0.32, title, size=13.5, bold=True, color=C_TITLE)
        add_textbox(slide, cx + 0.22, cy + 1.26, 3.30, 0.34, sub, size=11.5, color=C_MUTED)

    bar_x, bar_y, bar_w, bar_h = 0.58, 5.62, 12.15, 0.54
    w_pass = bar_w * d.n_pass / d.n_tc
    w_fail = bar_w * d.n_fail / d.n_tc
    w_ne = bar_w - w_pass - w_fail
    for sx, sw, col, txt in (
        (bar_x, w_pass, C_PRIMARY, f"Pass: {d.n_pass} ({fmt_num(d.pass_rate_all)}%)"),
        (bar_x + w_pass, w_fail, C_RED, f"Fail: {d.n_fail} ({fmt_num(d.n_fail * 100 / d.n_tc)}%)"),
        (bar_x + w_pass + w_fail, w_ne, C_GRAY_BAR, f"Not Executed: {d.n_ne} ({fmt_num(d.n_ne * 100 / d.n_tc)}%)"),
    ):
        seg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(sx), Inches(bar_y), Inches(sw), Inches(bar_h))
        seg.fill.solid()
        seg.fill.fore_color.rgb = col
        seg.line.fill.background()
        set_shape_text(seg, txt, size=12, bold=True, color=C_WHITE if col != C_GRAY_BAR else C_TITLE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_takeaway_banner(slide, "100% ca Fail (71/71) đã xem mắt ảnh chụp, phân loại vào 56 Bug Jira và liên kết hai chiều trên Zephyr.", y=6.36)
    add_notes(slide, (
        "Bốn chỉ số trọng tâm của Vòng 1: 391 test case phủ trọn yêu cầu SRS, 261 ca tự động đã chạy hoàn tất với 190 Pass (72,8%) và 71 Fail, "
        "gom thành 56 Bug trên Jira kèm 252 tệp bằng chứng, còn 130 ca giữ nguyên trạng thái Not Executed để bảo toàn tính trung thực."
    ))


def build_slide_05(slide: Slide, d: ProjectSummary) -> None:
    """Slide 05: Dark Stage Showcase — Sơ đồ lộ trình 7 bước kết nối trực quan."""
    clear_all_shapes(slide)
    add_full_bg(slide, "bg_dark_stage.jpg")
    add_chrome(slide, "PHẦN 2 · LÀM NHƯ NÀO", "Quy trình 7 bước khép kín bằng tự động hóa", "Mọi bước đều có script sinh dữ liệu và chốt bằng cổng đối chiếu --kiem đạt 0 chỗ lệch", 5, dark=True)

    slide.shapes.add_picture(str(ASSET_DIR / "pipeline_7_steps.png"), Inches(0.55), Inches(1.66), width=Inches(12.23))
    add_takeaway_banner(slide, "Điểm mạnh cốt lõi: giảng viên có thể chạy lại từng lệnh kiểm chứng để xác minh 0 sai lệch trên dữ liệu thật.", y=6.34, dark=True)

    add_notes(slide, (
        "Nhóm tổ chức dự án thành 7 bước nối tiếp bằng 12 script Python thay vì làm rời rạc bằng Excel. "
        "Hàng trên là 4 bước chuẩn bị: thử nghiệm công cụ, trích yêu cầu SRS, thiết kế test case phủ đủ SRS, dựng Jira và Zephyr qua API. "
        "Hàng dưới là 3 bước thực thi: chạy 261 flow Maestro, đẩy 56 Bug cùng 391 execution, và dựng Dashboard 13 gadget kèm 3 định dạng báo cáo."
    ))


def build_slide_06(slide: Slide, d: ProjectSummary) -> None:
    """Slide 06 (MỚI): Soft Sage Canvas — Kế hoạch kiểm thử 10 mục (Test Plan TXNS-P1) & Cổng tiêu chí."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_SAGE_BG)
    add_chrome(slide, "PHẦN 2 · KẾ HOẠCH KIỂM THỬ", "Kế hoạch 10 mục trên Test Plan TXNS-P1", "Chuẩn hóa phạm vi, tiêu chí Bắt đầu / Dừng / Phát hành và quản trị rủi ro (đã đối chiếu 11/11 dòng trên Zephyr)", 6)

    # 3 cột trực quan: Phạm vi (Trong/Ngoài) | 3 Cổng Tiêu chí | Rủi ro & Cách đỡ
    # Cột 1: Phạm vi Trong & Ngoài
    add_card(slide, 0.58, 1.66, 3.86, 4.52, fill=C_WHITE, border=C_BORDER, radius=0.07, shadow=True)
    add_icon(slide, "target_green", 0.80, 1.86, 0.46)
    add_textbox(slide, 1.38, 1.90, 2.86, 0.36, "Phạm vi & Lịch trình", size=16, bold=True, color=C_TITLE)

    add_pill(slide, 0.80, 2.48, 1.48, 0.28, "TRONG PHẠM VI", fill=C_PRIMARY, size=9.5)
    add_textbox(slide, 0.80, 2.82, 3.42, 0.86, "Toàn bộ apps/mobile (78 màn, 25 UC, CHUNG), 391 ca trên commit 0f65843.", size=12, color=C_BODY)

    add_pill(slide, 0.80, 3.80, 1.48, 0.28, "NGOÀI PHẠM VI", fill=C_RED_BG, color=C_RED, size=9.5, border=C_RED)
    add_textbox(slide, 0.80, 4.14, 3.42, 0.80, "Web quản trị, iOS, kiểm tải nặng và các mục SRS đã duyệt 'Bỏ' trên mobile.", size=12, color=C_BODY)

    add_card(slide, 0.78, 5.06, 3.46, 0.92, fill=C_TINT, border=C_BORDER, radius=0.08)
    add_textbox(slide, 0.92, 5.14, 3.18, 0.24, "LỊCH VÒNG 1 (08–15/12/2026)", size=9.5, bold=True, color=C_PRIMARY)
    add_textbox(slide, 0.92, 5.40, 3.18, 0.52, "08/12: Thiết kế · 08–13/12: Chạy TXNS-R1 · 14–15/12: Báo cáo.", size=11, color=C_BODY)

    # Cột 2: 3 Cổng Tiêu chí (Entry / Exit / Release)
    add_card(slide, 4.72, 1.66, 3.88, 4.52, fill=C_WHITE, border=C_BORDER, radius=0.07, shadow=True)
    add_icon(slide, "check_green", 4.94, 1.86, 0.46)
    add_textbox(slide, 5.52, 1.90, 2.88, 0.36, "3 Cổng tiêu chí chuẩn", size=16, bold=True, color=C_TITLE)

    gates = [
        ("CỔNG BẮT ĐẦU (ENTRY)", C_PRIMARY, C_TINT, "391 Test Case đạt Approved; môi trường cô lập và dữ liệu seed chạy sạch."),
        ("CỔNG DỪNG VÒNG 1 (EXIT)", C_GOLD, C_GOLD_BG, "261/261 ca tự động có kết quả; mọi Fail gắn Bug; mọi NE có lý do."),
        ("CỔNG PHÁT HÀNH (GO/NO-GO)", C_RED, C_RED_BG, "Đạt khi 0 Bug High mở. Vòng 1 còn 5 Bug High nên chốt No-Go."),
    ]
    for idx, (gtag, col, bg, desc) in enumerate(gates):
        gy = 2.48 + idx * 1.18
        add_card(slide, 4.92, gy, 3.48, 1.04, fill=bg, border=col, radius=0.08)
        add_textbox(slide, 5.06, gy + 0.12, 3.20, 0.24, gtag, size=9.5, bold=True, color=col)
        add_textbox(slide, 5.06, gy + 0.40, 3.20, 0.56, desc, size=11.5, color=C_BODY)

    # Cột 3: Rủi ro kỹ thuật & Biện pháp đỡ
    add_card(slide, 8.88, 1.66, 3.86, 4.52, fill=C_WHITE, border=C_BORDER, radius=0.07, shadow=True)
    add_icon(slide, "alert_amber", 9.10, 1.86, 0.46)
    add_textbox(slide, 9.68, 1.90, 2.86, 0.36, "Rủi ro & Cách đỡ", size=16, bold=True, color=C_TITLE)

    risks = [
        ("Rate limit OTP & Báo giả", "Khóa 15 phút hoặc 5 lượt/giờ gây Fail giả. Đỡ: xếp ca chạm ngưỡng cuối đợt."),
        ("Google Maps API key", "Vẽ ranh bản đồ cần key thật. Đỡ: tách sang danh sách ca tay Vòng 2."),
        ("Mốc 08:30 của demo-data", "Nạp sáng sớm báo lỗi 400 vượt giờ hiện tại. Đỡ: luôn nạp sau 08:30."),
    ]
    for idx, (rhead, rbody) in enumerate(risks):
        ry = 2.48 + idx * 1.18
        add_card(slide, 9.08, ry, 3.46, 1.04, fill=C_SAGE_BG, border=C_BORDER, radius=0.08)
        add_textbox(slide, 9.22, ry + 0.12, 3.18, 0.26, rhead, size=11.5, bold=True, color=C_TITLE)
        add_textbox(slide, 9.22, ry + 0.40, 3.18, 0.56, rbody, size=11, color=C_BODY)

    add_takeaway_banner(slide, "Bản kế hoạch 10 mục được lưu ngay tại Objective của TXNS-P1; zephyr_exec.py --kiem kiểm khớp đủ 11/11 dòng.", y=6.36)
    add_notes(slide, (
        "Nhóm lập Test Plan chuẩn 10 mục trên TXNS-P1 gồm mục tiêu, phạm vi trong và ngoài, cách tiếp cận, môi trường, phân công, lịch trình, tiêu chí bắt đầu dừng phát hành, rủi ro và sản phẩm bàn giao. "
        "Tiêu chí phát hành rất rành mạch: phải đạt 0 Bug High mở. Ba rủi ro hạ tầng như giới hạn tần suất OTP, Google Maps API key và mốc giờ 08:30 đều có biện pháp xử lý trước khi chạy."
    ))


def build_slide_07(slide: Slide, d: ProjectSummary) -> None:
    """Slide 07: Pure White Canvas — 4 thẻ hồ sơ thành viên có avatar, thanh tiến độ và huy hiệu Bug."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_WHITE)
    add_chrome(slide, "PHẦN 2 · TỔ CHỨC NHÓM", "Phân công 4 thành viên theo 6 Component", "Tải đồng đều 91 đến 103 ca mỗi người, gắn nhất quán trên 26 Story, 56 Bug và 391 Test Case", 7)

    meta = {
        "Bá Bách": ("BB", "CK-XT", "Công khai & Xác thực", C_PRIMARY),
        "Đoàn Huy": ("ĐH", "NH + SX", "Nông hộ & Quản lý SX", C_ACCENT),
        "Hoàng Nam": ("HN", "QL", "Nhật ký, Lô & Tem", C_GOLD),
        "Nam Anh": ("NA", "QT-NT + CHUNG", "Quản trị, Nền tảng & Chung", C_TITLE),
    }
    card_w, gap = 2.86, 0.24
    for idx, ow in enumerate(OWNERS):
        s = d.by_owner[ow]
        b = d.bugs_by_owner[ow]
        init, comp, desc, av_col = meta[ow]
        run_n = s["Pass"] + s["Fail"]
        pr = fmt_num(s["Pass"] * 100.0 / run_n)
        x = 0.58 + idx * (card_w + gap)

        add_card(slide, x, 1.72, card_w, 4.42, fill=C_SAGE_BG, border=C_BORDER, radius=0.07, shadow=True)
        add_circle_avatar(slide, x + 0.20, 1.94, 0.62, init, av_col)
        add_textbox(slide, x + 0.94, 1.94, 1.78, 0.34, ow, size=16.5, bold=True, color=C_TITLE)
        add_pill(slide, x + 0.94, 2.30, 1.50, 0.26, comp, fill=C_WHITE, color=C_PRIMARY, size=9.5, border=C_BORDER)
        add_textbox(slide, x + 0.20, 2.74, 2.46, 0.32, desc, size=11.5, color=C_MUTED)

        add_textbox(slide, x + 0.20, 3.16, 1.25, 0.58, str(s["total"]), size=34, bold=True, color=C_TITLE)
        add_textbox(slide, x + 0.20, 3.74, 1.25, 0.26, "Test Case", size=10.5, color=C_MUTED)
        add_pill(slide, x + 1.48, 3.28, 1.18, 0.36, f"{pr}% Pass", fill=C_WHITE, color=C_PRIMARY, size=11, border=C_PRIMARY)

        bw = 2.46
        by = 4.18
        wp = bw * s["Pass"] / s["total"]
        wf = bw * s["Fail"] / s["total"]
        wn = bw - wp - wf
        for sx, sw, col in ((x + 0.20, wp, C_PRIMARY), (x + 0.20 + wp, wf, C_RED), (x + 0.20 + wp + wf, wn, C_GRAY_BAR)):
            r = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(sx), Inches(by), Inches(sw), Inches(0.16))
            r.fill.solid()
            r.fill.fore_color.rgb = col
            r.line.fill.background()
        add_textbox(slide, x + 0.20, 4.42, 2.46, 0.28, f"{s['Pass']} Pass  ·  {s['Fail']} Fail  ·  {s['Not Executed']} NE", size=10.5, color=C_MUTED)

        add_card(slide, x + 0.18, 4.92, 2.50, 1.00, fill=C_WHITE, border=C_BORDER, radius=0.09)
        add_textbox(slide, x + 0.32, 5.02, 2.22, 0.28, f"BUG PHỤ TRÁCH: {b['total']}", size=11.5, bold=True, color=C_TITLE)
        add_pill(slide, x + 0.32, 5.40, 0.66, 0.32, f"{b['High']} H", fill=C_RED, size=10)
        add_pill(slide, x + 1.08, 5.40, 0.66, 0.32, f"{b['Medium']} M", fill=C_GOLD, size=10)
        add_pill(slide, x + 1.84, 5.40, 0.68, 0.32, f"{b['Low']} L", fill=C_TINT, color=C_PRIMARY, size=10)

    add_takeaway_banner(slide, "Hoàng Nam (khu QL) phát hiện nhiều nhất 22 Bug; Đoàn Huy (NH + SX) đạt tỷ lệ Pass cao nhất 82,1%.", y=6.36)
    add_notes(slide, (
        "Thay vì chia việc chồng chéo, nhóm ánh xạ 4 thành viên vào 6 Component độc lập. "
        "Mỗi thẻ thể hiện rõ khối lượng 91 đến 103 ca, thanh tỷ lệ Pass/Fail/Not Executed và cơ cấu Bug High/Medium/Low của từng người. "
        "Trên Zephyr, trường owner và executedById gán theo đúng phân công này, đồng thời ghi rõ minh bạch bộ tự động chạy qua một tài khoản đẩy API."
    ))


def build_slide_08(slide: Slide, d: ProjectSummary) -> None:
    """Slide 08: Soft Sage Canvas — Luồng thiết kế test case (nguồn yêu cầu -> kiểm tự động -> 391 ca)."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_SAGE_BG)
    add_chrome(slide, "PHẦN 2 · THIẾT KẾ TEST CASE", f"{d.n_tc} test case phủ 100% SRS", "Mỗi ca truy vết tới mục SRS, được kiểm tự động về cấu trúc, độ phủ và chống bịa câu mong đợi", 8)

    slide.shapes.add_picture(str(ASSET_DIR / "thiet_ke_test_case.png"), Inches(0.58), Inches(1.66), width=Inches(12.16))

    chips = [
        ("check_green", "Phủ đủ 100% đích", "25/25 UC · 380 mục MF/AF/EX · 78 màn · 65 câu hỏi mở"),
        ("shield_red", "Chống bịa câu mong đợi", "Mọi chuỗi trong ngoặc kép phải có nguyên văn trong SRS/mã app"),
        ("award_gold", "Ưu tiên tự động hóa", f"{d.n_auto} ca chạy bằng Maestro, {d.n_tay} ca chạy tay, {d.n_khong_chay} ca ghi rõ lý do không chạy"),
    ]
    for idx, (ico, head, desc) in enumerate(chips):
        x = 0.58 + idx * 4.12
        add_card(slide, x, 5.56, 3.92, 1.24, fill=C_WHITE, border=C_BORDER, radius=0.09, shadow=True)
        add_icon(slide, ico, x + 0.16, 5.74, 0.44)
        add_textbox(slide, x + 0.72, 5.70, 3.05, 0.30, head, size=13, bold=True, color=C_TITLE)
        add_textbox(slide, x + 0.72, 6.04, 3.05, 0.66, desc, size=11, color=C_BODY)

    add_notes(slide, (
        f"Bộ vòng 1 gồm {d.n_tc} test case chia theo 6 khu, mỗi khu một tệp YAML làm nguồn chuẩn. "
        "Script testcase.py kiểm từng ca: cấu trúc, tham chiếu tới UC, mục SRS, màn và câu hỏi mở, độ phủ đủ 380 mục MF/AF/EX, 78 màn, 65 câu hỏi mở, 23 mục chung, và mỗi khu có ca Security, Permission, Network. "
        "Luật chống bịa đối chiếu từng chuỗi mong đợi với SRS hoặc mã app, nên không có câu thông báo nào do nhóm tự nghĩ ra."
    ))
