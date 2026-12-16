#!/usr/bin/env python3
"""Nội dung Slide 09 đến Slide 16: Tại sao chọn, Môi trường cô lập, Chống lỗi vặt, Kết quả theo khu/ngày, Effort và 56 Bug."""
from __future__ import annotations

from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.slide import Slide
from pptx.util import Inches

from do_hoa_slide import ASSET_DIR
from du_lieu_trinh_bay import KHU_ORDER, OWNERS, ProjectSummary, fmt_hrs, fmt_min, fmt_num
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


def build_slide_09(slide: Slide, d: ProjectSummary) -> None:
    """Slide 09: Pure White Canvas — 2x2 Thẻ đối chiếu (Battlecards) 'Tại sao chọn X thay vì Y'."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_WHITE)
    add_chrome(slide, "PHẦN 3 · TẠI SAO CHỌN", "Tại sao chọn công cụ và môi trường này?", "Bốn quyết định kỹ thuật chốt bằng đo đạc thực tế ngay ở Bước 1 (Prototype)", 9)

    cards = [
        (0.58, 1.68, "phone_green", "TỰ ĐỘNG HÓA MOBILE", "Maestro 2.13.0", "adb / Appium", "adb input text từ chối tiếng Việt có dấu. Maestro gõ nguyên văn xanh 2/2 lần (40s/lần), YAML gọn."),
        (6.82, 1.68, "database_green", "MÔI TRƯỜNG MÁY CHỦ", "Cô lập (verify-agritrace)", "Server demo chung", "CSDL sạch mỗi run, có hộp thư OTP giả và PUT /dev/clock để thử ngày biên hết cách ly."),
        (0.58, 4.02, "target_green", "THIẾT BỊ CHẠY", "Android 11 (320x640)", "Nhiều máy thật", "Dễ tái lập 261 flow; khổ màn nhỏ 320x640 giúp lộ sớm lỗi bàn phím che nút bấm."),
        (6.82, 4.02, "zap_gold", "DỰNG TIỀN ĐIỀU KIỆN", "Script api.js nội bộ", "Tạo tay qua UI", "Ghim đồng hồ, chuyển thửa, lấy OTP tức thì; vẫn giữ thao tác UI cho bước cần chứng minh."),
    ]
    for cx, cy, ico, tag, pick, rej, why in cards:
        add_card(slide, cx, cy, 5.92, 2.12, fill=C_SAGE_BG, border=C_BORDER, radius=0.07, shadow=True)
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


def build_slide_10(slide: Slide, d: ProjectSummary) -> None:
    """Slide 10: Soft Sage Canvas — 3 Cột trụ quản trị kiểm thử (Governance Pillars)."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_SAGE_BG)
    add_chrome(slide, "PHẦN 3 · TẠI SAO CHỌN", "Ba trụ cột quản trị và kỷ luật kiểm thử", "Giữ tính khách quan độc lập, truy vết hai chiều chặt và minh bạch tuyệt đối số liệu", 10)

    pillars = [
        ("01", "target_green", "SRS là thước đo chuẩn", "Đối chiếu trực tiếp docs/srs/srs.md, không hợp thức hóa các mục mobile tự làm thiếu hoặc chưa làm.", "Phát hiện 25 mục SRS thiếu đối chiếu & 1 lỗi cộng sai tài liệu SUT."),
        ("02", "layers_green", "Jira Classic + Zephyr API", "Dùng dự án Company-managed (TXNS) để tương thích đủ 13 gadget. Đẩy API giữ nguyên liên kết Coverage và estimate.", "Khắc phục hạn chế mất liên kết khi nhập tay CSV; --kiem báo 0 lệch."),
        ("03", "lock_green", "Trung thực 130 ca NE", "Không điền Pass cho 108 ca tay chưa chạy và 22 ca bỏ hoặc hạ tầng. Mọi Pass/Fail đều có ảnh chụp đối chứng.", "Tách 2 kho mã độc lập, SUT chỉ đọc tại commit 0f65843."),
    ]
    for idx, (num, ico, title, desc, proof) in enumerate(pillars):
        x = 0.58 + idx * 4.14
        add_card(slide, x, 1.72, 3.88, 4.46, fill=C_WHITE, border=C_BORDER, radius=0.07, shadow=True)
        add_icon(slide, ico, x + 0.24, 1.96, 0.56)
        add_textbox(slide, x + 3.00, 1.98, 0.65, 0.50, num, size=24, bold=True, color=C_BORDER, align=PP_ALIGN.RIGHT)
        add_textbox(slide, x + 0.24, 2.72, 3.40, 0.42, title, size=17.5, bold=True, color=C_TITLE)
        add_textbox(slide, x + 0.24, 3.22, 3.40, 1.55, desc, size=13, color=C_BODY)
        add_card(slide, x + 0.20, 4.94, 3.48, 1.04, fill=C_SAGE_BG, border=C_BORDER, radius=0.08)
        add_textbox(slide, x + 0.34, 5.04, 3.20, 0.86, proof, size=11.5, bold=True, color=C_PRIMARY, valign=MSO_ANCHOR.MIDDLE)

    add_takeaway_banner(slide, "Minh bạch ranh giới đã kiểm và chưa kiểm tạo độ tin cậy cao hơn việc tô hồng tỷ lệ Pass.", y=6.38)
    add_notes(slide, (
        "Về quản trị quy trình, nhóm giữ vững ba nguyên tắc. "
        "Một là lấy SRS làm oracle duy nhất thay vì nghe theo hành vi app. "
        "Hai là dựng Jira Company-managed TXNS và đồng bộ hoàn toàn qua REST API để giữ trọn liên kết truy vết và tái kiểm tra tự động. "
        "Ba là trung thực với 130 ca Not Executed và tách hẳn 2 kho mã để không bao giờ can thiệp vào SUT."
    ))


