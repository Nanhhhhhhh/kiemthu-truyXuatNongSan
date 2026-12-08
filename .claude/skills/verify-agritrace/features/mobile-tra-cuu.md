# Mobile: tra cứu nguồn gốc

Trên app Android, người tiêu dùng không cần đăng nhập mở hồ sơ hành trình sản phẩm bằng cách gõ mã in dưới tem (UC_CK_02) hoặc quét QR bằng camera; mã sai định dạng hiện thông báo chuẩn; mỗi lượt tra cứu được ghi vào `scan_log`.

## Sub-features

- `m-tra-cuu-ma` gõ `<gtin>-<số lô>` ở màn "Nhập mã tem", mở "Hành trình sản phẩm".
- `m-tra-cuu-sai` mã sai định dạng hiện "Mã không đúng định dạng. ...", không chuyển màn.
- `m-tra-cuu-qr` "Quét tem QR" bằng camera (chưa có công thức: emulator không có camera thật).

## How to get to it (user POV)

- Trang công khai của app (khi chưa đăng nhập): nút "Nhập mã in dưới tem" hoặc "Quét tem QR".
- Trong màn "Nhập mã tem" có nút "Quét mã QR" để chuyển sang camera.
- Khu quản lý có tab "Quét" riêng cho cán bộ (chưa có công thức).

## Driving it with verify-agritrace

Preconditions:

- `V up`, `M up`, `M doctor` exit 0, app đang ở trang công khai (chưa đăng nhập, hoặc đã đăng xuất).
- Đã chạy `node "$SUT/scripts/demo-data.mjs" "$API"` cho bản này (seed không có lô/tem). Sau đó có lô `P-2026-0002` của "Bưởi da xanh", GTIN `8931234560010`.

- **Mở màn nhập mã.** Chạy `M tap --text "Nhập mã in dưới tem"` và `M text`. Có "Nhập mã tem", `[EditText] ... desc="Mã truy xuất"`, nút "Tra cứu".
- **Sai định dạng.** Chạy `M fill --desc "Mã truy xuất" --value 123-abc`, `M tap --desc "Tra cứu"`, `M wait-text "Mã không đúng định dạng"`, `M screenshot --path tra-cuu/01-sai-dinh-dang.png`. Vẫn ở "Nhập mã tem".
- **Mã đúng.** Chạy `V psql "select count(*) from scan_log"`, rồi `M fill --desc "Mã truy xuất" --value 8931234560010-P-2026-0002`, `M tap --desc "Tra cứu"`, `M wait-text "Bưởi da xanh" --timeout 30000`, `M text --path tra-cuu/02-hanh-trinh.txt`, `M screenshot --path tra-cuu/02-hanh-trinh.png`. Màn "Hành trình sản phẩm" có "HTX Thí điểm (dữ liệu mẫu)", "Số lô P-2026-0002", "Ngày thu hái 05/11/2026".
- **Lượt tra cứu được ghi.** Chạy `V psql "select result, url, user_agent from scan_log order by scanned_at desc limit 1"`. `url` là `/api/public/trace/08931234560010/10/P-2026-0002`, `user_agent` bắt đầu bằng `okhttp/`, `count(*)` tăng 1.

## Gotchas

- Mã gõ tay không có chữ ký tem, nên `scan_log.result` là `UNVERIFIED`, không phải `VALID` như khi mở URL tem có `s=`. Đó là hành vi đúng, không phải lỗi.
- Ô "Mã truy xuất" trống vẫn có `text` là placeholder `8938500123450-L0412` trong cây giao diện; đừng coi đó là giá trị đã nhập.
- Lần đầu mở hồ sơ, bundle phải tải thêm màn, nên `wait-text` cần `--timeout` 30s.
