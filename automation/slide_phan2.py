#!/usr/bin/env python3
"""Nội dung Slide 11 đến Slide 20: Effort, Bug, Showcase điện thoại thật, Browser Jira, Bài học, Kết luận."""
from __future__ import annotations

from pptx.enum.chart import XL_CHART_TYPE
from pptx.slide import Slide

from du_lieu_trinh_bay import (
    JIRA_PLACEHOLDERS,
    KHU_ORDER,
    OWNERS,
    ProjectSummary,
    find_jira_screenshot,
    fmt_hrs,
    fmt_min,
    fmt_num,
    resolve_bug_image,
)
from pptx_khung import (
    C_ACCENT,
    C_BODY,
    C_BORDER,
    C_DARK_BDR,
    C_DARK_CARD,
    C_GOLD,
    C_GOLD_BG,
    C_GOLD_LIGHT,
    C_MINT,
    C_MUTED,
    C_PRIMARY,
    C_RED,
    C_SAGE_BG,
    C_TINT,
    C_TITLE,
    C_WHITE,
    add_browser_jira_slot,
    add_card,
    add_chrome,
    add_footer,
    add_full_bg,
    add_icon,
    add_native_bar_chart,
    add_notes,
    add_phone_mockup,
    add_pill,
    add_split_left,
    add_takeaway_banner,
    add_textbox,
    clear_all_shapes,
    set_slide_bg,
)


