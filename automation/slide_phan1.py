#!/usr/bin/env python3
"""Nội dung Slide 01 đến Slide 10 thiết kế đa dạng bố cục, nhịp màu và đồ họa trực quan."""
from __future__ import annotations

from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.slide import Slide
from pptx.util import Inches

from do_hoa_slide import ASSET_DIR
from du_lieu_trinh_bay import KHU_ORDER, OWNERS, ProjectSummary, fmt_num
from pptx_khung import (
    C_ACCENT,
    C_BODY,
    C_BORDER,
    C_CARD,
    C_DARK_BDR,
    C_DARK_CARD,
    C_GOLD,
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
    add_native_bar_chart,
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

    # 2x2 thẻ KPI nổi bên phải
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
        "Bài thuyết trình tập trung vào 4 câu hỏi: nhóm đã làm như nào, tại sao chọn công cụ và quy trình này, bằng chứng thật trên Android và Jira, cùng bài học và khuyến nghị."
    ))


def build_slide_02(slide: Slide, d: ProjectSummary) -> None:
    """Slide 02: Split Two-Tone — Trái Deep Pine (Phán quyết & Phạm vi), Phải 5 thẻ rủi ro High."""
    clear_all_shapes(slide)
    add_split_left(slide, width=4.65)

    add_pill(slide, 0.52, 0.48, 2.25, 0.30, "PHẦN 1 · BỐI CẢNH", fill=C_DARK_CARD, color=C_GOLD_LIGHT, size=9.5, border=C_DARK_BDR)
    add_icon(slide, "shield_red", 0.52, 1.00, 0.64)
    add_textbox(slide, 0.52, 1.76, 3.68, 1.15, "CHƯA ĐẠT\n(NO-GO)", size=34, bold=True, color=C_WHITE)
    add_textbox(slide, 0.52, 3.12, 3.68, 0.85, f"Dù {fmt_num(d.pass_rate_run)}% ca đã chạy đạt Pass, {d.bugs_high} lỗi mức High trực tiếp chặn phát hành công khai.", size=13.5, color=C_MINT)

    # Khối phạm vi gọn trong cột trái
    add_card(slide, 0.52, 4.18, 3.62, 2.45, fill=C_DARK_CARD, border=C_DARK_BDR, radius=0.08)
    add_textbox(slide, 0.72, 4.35, 3.22, 0.30, "PHẠM VI KIỂM THỬ ĐỘC LẬP", size=10.5, bold=True, color=C_GOLD_LIGHT)
    add_textbox(slide, 0.72, 4.72, 3.22, 1.75, [
        "78 màn hình · 25 Use Case SRS",
        "4 vai trò: Khách, Nông hộ, HTX, Nền tảng",
        f"SUT chỉ đọc tại commit {d.sut_commit}",
        "Thước đo chuẩn: docs/srs/srs.md",
    ], size=12.5, color=C_WHITE, space_after=8)

    # Cột phải: 5 thẻ Bug High rõ ràng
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
    """Slide 03: Soft Sage Canvas — Trái vòng đo Donut 72,8%, Phải 2x2 thẻ KPI có icon + thanh tỷ lệ."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_SAGE_BG)
    add_chrome(slide, "PHẦN 1 · TỔNG QUAN", "Bức tranh thực thi Vòng 1", "Số liệu đọc trực tiếp từ nguồn chuẩn, khớp 100% với Zephyr Cycle TXNS-R1 và Dashboard 10034", 3)

    # Thẻ lớn bên trái chứa biểu đồ Donut
    add_card(slide, 0.58, 1.65, 4.15, 3.70, fill=C_WHITE, border=C_BORDER, radius=0.06, shadow=True)
    add_textbox(slide, 0.80, 1.82, 3.70, 0.32, "TỶ LỆ ĐẠT TRÊN BỘ TỰ ĐỘNG", size=11, bold=True, color=C_PRIMARY, align=PP_ALIGN.CENTER)
    slide.shapes.add_picture(str(ASSET_DIR / "kpi_donut_pass.png"), Inches(0.82), Inches(2.15), width=Inches(3.65))

    # 2x2 thẻ KPI bên phải có icon tròn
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

    # Thanh trạng thái 391 ca
    bar_x, bar_y, bar_w, bar_h = 0.58, 5.62, 12.15, 0.54
    w_pass = bar_w * d.n_pass / d.n_tc
    w_fail = bar_w * d.n_fail / d.n_tc
    w_ne = bar_w - w_pass - w_fail
    for sx, sw, col, txt in (
        (bar_x, w_pass, C_PRIMARY, f"Pass: {d.n_pass} ({fmt_num(d.pass_rate_all)}%)"),
        (bar_x + w_pass, w_fail, C_RED, f"Fail: {d.n_fail} ({fmt_num(d.n_fail*100/d.n_tc)}%)"),
        (bar_x + w_pass + w_fail, w_ne, C_GRAY_BAR, f"Not Executed: {d.n_ne} ({fmt_num(d.n_ne*100/d.n_tc)}%)"),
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


def build_slide_04(slide: Slide, d: ProjectSummary) -> None:
    """Slide 04: Dark Stage Showcase — Sơ đồ lộ trình 7 bước kết nối trực quan."""
    clear_all_shapes(slide)
    add_full_bg(slide, "bg_dark_stage.jpg")
    add_chrome(slide, "PHẦN 2 · LÀM NHƯ NÀO", "Quy trình 7 bước khép kín bằng tự động hóa", "Mọi bước đều có script sinh dữ liệu và chốt bằng cổng đối chiếu --kiem đạt 0 chỗ lệch", 4, dark=True)

    slide.shapes.add_picture(str(ASSET_DIR / "pipeline_7_steps.png"), Inches(0.55), Inches(1.66), width=Inches(12.23))
    add_takeaway_banner(slide, "Điểm mạnh cốt lõi: giảng viên có thể chạy lại từng lệnh kiểm chứng để xác minh 0 sai lệch trên dữ liệu thật.", y=6.34, dark=True)

    add_notes(slide, (
        "Nhóm tổ chức dự án thành 7 bước nối tiếp bằng 12 script Python thay vì làm rời rạc bằng Excel. "
        "Hàng trên là 4 bước chuẩn bị: thử nghiệm công cụ, trích yêu cầu SRS, thiết kế test case phủ đủ SRS, dựng Jira và Zephyr qua API. "
        "Hàng dưới là 3 bước thực thi: chạy 261 flow Maestro, đẩy 56 Bug cùng 391 execution, và dựng Dashboard 13 gadget kèm 3 định dạng báo cáo."
    ))


def build_slide_05(slide: Slide, d: ProjectSummary) -> None:
    """Slide 05: Soft Sage Canvas — 4 thẻ hồ sơ thành viên có avatar, thanh tiến độ và huy hiệu Bug."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_SAGE_BG)
    add_chrome(slide, "PHẦN 2 · TỔ CHỨC NHÓM", "Phân công 4 thành viên theo 6 Component", "Tải đồng đều 91 đến 103 ca mỗi người, gắn nhất quán trên 26 Story, 56 Bug và 391 Test Case", 5)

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

        add_card(slide, x, 1.72, card_w, 4.42, fill=C_WHITE, border=C_BORDER, radius=0.07, shadow=True)
        add_circle_avatar(slide, x + 0.20, 1.94, 0.62, init, av_col)
        add_textbox(slide, x + 0.94, 1.94, 1.78, 0.34, ow, size=16.5, bold=True, color=C_TITLE)
        add_pill(slide, x + 0.94, 2.30, 1.50, 0.26, comp, fill=C_TINT, color=C_PRIMARY, size=9.5)
        add_textbox(slide, x + 0.20, 2.74, 2.46, 0.32, desc, size=11.5, color=C_MUTED)

        # Số ca lớn + tỷ lệ Pass
        add_textbox(slide, x + 0.20, 3.16, 1.25, 0.58, str(s["total"]), size=34, bold=True, color=C_TITLE)
        add_textbox(slide, x + 0.20, 3.74, 1.25, 0.26, "Test Case", size=10.5, color=C_MUTED)
        add_pill(slide, x + 1.48, 3.28, 1.18, 0.36, f"{pr}% Pass", fill=C_TINT, color=C_PRIMARY, size=11)

        # Thanh tiến độ mini Pass / Fail / NE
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

        # Khối Bug cuối thẻ
        add_card(slide, x + 0.18, 4.92, 2.50, 1.00, fill=C_CARD, border=C_BORDER, radius=0.09)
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


