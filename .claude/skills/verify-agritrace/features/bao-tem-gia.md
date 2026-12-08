# Báo tem nghi giả

Người tiêu dùng không cần đăng nhập gửi báo cáo tem nghi giả ở `/bao-tem-gia` (UC_CK_04) với mã tem, mô tả, nơi mua, ảnh và SĐT tùy chọn; báo cáo lưu ở trạng thái mới cho đơn vị xử lý, IP chỉ lưu dạng băm.

## Sub-features

- `bao-tem-gui` gửi báo cáo với mã tem và mô tả, thấy lời cảm ơn.
- `bao-tem-thieu` bỏ trống trường bắt buộc thì hiện lỗi dưới ô.
- `bao-tem-anh` đính kèm ảnh tem/bao bì/hóa đơn (chưa có công thức).
- `bao-tem-tu-hanh-trinh` nút "Báo tem nghi giả" trên trang hồ sơ hoặc tem không hợp lệ.

## How to get to it (user POV)

- Gõ `/bao-tem-gia`.
- Trên hồ sơ hành trình hoặc trang tem không hợp lệ, bấm "Báo tem nghi giả".

## Driving it with verify-agritrace

Preconditions:

- `V doctor` exit 0.
- `B logout-all` (khu công khai).

- **Mở form.** Chạy `B goto /bao-tem-gia` và `B text --path bao-tem-gia/01-form.txt`. Có các ô "Mã tem", "Mô tả điều bất thường", "Nơi mua", "Ảnh tem, bao bì, hóa đơn", "Số điện thoại liên hệ" và nút "Gửi báo cáo".
- **Điền.** Chạy `B fill --label "Mã tem" --value 8938500123450-L0412` và `B fill --label "Mô tả điều bất thường" --value "Tem in mờ, kiểm chứng tự động"`.
- **Gửi.** Chạy `B click --role button --name "Gửi báo cáo"`, `B wait-text "Báo cáo đã được gửi tới đơn vị sản xuất."`, `B screenshot --path bao-tem-gia/02-da-gui.png`. Có nút "Về trang chủ" và "Tra cứu tem khác".
- **Tác dụng phụ.** Chạy `V psql "select scanned_code, description, status, stamp_check, source, ip_hash is not null as co_ip_bam from fake_report order by created_at desc limit 1"`. `status` = `NEW`, `stamp_check` = `UNVERIFIED` (mã không khớp tem nào), `source` = `CHAN_TRANG`, `co_ip_bam` = `t`.

## Gotchas

- Mã tem không có trong hệ thống vẫn được nhận (`tenant_id` trống, `stamp_check` = `UNVERIFIED`); muốn báo cáo đi tới một HTX thì dùng mã của tem có thật (cần `demo-data.mjs`).
- Giới hạn tần suất theo IP băm; gửi dồn dập nhiều lần trong một run có thể bị từ chối.
- `demo-data.mjs` cũng tạo một báo cáo ("Báo tem nghi giả kèm ảnh"); lọc theo `description` thay vì lấy dòng mới nhất nếu đã chạy nó sau công thức này.