def build_slide_11(slide: Slide, d: ProjectSummary) -> None:
    """Slide 11: Soft Sage Canvas — Biểu đồ Effort gốc + Thẻ nổi bật màu Vàng thu hoạch (4,4x)."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_SAGE_BG)
    add_chrome(slide, "PHẦN 4 · HIỆU QUẢ", "Hiệu quả tự động hóa: Effort ước lượng và thực tế", "So sánh ước lượng thủ công 261 ca tự động với thời gian máy Maestro đo thật (phút)", 11)

    add_card(slide, 0.58, 1.66, 8.02, 4.52, fill=C_WHITE, border=C_BORDER, radius=0.05, shadow=True)
    est_run_mins = [round(d.by_owner[ow]["est_run_ms"] / 60_000, 1) for ow in OWNERS]
    act_mins = [round(d.by_owner[ow]["act_ms"] / 60_000, 1) for ow in OWNERS]
    add_native_bar_chart(
        slide, 0.72, 1.80, 7.74, 4.24,
        chart_type=XL_CHART_TYPE.COLUMN_CLUSTERED,
        categories=OWNERS,
        series=[
            ("Ước lượng 261 ca (phút)", est_run_mins, C_ACCENT),
            ("Thực tế Maestro (phút)", act_mins, C_PRIMARY),
        ],
        title="Effort 261 ca tự động theo từng thành viên (phút)",
        number_format="0.0",
        max_val=260,
        major_unit=50,
    )

    speedup = d.est_run_ms / d.act_ms
    add_card(slide, 8.84, 1.66, 3.90, 2.22, fill=C_GOLD_BG, border=C_GOLD, radius=0.07, shadow=True)
    add_icon(slide, "clock_gold", 12.04, 1.84, 0.48)
    add_textbox(slide, 9.04, 1.80, 2.90, 0.78, f"{fmt_num(speedup)}x", size=44, bold=True, color=C_GOLD)
    add_textbox(slide, 9.04, 2.64, 3.50, 0.34, "Nhanh hơn khi chạy lặp hồi quy", size=14, bold=True, color=C_TITLE)
    add_textbox(slide, 9.04, 3.04, 3.50, 0.68, f"{fmt_min(d.act_ms)} phút ({fmt_hrs(d.act_ms)} giờ) chạy máy so với {fmt_min(d.est_run_ms)} phút ({fmt_hrs(d.est_run_ms)} giờ) ước lượng.", size=12, color=C_BODY)

    add_card(slide, 8.84, 4.10, 3.90, 2.08, fill=C_WHITE, border=C_BORDER, radius=0.07, shadow=True)
    add_textbox(slide, 9.04, 4.26, 3.50, 0.30, "LƯU Ý MINH BẠCH PHẠM VI ĐO", size=10.5, bold=True, color=C_PRIMARY)
    add_textbox(slide, 9.04, 4.62, 3.50, 1.40, [
        f"Ước lượng đủ 391 ca: {fmt_min(d.est_all_ms)} phút ({fmt_hrs(d.est_all_ms)} giờ).",
        "179,8 phút chỉ tính giờ máy chạy flow, chưa gồm công viết flow và soát ảnh.",
    ], size=12, color=C_BODY, space_after=8)

    add_takeaway_banner(slide, "Giá trị lớn nhất phát huy ở Vòng 2: chạy lại toàn bộ 261 ca hồi quy chỉ tốn khoảng 3 giờ máy.", y=6.36)
    add_notes(slide, (
        "Thời gian chạy thật của 261 flow Maestro chỉ mất 179,8 phút (3 giờ máy), nhanh gấp 4,4 lần so với 783 phút ước lượng thủ công. "
        "Nhóm nêu rõ phạm vi đo: con số này chưa bao gồm công sức viết flow ban đầu và xem ảnh phân loại Bug, nhưng cho phép chạy hồi quy Vòng 2 gần như không tốn công bấm tay."
    ))


def build_slide_12(slide: Slide, d: ProjectSummary) -> None:
    """Slide 12: Pure White Canvas — 2 thẻ biểu đồ Bug đối xứng + thanh chỉ số tóm tắt."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_WHITE)
    add_chrome(slide, "PHẦN 4 · PHÂN TÍCH LỖI", f"Tổng hợp {d.n_bugs} Bug trên Jira: Mức độ và khu vực", "Quy ước Priority = Severity (High = Major · Medium = Minor · Low = Trivial), trạng thái To Do", 12)

    # Trái: Biểu đồ mức độ nghiêm trọng
    add_card(slide, 0.58, 1.66, 5.92, 4.52, fill=C_SAGE_BG, border=C_BORDER, radius=0.06)
    add_textbox(slide, 0.80, 1.80, 5.48, 0.34, "A. Phân bổ theo mức độ nghiêm trọng", size=14.5, bold=True, color=C_TITLE)
    ch_sev = add_native_bar_chart(
        slide, 0.76, 2.22, 5.56, 3.25,
        chart_type=XL_CHART_TYPE.COLUMN_CLUSTERED,
        categories=["56 Bug Vòng 1"],
        series=[
            ("High (Major)", [d.bugs_high], C_RED),
            ("Medium (Minor)", [d.bugs_medium], C_GOLD),
            ("Low (Trivial)", [d.bugs_low], C_PRIMARY),
        ],
        show_legend=True,
        max_val=50,
        major_unit=10,
    )
    ch_sev.plots[0].overlap = -35
    ch_sev.plots[0].gap_width = 80
    add_textbox(slide, 0.80, 5.54, 5.48, 0.50, f"{d.bugs_high} lỗi High chặn phát hành; {d.bugs_low} lỗi Low chủ yếu lệch câu thông báo hoặc thiếu nút phụ.", size=11.5, color=C_MUTED)

    # Phải: Biểu đồ Bug theo Component
    add_card(slide, 6.82, 1.66, 5.92, 4.52, fill=C_SAGE_BG, border=C_BORDER, radius=0.06)
    add_textbox(slide, 7.04, 1.80, 5.48, 0.34, "B. Mật độ Bug theo 6 Component", size=14.5, bold=True, color=C_TITLE)
    khu_sorted = sorted(KHU_ORDER, key=lambda k: d.bugs_by_khu[k]["total"])
    add_native_bar_chart(
        slide, 7.00, 2.22, 5.56, 3.25,
        chart_type=XL_CHART_TYPE.BAR_CLUSTERED,
        categories=khu_sorted,
        series=[("Bug", [d.bugs_by_khu[k]["total"] for k in khu_sorted], C_PRIMARY)],
        show_legend=False,
        max_val=25,
        major_unit=5,
    )
    top2 = d.bugs_by_khu["QL"]["total"] + d.bugs_by_khu["CK-XT"]["total"]
    add_textbox(slide, 7.04, 5.54, 5.48, 0.50, f"QL ({d.bugs_by_khu['QL']['total']}) và CK-XT ({d.bugs_by_khu['CK-XT']['total']}) chiếm {top2}/{d.n_bugs} Bug ({fmt_num(top2*100/d.n_bugs)}%), tập trung ở luồng tem và tra cứu.", size=11.5, color=C_MUTED)

    add_takeaway_banner(slide, "Ưu tiên sửa dứt điểm 14 Bug mức High và Medium trước khi xử lý 42 Bug Low về câu chữ giao diện.", y=6.36)
    add_notes(slide, (
        "Phân bố 56 Bug cho thấy 5 lỗi High và 9 lỗi Medium là nhóm ưu tiên sửa ngay, còn 42 lỗi Low chủ yếu liên quan tới câu chữ theo SRS và nút thao tác phụ. "
        "Hai khu QL (22 Bug) và CK-XT (16 Bug) chiếm gần 68% tổng lượng lỗi vì tập trung nhiều quy tắc nghiệp vụ phức tạp về tem QR và truy xuất."
    ))