def build_slide_06(slide: Slide, d: ProjectSummary) -> None:
    """Slide 06: Pure White Canvas — Luồng thiết kế test case (nguồn yêu cầu → kiểm tự động → 391 ca) + 3 thẻ bảo chứng."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_WHITE)
    add_chrome(slide, "PHẦN 2 · THIẾT KẾ TEST CASE", f"{d.n_tc} test case phủ 100% SRS", "Mỗi ca truy vết tới mục SRS, được kiểm tự động về cấu trúc, độ phủ và chống bịa câu mong đợi", 6)

    slide.shapes.add_picture(str(ASSET_DIR / "thiet_ke_test_case.png"), Inches(0.58), Inches(1.66), width=Inches(12.16))

    chips = [
        ("check_green", "Phủ đủ 100% đích", "25/25 UC · 380 mục MF/AF/EX · 78 màn · 65 câu hỏi mở"),
        ("shield_red", "Chống bịa câu mong đợi", "Mọi chuỗi trong ngoặc kép phải có nguyên văn trong SRS/mã app"),
        ("award_gold", "Ưu tiên tự động hóa", f"{d.n_auto} ca chạy bằng Maestro, {d.n_tay} ca chạy tay, {d.n_khong_chay} ca ghi rõ lý do không chạy"),
    ]
    for idx, (ico, head, desc) in enumerate(chips):
        x = 0.58 + idx * 4.12
        add_card(slide, x, 5.56, 3.92, 1.24, fill=C_SAGE_BG, border=C_BORDER, radius=0.09)
        add_icon(slide, ico, x + 0.16, 5.74, 0.44)
        add_textbox(slide, x + 0.72, 5.70, 3.05, 0.30, head, size=13, bold=True, color=C_TITLE)
        add_textbox(slide, x + 0.72, 6.04, 3.05, 0.66, desc, size=11, color=C_BODY)

    add_notes(slide, (
        f"Bộ vòng 1 gồm {d.n_tc} test case chia theo 6 khu, mỗi khu một tệp YAML làm nguồn chuẩn. "
        "Script testcase.py kiểm từng ca: cấu trúc, tham chiếu tới UC, mục SRS, màn và câu hỏi mở, độ phủ đủ 380 mục MF/AF/EX, 78 màn, 65 câu hỏi mở, 23 mục chung, và mỗi khu có ca Security, Permission, Network. "
        "Luật chống bịa đối chiếu từng chuỗi mong đợi với SRS hoặc mã app, nên không có câu thông báo nào do nhóm tự nghĩ ra."
    ))


def build_slide_07(slide: Slide, d: ProjectSummary) -> None:
    """Slide 07: Soft Sage Canvas — 2x2 Thẻ đối chiếu (Battlecards) 'Tại sao chọn X thay vì Y'."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_SAGE_BG)
    add_chrome(slide, "PHẦN 3 · TẠI SAO CHỌN", "Tại sao chọn công cụ và môi trường này?", "Bốn quyết định kỹ thuật chốt bằng đo đạc thực tế ngay ở Bước 1 (Prototype)", 7)

    cards = [
        (0.58, 1.68, "phone_green", "TỰ ĐỘNG HÓA MOBILE", "Maestro 2.13.0", "adb / Appium", "adb input text từ chối tiếng Việt có dấu. Maestro gõ nguyên văn xanh 2/2 lần (40s/lần), YAML gọn."),
        (6.82, 1.68, "database_green", "MÔI TRƯỜNG MÁY CHỦ", "Cô lập (verify-agritrace)", "Server demo chung", "CSDL sạch mỗi run, có hộp thư OTP giả và PUT /dev/clock để thử ngày biên hết cách ly."),
        (0.58, 4.02, "target_green", "THIẾT BỊ CHẠY", "Android 11 (320x640)", "Nhiều máy thật", "Dễ tái lập 261 flow; khổ màn nhỏ 320x640 giúp lộ sớm lỗi bàn phím che nút bấm."),
        (6.82, 4.02, "zap_gold", "DỰNG TIỀN ĐIỀU KIỆN", "Script api.js nội bộ", "Tạo tay qua UI", "Ghim đồng hồ, chuyển thửa, lấy OTP tức thì; vẫn giữ thao tác UI cho bước cần chứng minh."),
    ]
    for cx, cy, ico, tag, pick, rej, why in cards:
        add_card(slide, cx, cy, 5.92, 2.12, fill=C_WHITE, border=C_BORDER, radius=0.07, shadow=True)
        add_icon(slide, ico, cx + 0.22, cy + 0.22, 0.50)
        add_textbox(slide, cx + 0.86, cy + 0.20, 4.85, 0.26, tag, size=10, bold=True, color=C_MUTED)
        add_pill(slide, cx + 0.86, cy + 0.50, 2.55, 0.34, f"✓  {pick}", fill=C_PRIMARY, size=11)
        add_pill(slide, cx + 3.52, cy + 0.50, 2.18, 0.34, f"✕  {rej}", fill=C_RED_BG, color=C_RED, size=10.5, border=C_RED)
        add_textbox(slide, cx + 0.24, cy + 1.04, 5.44, 0.92, why, size=12.5, color=C_BODY)

    add_takeaway_banner(slide, "Kiểm chứng công cụ bằng lát dọc nhỏ ở Bước 1 giúp nhóm tránh bẫy gõ tiếng Việt và rò rỉ dữ liệu.", y=6.36)
    add_notes(slide, (
        "Mọi công cụ đều được chọn dựa trên bằng chứng đo thật ở Bước 1. "
        "Maestro thắng adb và Appium vì nhập được tiếng Việt có dấu xanh 2 lần liên tiếp và kiểm lại bằng uiautomator khớp hoàn toàn. "
        "Môi trường cô lập verify-agritrace vượt trội máy chủ demo chung vì cho phép đặt lại CSDL trống, đọc hộp thư OTP giả và chỉnh đồng hồ máy chủ qua /dev/clock."
    ))


