# Nông hộ

Quản trị HTX xem danh sách nông hộ ở `/quan-ly/nong-ho` (CCCD che khi hiển thị) và thêm nông hộ mới với SĐT đăng nhập OTP, CCCD (mã hóa khi lưu) và phiếu đồng ý xử lý dữ liệu cá nhân bắt buộc (NĐ 13/2023).

## Sub-features

- `nong-ho-xem` danh sách với SĐT và CCCD bị che, thửa, đồng ý, cách ghi, % nhật ký.
- `nong-ho-them` thêm nông hộ kèm CCCD và phiếu đồng ý.
- `nong-ho-thieu` thiếu CCCD hoặc phiếu đồng ý thì hiện lỗi, không lưu.
- `nong-ho-cccd` bấm "Xem" để hiện CCCD đầy đủ (quyền `nong_ho.xem_cccd`, chưa có công thức).

## How to get to it (user POV)

- Menu trái khu quản trị: "Nông hộ".
- Gõ `/quan-ly/nong-ho`.
- Nút "+ Thêm nông hộ" mở ngăn kéo "Thêm nông hộ".

## Driving it with verify-agritrace

Preconditions:

- `V doctor` exit 0.
- Đã vào khu quản trị bằng `admin@htx-demo.local` (`B logout-all` rồi `B dev-login --email admin@htx-demo.local`).
- Chưa có nông hộ SĐT `0987000111` hoặc CCCD `079123456789` (trùng thì lỗi 409).

- **Mở danh sách.** Chạy `B goto /quan-ly/nong-ho` và `B text --path nong-ho/01-danh-sach.txt`. Có dòng "<n> nông hộ · CCCD được mã hoá khi lưu và che khi hiển thị." và CCCD dạng `079•••••••007`.
- **Thiếu bắt buộc.** Chạy `B click --role button --name "+ Thêm nông hộ"`, `B fill --label "Họ và tên" --value "Nông Hộ Kiểm Chứng"`, `B fill --label "Số điện thoại" --value 0987000111`, `B click --role button --name "Lưu nông hộ"`, `B screenshot --path nong-ho/02-thieu.png`. Hiện "Vui lòng nhập Số CCCD." và "Cần có phiếu đồng ý xử lý dữ liệu cá nhân đã ký trước khi lưu."; ngăn kéo vẫn mở.
- **Điền đủ.** Chạy `B fill --label "Số CCCD" --value 079123456789`, `B click --role checkbox --name "Đã có phiếu đồng ý" --prefix`, `B upload --file "$SUT/scripts/demo-assets/gieo-trong.jpg"`.
- **Lưu.** Chạy `B click --role button --name "Lưu nông hộ"`, `B wait-text "Nông Hộ Kiểm Chứng"`, `B screenshot --path nong-ho/03-sau-luu.png`. Dòng mới trong bảng, SĐT hiện `0987 *** 111`.
- **Tác dụng phụ.** Chạy `V psql "select full_name, phone, cccd_hash is not null as co_cccd, consent_file_id is not null as co_phieu from farmer where full_name='Nông Hộ Kiểm Chứng'"`. `co_cccd` và `co_phieu` đều `t` (phiếu đã lên S3 của bản này).

## Gotchas

- Phiếu đồng ý là `input[type=file]` ẩn sau nút "Tải phiếu đồng ý đã ký"; dùng `B upload`. Trang chỉ có một ô tệp khi ngăn kéo mở, nên `--index 0`.
- "Gán thửa" là combobox Ant Design (không phải `<select>` gốc); `B select` không dùng được. Chưa có công thức gán thửa.
- CCCD 12 số và SĐT phải là duy nhất trong đơn vị; chạy lại công thức trên cùng run thì đổi số.
- `B click --name "Lưu"` sẽ khớp "Lưu nông hộ" (khớp chứa); vẫn nên ghi tên đầy đủ.