def build_slide_13(slide: Slide, d: ProjectSummary) -> None:
    """Slide 13: Dark Stage Apple-Keynote Phone Showcase — Ảnh chụp thật BUG-01 & BUG-14."""
    clear_all_shapes(slide)
    add_full_bg(slide, "bg_dark_stage.jpg")
    add_chrome(slide, "PHẦN 4 · BẰNG CHỨNG THẬT", "Ví dụ 1: Bug High phía người tiêu dùng", "Ảnh chụp trực tiếp trên Android 11 emulator khi chạy Maestro (khu CK-XT · Bá Bách)", 13, dark=True)

    img01, _ = resolve_bug_image("BUG-01")
    img14, _ = resolve_bug_image("BUG-14")

    items = [
        (0.58, img01, "BUG-01 · TXNS-27", "Kẹt màn Đăng nhập khi mở app", "Chưa đăng nhập mở app rơi thẳng vào 'Đăng nhập', bấm Back thoát ra ngoài.", "SRS (UC_CK_01): Mở thẳng Trang chủ cho khách quét tem QR ngay."),
        (6.82, img14, "BUG-14 · TXNS-40", "Báo 'Tem chính hãng' trước khi kiểm", "Khối 'Tem chính hãng' hiện sẵn ngay trên nút 'Tự kiểm chứng' chưa bấm.", "SRS (UC_CK_03 BR01): Chỉ khẳng định chính hãng sau khi kiểm khớp chữ ký."),
    ]
    for cx, img_p, badge, head, actual, expect in items:
        add_card(slide, cx, 1.66, 5.92, 4.54, fill=C_DARK_CARD, border=C_DARK_BDR, radius=0.07)
        add_phone_mockup(slide, img_p, cx + 0.22, 1.84, 2.08, 4.18)
        add_pill(slide, cx + 2.52, 1.92, 2.05, 0.34, f"HIGH · {badge}", fill=C_RED, size=10.5)
        add_textbox(slide, cx + 2.52, 2.38, 3.18, 0.62, head, size=16.5, bold=True, color=C_WHITE)

        add_textbox(slide, cx + 2.52, 3.16, 3.18, 0.24, "THỰC TẾ TRÊN APP", size=9.5, bold=True, color=C_GOLD_LIGHT)
        add_textbox(slide, cx + 2.52, 3.42, 3.18, 0.96, actual, size=12, color=C_WHITE)

        add_textbox(slide, cx + 2.52, 4.52, 3.18, 0.24, "MONG ĐỢI THEO SRS", size=9.5, bold=True, color=C_MINT)
        add_textbox(slide, cx + 2.52, 4.78, 3.18, 1.05, expect, size=12, color=C_MINT)

    add_takeaway_banner(slide, "Cả hai lỗi chặn trực tiếp trải nghiệm và niềm tin chống hàng giả của người tiêu dùng cuối.", y=6.36, dark=True)
    add_notes(slide, (
        "Hai màn hình điện thoại thật minh họa rõ BUG-01 và BUG-14 ở khu Công khai. "
        "Bên trái: khách mở app bị chặn tại màn Đăng nhập mà không có nút về Trang chủ. "
        "Bên phải: ứng dụng khẳng định đậm 'Tem chính hãng' trước cả khi người dùng bấm nút 'Tự kiểm chứng', kể cả khi tra cứu bằng mã gõ tay không có chữ ký số."
    ))