def build_slide_08(slide: Slide, d: ProjectSummary) -> None:
    """Slide 08: Pure White Canvas — 3 Cột trụ quản trị kiểm thử (Governance Pillars)."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_WHITE)
    add_chrome(slide, "PHẦN 3 · TẠI SAO CHỌN", "Ba trụ cột quản trị và kỷ luật kiểm thử", "Giữ tính khách quan độc lập, truy vết hai chiều chặt và minh bạch tuyệt đối số liệu", 8)

    pillars = [
        ("01", "target_green", "SRS là thước đo chuẩn", "Đối chiếu trực tiếp docs/srs/srs.md, không hợp thức hóa các mục mobile tự làm thiếu hoặc chưa làm.", "Phát hiện 25 mục SRS thiếu đối chiếu & 1 lỗi cộng sai tài liệu SUT."),
        ("02", "layers_green", "Jira Classic + Zephyr API", "Dùng dự án Company-managed (TXNS) để tương thích đủ 13 gadget. Đẩy API giữ nguyên liên kết Coverage và estimate.", "Khắc phục hạn chế mất liên kết khi nhập tay CSV; --kiem báo 0 lệch."),
        ("03", "lock_green", "Trung thực 130 ca NE", "Không điền Pass cho 108 ca tay chưa chạy và 22 ca bỏ hoặc hạ tầng. Mọi Pass/Fail đều có ảnh chụp đối chứng.", "Tách 2 kho mã độc lập, SUT chỉ đọc tại commit 0f65843."),
    ]
    for idx, (num, ico, title, desc, proof) in enumerate(pillars):
        x = 0.58 + idx * 4.14
        add_card(slide, x, 1.72, 3.88, 4.46, fill=C_SAGE_BG, border=C_BORDER, radius=0.07, shadow=True)
        add_icon(slide, ico, x + 0.24, 1.96, 0.56)
        add_textbox(slide, x + 3.00, 1.98, 0.65, 0.50, num, size=24, bold=True, color=C_BORDER, align=PP_ALIGN.RIGHT)
        add_textbox(slide, x + 0.24, 2.72, 3.40, 0.42, title, size=17.5, bold=True, color=C_TITLE)
        add_textbox(slide, x + 0.24, 3.22, 3.40, 1.55, desc, size=13, color=C_BODY)
        # Hộp minh chứng đáy cột
        add_card(slide, x + 0.20, 4.94, 3.48, 1.04, fill=C_WHITE, border=C_BORDER, radius=0.08)
        add_textbox(slide, x + 0.34, 5.04, 3.20, 0.86, proof, size=11.5, bold=True, color=C_PRIMARY, valign=MSO_ANCHOR.MIDDLE)

    add_takeaway_banner(slide, "Minh bạch ranh giới đã kiểm và chưa kiểm tạo độ tin cậy cao hơn việc tô hồng tỷ lệ Pass.", y=6.38)
    add_notes(slide, (
        "Về quản trị quy trình, nhóm giữ vững ba nguyên tắc. "
        "Một là lấy SRS làm oracle duy nhất thay vì nghe theo hành vi app. "
        "Hai là dựng Jira Company-managed TXNS và đồng bộ hoàn toàn qua REST API để giữ trọn liên kết truy vết và tái kiểm tra tự động. "
        "Ba là trung thực với 130 ca Not Executed và tách hẳn 2 kho mã để không bao giờ can thiệp vào SUT."
    ))


def build_slide_09(slide: Slide, d: ProjectSummary) -> None:
    """Slide 09: Split Two-Tone — Trái Deep Pine (Thách thức 261 flow), Phải 3 lớp lá chắn chống flakiness."""
    clear_all_shapes(slide)
    add_split_left(slide, width=4.45)

    add_pill(slide, 0.48, 0.48, 2.50, 0.30, "PHẦN 2 · TỰ ĐỘNG HÓA", fill=C_DARK_CARD, color=C_GOLD_LIGHT, size=9.5, border=C_DARK_BDR)
    add_icon(slide, "zap_gold", 0.48, 1.06, 0.64)
    add_textbox(slide, 0.48, 1.88, 3.55, 1.15, "Chạy ổn định\n261 flow", size=34, bold=True, color=C_WHITE)
    add_textbox(slide, 0.48, 3.22, 3.55, 1.00, "Runner chay_ca.py bảo vệ kết quả trên một Android 11 emulator duy nhất bằng 3 lớp kiểm soát.", size=13.5, color=C_MINT)

    add_card(slide, 0.48, 4.55, 3.48, 1.95, fill=C_DARK_CARD, border=C_DARK_BDR, radius=0.08)
    add_textbox(slide, 0.68, 4.72, 3.08, 0.30, "KẾT QUẢ KIỂM CHỨNG", size=10.5, bold=True, color=C_GOLD_LIGHT)
    add_textbox(slide, 0.68, 5.08, 3.08, 1.30, [
        "261/261 flow đạt chuẩn lint",
        "0 lỗi rò rỉ phiên đăng nhập",
        "71/71 ca Fail tái hiện 100%",
    ], size=13, bold=True, color=C_WHITE, space_after=8)

    add_textbox(slide, 4.88, 0.45, 7.88, 0.46, "Ba lớp chống lỗi vặt trong chay_ca.py", size=23, bold=True, color=C_TITLE)
    add_textbox(slide, 4.88, 0.96, 7.88, 0.32, "Tách biệt tuyệt đối giữa lỗi kịch bản tự động và lỗi thật của sản phẩm", size=13, color=C_MUTED)

    layers = [
        ("01", "lock_green", "Cô lập phiên & Tiền điều kiện", "Mở đầu bằng dang-xuat-sach.yaml (xóa SecureStore, đóng menu Expo Go), nhảy thẳng màn bằng deep link và dựng dữ liệu qua api.js."),
        ("02", "filter_green", "Lint thước đo & Tự chạy lại", "Chặn chạy nếu chuỗi assertVisible lệch nguyên văn mong_doi của ca. Chạy tuần tự cả khu; ca đỏ tự chạy lại 1 lần để loại nhiễu."),
        ("03", "check_green", "Dọn sạch & Lưu chứng cứ", "Hook onFlowComplete trả lại /dev/clock, thuốc và thửa dù flow đỏ. Lưu ảnh PNG mọi ca và giữ logcat cho ca Fail để xem mắt."),
    ]
    for idx, (num, ico, head, body) in enumerate(layers):
        y = 1.56 + idx * 1.72
        add_card(slide, 4.88, y, 7.88, 1.50, fill=C_WHITE, border=C_BORDER, radius=0.08, shadow=True)
        add_icon(slide, ico, 5.10, y + 0.44, 0.56)
        add_pill(slide, 5.84, y + 0.18, 0.62, 0.26, f"LỚP {num}", fill=C_TINT, color=C_PRIMARY, size=9)
        add_textbox(slide, 6.56, y + 0.14, 5.95, 0.34, head, size=16, bold=True, color=C_TITLE)
        add_textbox(slide, 5.84, y + 0.54, 6.72, 0.84, body, size=12.5, color=C_BODY)

    add_footer(slide, 9, split_left=4.45)
    add_notes(slide, (
        "Chạy hàng trăm flow UI trên một emulator rất dễ gặp fail giả do dính phiên đăng nhập hoặc dữ liệu chưa dọn. "
        "Nhóm xây dựng 3 lớp phòng vệ trong runner chay_ca.py: cô lập phiên sạch trước mỗi ca, lint tự động bắt buộc chuỗi assertVisible khớp nguyên văn mong đợi SRS, "
        "và hook onFlowComplete trả lại dữ liệu dùng chung ngay cả khi flow Fail."
    ))


def build_slide_10(slide: Slide, d: ProjectSummary) -> None:
    """Slide 10: Pure White Canvas — Biểu đồ cột chồng 6 Component + 2 thẻ phân tích nổi bật."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_WHITE)
    add_chrome(slide, "PHẦN 4 · KẾT QUẢ", "Kết quả thực thi theo 6 Component và 10 loại kiểm thử", "Phân bổ Pass, Fail và Not Executed trên từng khu vực nghiệp vụ (tổng 391 ca)", 10)

    add_card(slide, 0.58, 1.66, 8.02, 4.52, fill=C_SAGE_BG, border=C_BORDER, radius=0.05)
    add_textbox(slide, 0.80, 1.80, 7.50, 0.32, "Trạng thái thực thi trên 6 Component", size=14, bold=True, color=C_TITLE)
    cats = list(KHU_ORDER)
    add_native_bar_chart(
        slide, 0.72, 2.16, 7.74, 3.92,
        chart_type=XL_CHART_TYPE.COLUMN_STACKED,
        categories=cats,
        series=[
            ("Pass", [d.by_khu[k]["Pass"] for k in cats], C_PRIMARY),
            ("Fail", [d.by_khu[k]["Fail"] for k in cats], C_RED),
            ("Not Executed", [d.by_khu[k]["Not Executed"] for k in cats], C_GRAY_BAR),
        ],
        title="",
        stacked=True,
        max_val=120,
        major_unit=20,
    )

    # Cột phải: 2 thẻ phân tích màu sắc rõ
    add_card(slide, 8.84, 1.66, 3.90, 2.02, fill=C_RED_BG, border=C_RED, radius=0.07)
    add_icon(slide, "bug_red", 9.04, 1.84, 0.44)
    add_textbox(slide, 9.60, 1.88, 2.95, 0.34, "Điểm nóng khu QL & CK-XT", size=14.5, bold=True, color=C_RED)
    add_textbox(slide, 9.04, 2.38, 3.50, 1.15, [
        "QL: 28/77 ca Fail (Pass 63,6%).",
        "CK-XT: 17/66 ca Fail (Pass 74,2%).",
        "Hai khu chiếm 45/71 ca Fail (63,4%).",
    ], size=12, color=C_BODY, space_after=6)

    add_card(slide, 8.84, 3.88, 3.90, 2.30, fill=C_SAGE_BG, border=C_BORDER, radius=0.07)
    add_textbox(slide, 9.04, 4.04, 3.50, 0.30, "PHỦ ĐỦ 10 LOẠI KIỂM THỬ", size=11, bold=True, color=C_PRIMARY)
    # Lưới 2x5 pill gọn cho 10 loại kiểm thử
    for idx, (tname, cnt) in enumerate(d.by_type[:10]):
        col = idx % 2
        row = idx // 2
        add_pill(slide, 9.02 + col * 1.80, 4.42 + row * 0.33, 1.70, 0.27, f"{tname}: {cnt}", fill=C_WHITE, color=C_TITLE, size=9.5, border=C_BORDER)

    add_takeaway_banner(slide, "Bộ 391 ca phủ cả chức năng lẫn phi chức năng (34 Network, 23 Security, 22 Permission, 22 Usability).", y=6.36)
    add_notes(slide, (
        "Biểu đồ cột chồng cho thấy rõ mật độ Fail tập trung mạnh nhất ở khu QL (28 ca) và CK-XT (17 ca), chiếm 63,4% tổng số ca Fail. "
        "Ở cột phải, 391 ca không chỉ là Positive và Negative mà còn bao phủ 8 loại kiểm thử phi chức năng và biên như Network, Security, Permission, Usability và Boundary."
    ))
