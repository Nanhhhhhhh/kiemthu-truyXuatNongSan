# Danh mục vật tư

Quản trị HTX xem danh mục vật tư (thuốc BVTV, phân bón, giống, khác) ở `/quan-ly/vat-tu` (UC_SX_03) và thêm vật tư riêng của HTX; thời gian cách ly của thuốc là đầu vào cho quy tắc chặn thu hoạch.

## Sub-features

- `vat-tu-xem` danh sách theo nhóm (chip tab) kèm số đếm.
- `vat-tu-them` thêm thuốc BVTV riêng với hoạt chất, nhóm, thời gian cách ly, trạng thái.
- `vat-tu-loi` bỏ trống trường bắt buộc thì hiện lỗi dưới ô, không lưu.
- `vat-tu-excel` nhập từ Excel (chưa có công thức).

## How to get to it (user POV)

- Menu trái khu quản trị: "Danh mục vật tư".
- Gõ `/quan-ly/vat-tu`.
- Nút "+ Thêm vật tư" ở đầu trang mở ngăn kéo "Thêm thuốc BVTV" (theo chip đang chọn).

## Driving it with verify-agritrace

Preconditions:

- `V doctor` exit 0.
- Đã vào khu quản trị bằng `admin@htx-demo.local` (`B logout-all` rồi `B dev-login --email admin@htx-demo.local`).
- Chưa có vật tư tên "Thuốc kiểm chứng VX1".

- **Mở danh mục.** Chạy `B goto /quan-ly/vat-tu` và `B text --path vat-tu/01-danh-sach.txt`. Có tiêu đề "Danh mục vật tư" và nút "+ Thêm vật tư".
- **Mở ngăn kéo.** Chạy `B click --role button --name "+ Thêm vật tư"`. Ngăn kéo "Thêm thuốc BVTV" có "Tên thương mại*", "Hoạt chất*", "Nhóm", "Thời gian cách ly (ngày)*", "Trạng thái*".
- **Điền.** Chạy `B fill --label "Tên thương mại" --value "Thuốc kiểm chứng VX1"`, `B fill --label "Hoạt chất" --value "Abamectin 36 g/l"`, `B select --label "Nhóm" --option "Trừ sâu"`, `B fill --label "Thời gian cách ly (ngày)" --value 9`, `B select --label "Trạng thái" --option "Được phép sử dụng"`.
- **Lưu.** Chạy `B click --role button --name "Lưu"`, `B wait-text "Thuốc kiểm chứng VX1"`, `B screenshot --path vat-tu/02-sau-luu.png`. Ngăn kéo đóng, dòng mới hiện trong bảng.
- **Tác dụng phụ.** Chạy `V psql "select name, phi_days, tenant_id from material where name='Thuốc kiểm chứng VX1'"` và `V psql "select action, entity from audit_log order by created_at desc limit 1"`. `phi_days` = 9, `tenant_id` = `00000000-0000-7000-8000-000000000001`; audit là `vat_tu.tao` / `material`.
- **Cách ly đơn vị.** Chạy `B logout-all`, `B dev-login --email admin@htx-b.local`, `B goto /quan-ly/vat-tu`, `B text`. Không có "Thuốc kiểm chứng VX1".

## Gotchas

- "Nhóm" và "Trạng thái" là `<select>` gốc: dùng `B select`, không dùng `B fill`.
- Nút lưu trong ngăn kéo vật tư tên đúng "Lưu"; ở ngăn kéo khác có thể là "Lưu nông hộ"... Dùng tên đầy đủ để không bấm nhầm.
- "Thời gian cách ly" bắt buộc khi trạng thái là "Được phép sử dụng"; đổi trạng thái thì yêu cầu thay đổi.
- Thuốc của danh mục dùng chung (`tenant_id` trống) do khu nền tảng quản lý, HTX không sửa được; ngăn kéo sửa của chúng khác ngăn kéo thêm.
- `wait-text` chỉ xem chữ hiển thị, không xem giá trị trong ô nhập, nên tên trong ô chưa lưu không làm nó qua nhầm.