def build_slide_14(slide: Slide, d: ProjectSummary) -> None:
    """Slide 14: Soft Sage Canvas — 3 khung điện thoại thật cho BUG-17, BUG-30, BUG-48."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_SAGE_BG)
    add_chrome(slide, "PHẦN 4 · BẰNG CHỨNG THẬT", "Ví dụ 2: Bug High kỹ thuật và an toàn thực phẩm", "Ảnh chụp thật ở khu Nông hộ (NH), Nền tảng (QT-NT) và Lô & Tem (QL)", 14)

    cols = [
        (0.58, resolve_bug_image("BUG-17")[0], "BUG-17 · TXNS-43", "NH", "Mất cảnh báo cách ly (React Native)", "Hộp lỗi '<Text>' che chân màn và làm biến mất ngày hết cách ly thuốc."),
        (4.74, resolve_bug_image("BUG-30")[0], "BUG-30 · TXNS-56", "QT-NT", "Sập API HTTP 500 hồ sơ đơn vị", "Mở đơn vị đã xử lý ném IllegalStateException đổi tenant trong giao dịch."),
        (8.90, resolve_bug_image("BUG-48")[0], "BUG-48 · TXNS-74", "QL", "Lọt kích hoạt tem thửa cách ly", "Đợt #T-0010 gắn P-2026-0002 vẫn báo 'Đã kích hoạt tem.' dù thửa A-05 vi phạm."),
    ]
    for cx, img_p, badge, khu, head, cap in cols:
        add_card(slide, cx, 1.62, 3.84, 4.58, fill=C_WHITE, border=C_BORDER, radius=0.07, shadow=True)
        add_pill(slide, cx + 0.18, 1.78, 1.85, 0.30, badge, fill=C_RED, size=10)
        add_pill(slide, cx + 2.12, 1.78, 0.82, 0.30, khu, fill=C_TINT, color=C_PRIMARY, size=9.5)
        add_textbox(slide, cx + 0.18, 2.16, 3.48, 0.36, head, size=13.5, bold=True, color=C_TITLE)
        add_phone_mockup(slide, img_p, cx + 1.18, 2.56, 1.48, 2.74)
        add_textbox(slide, cx + 0.18, 5.40, 3.48, 0.68, cap, size=11, color=C_BODY)

    add_takeaway_banner(slide, "Kết hợp ảnh chụp UI, uiautomator dump (BUG-17) và api.log (BUG-30) giúp khoanh vùng lỗi tới đúng dòng mã SUT.", y=6.36, alert=True)
    add_notes(slide, (
        "Ba lỗi High tiếp theo nằm ở các khu nghiệp vụ lõi. "
        "BUG-17 làm mất toàn bộ cảnh báo cách ly của nông hộ và hiện hộp lỗi đỏ React Native ở chân màn. "
        "BUG-30 gây lỗi máy chủ HTTP 500 ngay khi quản trị nền tảng mở chi tiết đơn vị đã duyệt hoặc từ chối. "
        "BUG-48 bỏ lọt kiểm soát an toàn thực phẩm khi vẫn cho kích hoạt tem QR cho lô đóng gói từ thửa đang bị cảnh báo cách ly."
    ))


def build_slide_15(slide: Slide, d: ProjectSummary) -> None:
    """Slide 15: Pure White Canvas — 5 thẻ Bug Medium nổi bật + Khối Vàng 'Điểm mở'."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_WHITE)
    add_chrome(slide, "PHẦN 4 · LỖI NGHIỆP VỤ & ĐIỂM MỞ", "Ví dụ 3: 5 Bug Medium tiêu biểu và 2 điểm mở", "Các lỗi sai lệch nghiệp vụ cần ưu tiên sau 5 Bug High cùng 2 điểm cần chốt với đội phát triển", 15)

    meds = [
        ("BUG-20 · TXNS-46", "NH", "Liều lượng nhận 0 & chữ", "Không áp EX07 (> 0), sai lệch nhật ký phun thuốc."),
        ("BUG-25 · TXNS-51", "SX", "Đổi vật tư dính nhóm cũ", "Đổi sang Phân bón vẫn lưu nhóm 'Trừ sâu' của thuốc BVTV."),
        ("BUG-45 · TXNS-71", "QL", "Ô tìm kiếm Lô không lọc", "Backend bỏ qua tham số truy vấn q ở danh sách Lô & tem."),
        ("BUG-50 · TXNS-76", "QL", "Từ chối tem thùng SSCC", "Quét nội bộ báo lỗi với URL tem thùng GS1 AI 00 hợp lệ."),
        ("BUG-56 · TXNS-82", "CHUNG", "Audit log thiếu cũ → mới", "Hàm describeDetail bỏ sót giá trị cũ, mới và lý do sửa."),
    ]
    # Cột trái: 3 thẻ Bug Medium; Cột phải: 2 thẻ Bug Medium + 1 thẻ Vàng Điểm mở
    positions = [
        (0.58, 1.66), (0.58, 3.24), (0.58, 4.82),
        (6.82, 1.66), (6.82, 3.24),
    ]
    for (x, y), (badge, khu, head, desc) in zip(positions, meds):
        add_card(slide, x, y, 5.92, 1.38, fill=C_SAGE_BG, border=C_BORDER, radius=0.08)
        add_pill(slide, x + 0.18, y + 0.16, 1.85, 0.28, badge, fill=C_GOLD, size=10)
        add_pill(slide, x + 2.12, y + 0.16, 0.85, 0.28, khu, fill=C_WHITE, color=C_PRIMARY, size=9.5, border=C_BORDER)
        add_textbox(slide, x + 0.18, y + 0.52, 5.54, 0.30, head, size=14.5, bold=True, color=C_TITLE)
        add_textbox(slide, x + 0.18, y + 0.86, 5.54, 0.42, desc, size=12, color=C_BODY)

    # Thẻ Vàng nổi bật: Điểm mở & Lỗi tài liệu SUT (vị trí góc phải dưới)
    add_card(slide, 6.82, 4.82, 5.92, 1.38, fill=C_GOLD_BG, border=C_GOLD, radius=0.08, shadow=True)
    add_icon(slide, "alert_amber", 7.00, 4.98, 0.44)
    add_textbox(slide, 7.56, 4.96, 5.02, 0.30, "2 Điểm mở chờ chốt & 1 lỗi tài liệu SUT", size=13.5, bold=True, color=C_GOLD)
    add_textbox(slide, 7.56, 5.30, 5.02, 0.82, [
        "1. BUG-06: MST 10 hay 13 số · 2. Ngày dd/mm hay dd/MM/yyyy.",
        "3. Lỗi cộng sai bảng SX trong doi-chieu-srs.md (tự phát hiện).",
    ], size=11.5, color=C_BODY, space_after=4)

    add_takeaway_banner(slide, "Nhóm tách bạch lỗi đã chốt với 2 điểm SRS tự mâu thuẫn để hai đội thống nhất trước Vòng 2.", y=6.38)
    add_notes(slide, (
        "Ngoài 5 Bug High, 5 Bug Medium này đều ảnh hưởng trực tiếp đến vận hành hằng ngày: nhập liều thuốc bằng 0, "
        "lưu sai nhóm vật tư, tìm kiếm bị backend bỏ qua, từ chối tem thùng SSCC hợp lệ và mất dấu vết điều chỉnh trên Audit log. "
        "Ở góc phải dưới là hai điểm mở chờ đội phát triển xác nhận cùng lỗi cộng sai trong tài liệu đối chiếu SUT do trich_yeu_cau.py tự bắt được."
    ))