def build_slide_11(slide: Slide, d: ProjectSummary) -> None:
    """Slide 11 (MỚI): Dark Stage — Kiến trúc môi trường cô lập verify-agritrace và 10 thao tác api.js."""
    clear_all_shapes(slide)
    add_full_bg(slide, "bg_dark_stage.jpg")
    add_chrome(slide, "PHẦN 2 · HẠ TẦNG CHẠY CA", "Môi trường cô lập verify-agritrace & 10 thao tác api.js", "Kiến trúc 3 lớp giúp kiểm thử ngày biên cách ly, OTP và dữ liệu sạch mà không chạm server chung", 11, dark=True)

    slide.shapes.add_picture(str(ASSET_DIR / "kien_truc_moi_truong.png"), Inches(0.58), Inches(1.66), width=Inches(12.16))

    chips = [
        ("clock_gold", "Ghim ngày biên /dev/clock", "Ca TC-MB-NH-03-05 dịch đồng hồ sang 10/12/2026 để kiểm đúng ngày biên hết cách ly 3 ngày."),
        ("lock_green", "Nguyên tắc dựng dữ liệu", "api.js chỉ chuẩn bị tiền điều kiện (thuốc, thửa, OTP), không bao giờ thay bước kiểm UI chính."),
        ("check_green", "Dọn sạch 0 tiến trình thừa", "Sau mỗi đợt đều trả lại trạng thái gốc; kết thúc vòng 1 dừng sạch 0 container và 0 emulator."),
    ]
    for idx, (ico, head, desc) in enumerate(chips):
        x = 0.58 + idx * 4.12
        add_card(slide, x, 5.58, 3.92, 1.20, fill=C_DARK_CARD, border=C_DARK_BDR, radius=0.09)
        add_icon(slide, ico, x + 0.16, 5.76, 0.42)
        add_textbox(slide, x + 0.70, 5.70, 3.08, 0.28, head, size=12.5, bold=True, color=C_GOLD_LIGHT)
        add_textbox(slide, x + 0.70, 6.02, 3.08, 0.66, desc, size=11, color=C_MINT)

    add_notes(slide, (
        "Môi trường cô lập verify-agritrace gồm 3 lớp rõ ràng. Lớp 1 chạy PostgreSQL, MinIO S3 và Spring Boot API cục bộ kèm hộp thư OTP giả và endpoint PUT /dev/clock. "
        "Lớp 2 là script api.js với 10 thao tác tiền điều kiện như lấy URL tem có chữ ký, đọc OTP, chuyển thửa, cấm hết thuốc và tự trả lại trạng thái ban đầu. "
        "Lớp 3 là máy ảo Android 11 Pixel_API_30 chạy Expo Go nhận lệnh tuần tự từ Maestro 2.13 và lưu ảnh PNG mọi ca."
    ))


