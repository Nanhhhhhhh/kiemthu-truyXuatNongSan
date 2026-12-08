# Tra cứu nguồn gốc

Người tiêu dùng không cần đăng nhập mở hồ sơ hành trình của sản phẩm bằng cách quét tem QR (URL GS1 Digital Link có chữ ký) hoặc gõ mã in dưới tem ở `/tra-cuu` (UC_CK_01, UC_CK_02); mỗi lượt quét được ghi lại.

## Sub-features

- `tra-cuu-qr` mở URL tem `/01/{gtin}/21/{serial}?s=..&v=1`: hồ sơ sản phẩm, lô, vùng trồng, ngày thu hái/đóng gói, cách ly.
- `tra-cuu-ma` gõ `<gtin>-<số lô>` ở tab "Nhập mã" chuyển tới `/01/{gtin14}/10/{lô}`.
- `tra-cuu-sai-dinh-dang` mã sai định dạng hiện thông báo chuẩn, không chuyển trang.
- `tra-cuu-thu-hoi` tem đã thu hồi hiện "Tem đã bị thu hồi" (chưa có công thức).
- `tra-cuu-camera` quét bằng camera (không lái được ở headless).

## How to get to it (user POV)

- Quét QR trên bao bì → trình duyệt mở URL tem.
- Trang chủ hoặc menu công khai "Tra cứu" → `/tra-cuu`, tab "Nhập mã" (hoặc `/tra-cuu?tab=code`).
- Ô kiểm tra mã ở trang chủ (`aria-label` "Mã truy xuất trên tem") chuyển tới `/tra-cuu?tab=code&ma=...`.

## Driving it with verify-agritrace

Preconditions:

- `V doctor` exit 0.
- Đã chạy `node "$SUT/scripts/demo-data.mjs" "$API"` cho bản này (seed không có tem). Sau đó có tem `ASSIGNED` của "Bưởi da xanh", GTIN `08931234560010`, lô `P-2026-0002`.
- `B logout-all` (khu công khai, không đăng nhập).

- **Lấy URL tem.** Chạy `V psql "select url from stamp where status='ASSIGNED' order by created_at limit 1"`. URL dạng `http://localhost:<web>/01/08931234560010/21/S0000004?s=...&v=1` (tên miền là web của bản này nhờ `QR_BASE_URL`).
- **Quét tem.** Chạy `V psql "select count(*) from scan_log"`, rồi `B goto "<url>"`, `B wait-text "Bưởi da xanh"`, `B text --path tra-cuu/01-hanh-trinh.txt`, `B screenshot --path tra-cuu/01-hanh-trinh.png`. Có "Số lô P-2026-0002", "HTX Thí điểm (dữ liệu mẫu)", "Ngày thu hái", "Cách ly thuốc".
- **Lượt quét được ghi.** Chạy `V psql "select result, url from scan_log order by scanned_at desc limit 1"`. `result` = `VALID`, `url` chứa serial vừa mở; `count(*)` tăng 1.
- **Nhập mã tay.** Chạy `B goto /tra-cuu`, `B click --role tab --name "Nhập mã" --prefix`, `B fill --label "Mã truy xuất" --value 8931234560010-P-2026-0002`, `B click --role button --name "Xem nguồn gốc" --prefix`, `B wait-text "Bưởi da xanh"`, `B url`. URL là `/01/08931234560010/10/P-2026-0002`.
- **Sai định dạng.** Chạy `B goto "/tra-cuu?tab=code"`, `B fill --label "Mã truy xuất" --value 123-abc`, `B click --role button --name "Xem nguồn gốc" --prefix`, `B wait-text "Mã không đúng định dạng"`, `B screenshot --path tra-cuu/03-sai-dinh-dang.png`. URL vẫn `/tra-cuu`.

## Gotchas

- URL tem có chữ ký `s=`; bỏ hoặc sửa tham số thì kết quả là tem không hợp lệ chứ không phải hồ sơ. Luôn lấy URL từ bảng `stamp`.
- Nút gửi có mũi tên ("Xem nguồn gốc →"), nên phải `--prefix`.
- Mỗi lần mở URL tem ghi một `scan_log`; nhiều lần quét cùng tem trong thời gian ngắn có thể sinh `scan_alert` (cảnh báo tem nghi giả). Đếm trước và sau, đừng giả định số tuyệt đối.
- `demo-data.mjs` ghim đồng hồ demo rồi trả lại; nếu nó chết giữa chừng thì kiểm `curl $API/dev/clock` và trả bằng `PUT {"today":null}`.
- Tab "Quét bằng camera" xin quyền camera; headless không có camera nên chỉ kiểm được thông báo lỗi camera.