def _build_jira_showcase(
    slide: Slide,
    *,
    page_num: int,
    bg_sage: bool,
    slot_key: str,
    schematic: str,
    title: str,
    subtitle: str,
    card1: tuple[str, str, str],
    card2: tuple[str, str, str],
    takeaway: str,
    notes: str,
) -> None:
    clear_all_shapes(slide)
    set_slide_bg(slide, C_SAGE_BG if bg_sage else C_WHITE)
    add_chrome(slide, "PHẦN 4 · MINH CHỨNG JIRA & ZEPHYR", title, subtitle, page_num)

    slot = JIRA_PLACEHOLDERS[slot_key]
    add_browser_jira_slot(
        slide, find_jira_screenshot(slot_key), 0.58, 1.66, 8.08, 4.52,
        slot_title=slot["title"], url=slot["url"], hint=slot["hint"], schematic=schematic,
    )

    for idx, (ico, head, body) in enumerate((card1, card2)):
        y = 1.66 + idx * 2.36
        add_card(slide, 8.90, y, 3.84, 2.16, fill=C_WHITE if bg_sage else C_SAGE_BG, border=C_BORDER, radius=0.07, shadow=bg_sage)
        add_icon(slide, ico, 9.10, y + 0.20, 0.44)
        add_textbox(slide, 9.66, y + 0.24, 2.92, 0.36, head, size=14.5, bold=True, color=C_TITLE)
        add_textbox(slide, 9.10, y + 0.78, 3.46, 1.24, body, size=12, color=C_BODY)

    add_takeaway_banner(slide, takeaway, y=6.36)
    add_notes(slide, notes)