def build_slide_12(slide: Slide, d: ProjectSummary) -> None:
    """Slide 12: Split Two-Tone — Trái Deep Pine (Thách thức 261 flow), Phải 3 lớp lá chắn chống flakiness."""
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

    add_footer(slide, 12, split_left=4.45)
    add_notes(slide, (
        "Chạy hàng trăm flow UI trên một emulator rất dễ gặp fail giả do dính phiên đăng nhập hoặc dữ liệu chưa dọn. "
        "Nhóm xây dựng 3 lớp phòng vệ trong runner chay_ca.py: cô lập phiên sạch trước mỗi ca, lint tự động bắt buộc chuỗi assertVisible khớp nguyên văn mong đợi SRS, "
        "và hook onFlowComplete trả lại dữ liệu dùng chung ngay cả khi flow Fail."
    ))


def build_slide_13(slide: Slide, d: ProjectSummary) -> None:
    """Slide 13: Pure White Canvas — Biểu đồ cột chồng 6 Component + 2 thẻ phân tích nổi bật."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_WHITE)
    add_chrome(slide, "PHẦN 4 · KẾT QUẢ", "Kết quả thực thi theo 6 Component và 10 loại kiểm thử", "Phân bổ Pass, Fail và Not Executed trên từng khu vực nghiệp vụ (tổng 391 ca)", 13)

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
    for idx, (tname, cnt) in enumerate(d.by_type[:10]):
        col = idx % 2
        row = idx // 2
        add_pill(slide, 9.02 + col * 1.80, 4.42 + row * 0.33, 1.70, 0.27, f"{tname}: {cnt}", fill=C_WHITE, color=C_TITLE, size=9.5, border=C_BORDER)

    add_takeaway_banner(slide, "Bộ 391 ca phủ cả chức năng lẫn phi chức năng (34 Network, 23 Security, 22 Permission, 22 Usability).", y=6.36)
    add_notes(slide, (
        "Biểu đồ cột chồng cho thấy rõ mật độ Fail tập trung mạnh nhất ở khu QL (28 ca) và CK-XT (17 ca), chiếm 63,4% tổng số ca Fail. "
        "Ở cột phải, 391 ca không chỉ là Positive và Negative mà còn bao phủ 8 loại kiểm thử phi chức năng và biên như Network, Security, Permission, Usability và Boundary."
    ))


def build_slide_14(slide: Slide, d: ProjectSummary) -> None:
    """Slide 14 (MỚI): Soft Sage Canvas — Tiến độ thực thi theo ngày (08–13/12) & Minh bạch 130 ca Not Executed."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_SAGE_BG)
    add_chrome(slide, "PHẦN 4 · TIẾN ĐỘ & RANH GIỚI", "Tiến độ theo ngày & Minh bạch 130 ca Not Executed", "Nhịp hoàn tất 261 ca tự động qua 4 ngày chạy và phân tách rạch ròi 22 ca không chạy với 108 ca tay", 14)

    # Trái: Biểu đồ cột chồng số ca hoàn tất theo ngày
    add_card(slide, 0.58, 1.66, 6.82, 4.52, fill=C_WHITE, border=C_BORDER, radius=0.06, shadow=True)
    add_textbox(slide, 0.80, 1.80, 6.38, 0.34, "A. Số ca hoàn tất theo ngày (261 ca tự động)", size=14.5, bold=True, color=C_TITLE)
    day_labels = [f"{day[8:10]}/{day[5:7]}" for day, _, _ in d.by_date]
    add_native_bar_chart(
        slide, 0.72, 2.18, 6.54, 3.30,
        chart_type=XL_CHART_TYPE.COLUMN_STACKED,
        categories=day_labels,
        series=[
            ("Pass", [p for _, p, _ in d.by_date], C_PRIMARY),
            ("Fail", [f for _, _, f in d.by_date], C_RED),
        ],
        title="",
        stacked=True,
        max_val=150,
        major_unit=50,
    )
    add_textbox(slide, 0.80, 5.56, 6.38, 0.48, "08–09/12: chốt CK-XT & NH · 12/12: chốt SX & QT-NT đợt 1 · 13/12: tăng tốc chốt QL, QT-NT & CHUNG (126 ca).", size=11, color=C_MUTED)

    # Phải: Minh bạch 130 ca Not Executed (22 khong-chay vs 108 tay)
    add_card(slide, 7.64, 1.66, 5.10, 4.52, fill=C_WHITE, border=C_BORDER, radius=0.06, shadow=True)
    add_textbox(slide, 7.86, 1.80, 4.66, 0.34, f"B. Cơ cấu {d.n_ne} ca Not Executed ({fmt_num(d.n_ne * 100 / d.n_tc)}%)", size=14.5, bold=True, color=C_TITLE)

    # Thanh tỷ lệ 22 vs 108
    bx, by, bw, bh = 7.86, 2.26, 4.66, 0.38
    w_kc = bw * d.n_khong_chay / d.n_ne
    w_tay = bw - w_kc
    for sx, sw, col, txt in (
        (bx, w_kc, C_GOLD, f"{d.n_khong_chay}"),
        (bx + w_kc, w_tay, C_GRAY_BAR, f"Ca tay tạm gác Vòng 1: {d.n_tay} ca (83,1%)"),
    ):
        seg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(sx), Inches(by), Inches(sw), Inches(bh))
        seg.fill.solid()
        seg.fill.fore_color.rgb = col
        seg.line.fill.background()
        set_shape_text(seg, txt, size=10.5, bold=True, color=C_WHITE if col == C_GOLD else C_TITLE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Khối 22 ca không chạy được
    add_card(slide, 7.86, 2.80, 4.66, 1.38, fill=C_GOLD_BG, border=C_GOLD, radius=0.08)
    add_textbox(slide, 8.02, 2.90, 4.34, 0.28, f"{d.n_khong_chay} CA KHÔNG CHẠY ĐƯỢC (ĐÃ GHI LÝ DO)", size=10.5, bold=True, color=C_GOLD)
    add_textbox(slide, 8.02, 3.22, 4.34, 0.88, [
        "Mục SRS đã duyệt 'Bỏ' trên mobile (doi-chieu-srs.md).",
        "Camera quét tem QR in thật, hạ tầng server, bố cục web 1280px.",
    ], size=11.5, color=C_BODY, space_after=4)

    # Khối 108 ca tay phân theo 6 khu
    add_card(slide, 7.86, 4.32, 4.66, 1.66, fill=C_SAGE_BG, border=C_BORDER, radius=0.08)
    add_textbox(slide, 8.02, 4.42, 4.34, 0.28, f"{d.n_tay} CA CHẠY TAY SANG VÒNG 2 (PHÂN THEO 6 KHU)", size=10.5, bold=True, color=C_PRIMARY)
    add_textbox(slide, 8.02, 4.72, 4.34, 0.44, "Gồm camera thật, Google Maps API key, GPS, mạng chập chờn và thiết bị iOS:", size=11, color=C_MUTED)
    for idx, k in enumerate(KHU_ORDER):
        col = idx % 3
        row = idx // 3
        add_pill(slide, 8.02 + col * 1.48, 5.22 + row * 0.34, 1.38, 0.27, f"{k}: {d.by_khu[k]['tay']}", fill=C_WHITE, color=C_TITLE, size=9.5, border=C_BORDER)

    add_takeaway_banner(slide, "100% trong 130 ca Not Executed đều có comment ghi rõ lý do trên Zephyr Cycle TXNS-R1, không suy đoán Pass.", y=6.36)
    add_notes(slide, (
        "Slide này trả lời hai câu hỏi lớn về tiến độ và ranh giới phạm vi. "
        "Bên trái là nhịp thực thi thật trong 4 ngày chạy 08, 09, 12 và 13 tháng 12, tăng tốc mạnh nhất ngày 13 với 126 ca nhờ runner ổn định. "
        "Bên phải giải trình rạch ròi 130 ca Not Executed: 22 ca không thể chạy trên emulator hoặc đã duyệt bỏ trên mobile, và 108 ca chạy tay đã lập sẵn danh sách phân theo 6 khu cho Vòng 2."
    ))


def build_slide_15(slide: Slide, d: ProjectSummary) -> None:
    """Slide 15: Pure White Canvas — Biểu đồ Effort gốc + Thẻ nổi bật màu Vàng thu hoạch (4,4x)."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_WHITE)
    add_chrome(slide, "PHẦN 4 · HIỆU QUẢ", "Hiệu quả tự động hóa: Effort ước lượng và thực tế", "So sánh ước lượng thủ công 261 ca tự động với thời gian máy Maestro đo thật (phút)", 15)

    add_card(slide, 0.58, 1.66, 8.02, 4.52, fill=C_SAGE_BG, border=C_BORDER, radius=0.05)
    add_textbox(slide, 0.80, 1.80, 7.50, 0.32, "Effort 261 ca tự động theo từng thành viên (phút)", size=14, bold=True, color=C_TITLE)
    est_run_mins = [round(d.by_owner[ow]["est_run_ms"] / 60_000, 1) for ow in OWNERS]
    act_mins = [round(d.by_owner[ow]["act_ms"] / 60_000, 1) for ow in OWNERS]
    add_native_bar_chart(
        slide, 0.72, 2.16, 7.74, 3.92,
        chart_type=XL_CHART_TYPE.COLUMN_CLUSTERED,
        categories=OWNERS,
        series=[
            ("Ước lượng 261 ca (phút)", est_run_mins, C_ACCENT),
            ("Thực tế Maestro (phút)", act_mins, C_PRIMARY),
        ],
        title="",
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

    add_card(slide, 8.84, 4.10, 3.90, 2.08, fill=C_SAGE_BG, border=C_BORDER, radius=0.07)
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


def build_slide_16(slide: Slide, d: ProjectSummary) -> None:
    """Slide 16: Soft Sage Canvas — 2 thẻ biểu đồ Bug đối xứng + thanh chỉ số tóm tắt."""
    clear_all_shapes(slide)
    set_slide_bg(slide, C_SAGE_BG)
    add_chrome(slide, "PHẦN 4 · PHÂN TÍCH LỖI", f"Tổng hợp {d.n_bugs} Bug trên Jira: Mức độ và khu vực", "Quy ước Priority = Severity (High = Major · Medium = Minor · Low = Trivial), trạng thái To Do", 16)

    add_card(slide, 0.58, 1.66, 5.92, 4.52, fill=C_WHITE, border=C_BORDER, radius=0.06, shadow=True)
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

    add_card(slide, 6.82, 1.66, 5.92, 4.52, fill=C_WHITE, border=C_BORDER, radius=0.06, shadow=True)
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
    add_textbox(slide, 7.04, 5.54, 5.48, 0.50, f"QL ({d.bugs_by_khu['QL']['total']}) và CK-XT ({d.bugs_by_khu['CK-XT']['total']}) chiếm {top2}/{d.n_bugs} Bug ({fmt_num(top2 * 100 / d.n_bugs)}%), tập trung ở luồng tem và tra cứu.", size=11.5, color=C_MUTED)

    add_takeaway_banner(slide, "Ưu tiên sửa dứt điểm 14 Bug mức High và Medium trước khi xử lý 42 Bug Low về câu chữ giao diện.", y=6.36)
    add_notes(slide, (
        "Phân bố 56 Bug cho thấy 5 lỗi High và 9 lỗi Medium là nhóm ưu tiên sửa ngay, còn 42 lỗi Low chủ yếu liên quan tới câu chữ theo SRS và nút thao tác phụ. "
        "Hai khu QL (22 Bug) và CK-XT (16 Bug) chiếm gần 68% tổng lượng lỗi vì tập trung nhiều quy tắc nghiệp vụ phức tạp về tem QR và truy xuất."
    ))