def build_slide_16(slide: Slide, d: ProjectSummary) -> None:
    """Slide 16: Soft Sage Canvas — Browser Mockup Dashboard 10034."""
    _build_jira_showcase(
        slide,
        page_num=16,
        bg_sage=True,
        slot_key="dashboard",
        schematic="dashboard",
        title="Ví dụ trên Jira: Dashboard TXNS (13 gadget)",
        subtitle="Dựng hoàn toàn bằng jira_dash.py với bố cục BA (67% trái · 33% phải) và 3 màu ngữ nghĩa",
        card1=("layers_green", "Bố cục BA (67% / 33%)", "Cột trái 67% (6 gadget): Bảng điểm TXNS-R1, Bug High, Kết quả 6 Component, Ma trận Bug, Truy vết 26 Story, Danh mục 56 Bug."),
        card2=("check_green", "3 màu ngữ nghĩa · 0 lệch", "Xanh: tiến độ & chất lượng. Đỏ: rủi ro & Bug High. Xám: tra cứu & effort. Cột phải 33% gồm 7 biểu đồ gọn. jira_dash.py --kiem báo 0 lệch."),
        takeaway="Dashboard dựng và đối chiếu hoàn toàn bằng script: jira_dash.py --kiem kiểm lại bố cục, màu và cấu hình bất cứ lúc nào.",
        notes="Dashboard TXNS 10034 gồm 5 gadget Jira và 8 gadget Zephyr, tách rõ hai cột rộng 67% và gọn 33% theo 3 màu ngữ nghĩa. Số trên ảnh khớp báo cáo: 190 Pass, 71 Fail, 130 Not Executed và 56 Bug (5 High, 9 Medium, 42 Low).",
    )


def build_slide_17(slide: Slide, d: ProjectSummary) -> None:
    """Slide 17: Pure White Canvas — Browser Mockup Zephyr Cycle TXNS-R1."""
    _build_jira_showcase(
        slide,
        page_num=17,
        bg_sage=False,
        slot_key="zephyr_cycle",
        schematic="cycle",
        title="Ví dụ trên Zephyr Scale: Plan TXNS-P1 & Cycle TXNS-R1",
        subtitle="Quản lý trọn vòng đời 391 Test Case, 391 Execution và liên kết hai chiều với Jira",
        card1=("target_green", "Đủ 391 Execution", f"Cycle TXNS-R1 ghi nhận {d.n_pass} Pass, {d.n_fail} Fail và {d.n_ne} Not Executed, phân thư mục chuẩn theo 6 Component và 25 UC."),
        card2=("award_gold", "Truy vết 100% tới Bug", "71/71 ca Fail gắn trực tiếp tới mã Bug Jira. Kế thừa đúng estimatedTime, ghi executionTime theo giây đo thật. zephyr_exec.py --kiem báo 0 lệch."),
        takeaway="Mỗi test case trên Zephyr khớp từng trường với YAML nguồn: zephyr_kiem.py đối chiếu 391 ca, 0 chỗ lệch.",
        notes="Test Plan TXNS-P1 gắn Cycle TXNS-R1 chứa đủ 391 execution với liên kết Coverage tới 26 Story và 71 liên kết Bug. Toàn bộ dữ liệu được kiểm chéo bởi zephyr_exec.py --kiem với 0 chỗ lệch.",
    )


def build_slide_18(slide: Slide, d: ProjectSummary) -> None:
    """Slide 18: Soft Sage Canvas — Browser Mockup Chi tiết Issue Bug Jira."""
    _build_jira_showcase(
        slide,
        page_num=18,
        bg_sage=True,
        slot_key="jira_bug",
        schematic="bug",
        title="Ví dụ Bug trên Jira: Chi tiết Issue & 252 bằng chứng",
        subtitle="56 phiếu Bug (TXNS-27 đến TXNS-82) chuẩn hóa bố cục tái hiện kèm ảnh chụp và log gốc",
        card1=("bug_red", "Phiếu Bug chuẩn 7 mục", "Đủ Môi trường, Test case Fail, Bước tái hiện, Thực tế, Mong đợi SRS, Ảnh hưởng và Nguyên nhân nghi ngờ từ mã nguồn SUT."),
        card2=("check_green", "252 tệp đính kèm · 8,25 MB", "Tự đoán MIME type, chống tải trùng. Gắn đủ 56 liên kết Relates tới 26 Story, nhãn BUG-nn, severity-* và Component. jira_bugs.py --kiem báo 0 lệch."),
        takeaway="Đội phát triển có thể đọc thẳng phiếu Jira kèm ảnh và stack trace để sửa lỗi mà không cần hỏi lại.",
        notes="Toàn bộ 56 Bug trên Jira được đẩy tự động từ results/bugs.yaml bằng jira_bugs.py. Mỗi Bug có ảnh bằng chứng đính kèm, liên kết Relates tới Story và phân tích nguyên nhân nghi ngờ giúp rút ngắn thời gian sửa lỗi.",
    )


def build_slide_19(slide: Slide, d: ProjectSummary) -> None:
    """Slide 19: Split Two-Tone — Trái Deep Pine (Đúc kết), Phải lưới 2x2 bài học có icon."""
    clear_all_shapes(slide)
    add_split_left(slide, width=4.35)

    add_pill(slide, 0.46, 0.48, 2.25, 0.30, "PHẦN 5 · BÀI HỌC", fill=C_DARK_CARD, color=C_GOLD_LIGHT, size=9.5, border=C_DARK_BDR)
    add_icon(slide, "award_gold", 0.46, 1.00, 0.62)
    add_textbox(slide, 0.46, 1.78, 3.45, 1.08, "Bài học\nthực chiến", size=32, bold=True, color=C_WHITE)
    add_textbox(slide, 0.46, 3.04, 3.45, 0.80, "Rút trực tiếp từ các bẫy kỹ thuật thật gặp phải trong 7 ngày chạy 261 flow.", size=13, color=C_MINT)

    add_card(slide, 0.46, 4.10, 3.42, 1.25, fill=C_DARK_CARD, border=C_DARK_BDR, radius=0.08)
    add_textbox(slide, 0.64, 4.22, 3.06, 0.26, "ĐIỂM NÊN GIỮ LẠI", size=10, bold=True, color=C_MINT)
    add_textbox(slide, 0.64, 4.52, 3.06, 0.74, "Đi lát dọc 5 ca ổn định rồi mới nhân rộng; xem ảnh trực tiếp mọi ca Fail.", size=11.5, color=C_WHITE)

    add_card(slide, 0.46, 5.52, 3.42, 1.25, fill=C_DARK_CARD, border=C_GOLD, radius=0.08)
    add_textbox(slide, 0.64, 5.64, 3.06, 0.26, "ĐIỂM CẦN KHẮC PHỤC", size=10, bold=True, color=C_GOLD_LIGHT)
    add_textbox(slide, 0.64, 5.94, 3.06, 0.74, "Chưa chạy 108 ca tay trong Vòng 1; demo-data.mjs nhạy trước mốc 08:30.", size=11.5, color=C_WHITE)

    add_textbox(slide, 4.78, 0.45, 8.00, 0.46, "4 kinh nghiệm kỹ thuật và quy trình nổi bật", size=24, bold=True, color=C_TITLE)
    add_textbox(slide, 4.78, 0.96, 8.00, 0.32, "Chuyển mọi bẫy gặp phải thành quy tắc tự động để không lặp lại", size=13, color=C_MUTED)

    lessons = [
        (4.78, 1.56, "01", "phone_green", "Đặc thù Maestro ở 320x640", "assertVisible khớp regex toàn chuỗi và bỏ qua hoa thường; luôn hideKeyboard trước khi bấm và kiểm hoa thường bằng ảnh."),
        (8.90, 1.56, "02", "lock_green", "Bất biến phiên Stack.Protected", "2 tiến trình Maestro làm sập device server; phiên sót trong SecureStore chặn route (auth) khiến ca sau đỏ oan."),
        (4.78, 4.18, "03", "database_green", "Tránh lỗi 409 khi đẩy song song", "8 luồng Zephyr cùng tạo nhãn mới gây lỗi HTTP 409; khởi tạo tuần tự nhãn trước giúp script chạy lại idempotent."),
        (8.90, 4.18, "04", "terminal_green", "Mã hóa quy tắc thành --kiem", "Chống bịa mong đợi, coverage 100%, lint flow và khớp Jira đều chạy bằng lệnh, chặn lệch ngay lập tức."),
    ]
    for lx, ly, num, ico, head, body in lessons:
        add_card(slide, lx, ly, 3.86, 2.38, fill=C_WHITE, border=C_BORDER, radius=0.08, shadow=True)
        add_icon(slide, ico, lx + 0.20, ly + 0.20, 0.48)
        add_pill(slide, lx + 3.04, ly + 0.24, 0.60, 0.28, num, fill=C_TINT, color=C_PRIMARY, size=10)
        add_textbox(slide, lx + 0.20, ly + 0.80, 3.46, 0.34, head, size=14.5, bold=True, color=C_TITLE)
        add_textbox(slide, lx + 0.20, ly + 1.18, 3.46, 1.08, body, size=12, color=C_BODY)

    add_footer(slide, 19, split_left=4.35)
    add_notes(slide, (
        "Nhóm đúc kết bốn bài học thực tế: nắm chắc hành vi regex và bàn phím của Maestro trên màn 320x640, "
        "bảo vệ bất biến phiên đăng nhập trước Stack.Protected, tránh tranh chấp 409 khi gọi API Zephyr song song, "
        "và quan trọng nhất là biến mọi quy tắc kiểm soát chất lượng thành lệnh --kiem tự động."
    ))


def build_slide_20(slide: Slide, d: ProjectSummary) -> None:
    """Slide 20: Dark Hero Finale — Lộ trình 3 ưu tiên Vòng 2 + Cảm ơn & Hỏi đáp."""
    clear_all_shapes(slide)
    add_full_bg(slide, "bg_dark_hero.jpg")
    add_chrome(slide, "PHẦN 5 · KẾT LUẬN & VÒNG 2", "Lộ trình hành động trước khi phát hành", "Ba bước ưu tiên cụ thể để đưa truyXuatNongSan từ No-Go sang sẵn sàng phát hành", 20, dark=True)

    roadmap = [
        ("ƯU TIÊN 1", "shield_red", "Khắc phục 5 Bug High", "Sửa BUG-01, BUG-14, BUG-17, BUG-30, BUG-48 và chốt 2 điểm mở với đội phát triển.", C_RED),
        ("ƯU TIÊN 2", "phone_green", "Chạy bổ sung 108 ca tay", "Kiểm camera quét tem in thật, Google Maps API key, iOS và mạng chập chờn theo 4 owner.", C_ACCENT),
        ("ƯU TIÊN 3", "rocket_gold", "Retest tự động Vòng 2", "Chạy lại 261 flow Maestro (~3 giờ máy), tạo Cycle TXNS-R2 và đánh giá lại Go/No-Go.", C_GOLD),
    ]
    for idx, (tag, ico, title, desc, bdr) in enumerate(roadmap):
        x = 0.58 + idx * 4.13
        add_card(slide, x, 1.78, 3.88, 2.38, fill=C_DARK_CARD, border=bdr, radius=0.08)
        add_icon(slide, ico, x + 0.22, 1.96, 0.50)
        add_pill(slide, x + 2.48, 2.02, 1.18, 0.28, tag, fill=bdr, color=C_WHITE, size=9.5)
        add_textbox(slide, x + 0.22, 2.60, 3.44, 0.38, title, size=17, bold=True, color=C_WHITE)
        add_textbox(slide, x + 0.22, 3.06, 3.44, 0.96, desc, size=12.5, color=C_MINT)

    add_textbox(slide, 0.58, 4.66, 12.15, 0.62, "Cảm ơn thầy cô và các bạn đã lắng nghe", size=34, bold=True, color=C_WHITE)
    add_textbox(slide, 0.58, 5.38, 12.15, 0.42, "Mời đặt câu hỏi  ·  Tra cứu 56 Bug, 26 UC và Q&A chi tiết tại BAO_CAO_KIEM_THU.html", size=15, color=C_GOLD_LIGHT)
    add_textbox(slide, 0.58, 5.96, 12.15, 0.36, f"Nhóm 4 thành viên: Bá Bách · Đoàn Huy · Hoàng Nam · Nam Anh   |   Dashboard: {d.dash['url']}", size=12.5, color=C_MINT)

    add_notes(slide, (
        "Tổng kết lại, Vòng 1 đã hoàn tất trọn vẹn quy trình 7 bước với phán quyết No-Go có bằng chứng đầy đủ. "
        "Lộ trình Vòng 2 gồm 3 ưu tiên rõ ràng: sửa 5 Bug High và chốt 2 điểm mở, chạy bổ sung 108 ca tay trên thiết bị thật, "
        "và retest toàn bộ 261 flow tự động chỉ trong 3 giờ máy. Cảm ơn thầy cô và các bạn đã lắng nghe, nhóm sẵn sàng trả lời câu hỏi."
    ))
