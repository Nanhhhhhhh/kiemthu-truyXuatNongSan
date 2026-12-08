# Đăng nhập cán bộ HTX

Cán bộ HTX đăng nhập bằng email và mật khẩu ở `/dang-nhap` (UC_NT_01), được đưa vào khu quản trị theo vai trò, thấy thông báo chuẩn khi sai mật khẩu, và đăng xuất từ menu người dùng ở đầu trang.

## Sub-features

- `dang-nhap-mo` mở form đăng nhập, tab "Cán bộ HTX" chọn sẵn.
- `dang-nhap-sai` mật khẩu sai hiện thông báo chung, ở lại trang.
- `dang-nhap-dung` mật khẩu đúng vào `/quan-ly/dashboard`, tạo phiên.
- `dang-nhap-next` mở trang cần đăng nhập thì bị chuyển tới `/dang-nhap?next=...`.
- `dang-xuat` đăng xuất từ menu người dùng, thu hồi phiên.

## How to get to it (user POV)

- Gõ `/dang-nhap`, hoặc bấm "Đăng nhập" ở đầu trang công khai.
- Mở thẳng một trang `/quan-ly/...` khi chưa đăng nhập (bị đẩy về `/dang-nhap?next=...`).
- Đăng xuất: bấm khối tên đơn vị/vai trò ở đầu trang quản trị, chọn "Đăng xuất".

## Driving it with verify-agritrace

Preconditions:

- `V doctor` exit 0.
- Tài khoản seed `admin@htx-demo.local`, mật khẩu `SEED_ADMIN_PASSWORD` trong `.env` (mặc định `Admin@123`).
- `B logout-all` đã chạy.

- **Mở form.** Vào trang đăng nhập. Chạy `B goto /dang-nhap` và `B text --path dang-nhap/01-form.txt`. Chữ trang có "Cán bộ HTX", "Nông hộ", "Tài khoản", "Mật khẩu", "Vào bảng điều khiển".
- **Sai mật khẩu.** Chạy `B fill --label "Tài khoản" --value admin@htx-demo.local`, `B fill --label "Mật khẩu" --value sai-mat-khau-1`, `B click --role button --name "Vào bảng điều khiển"`, `B wait-text "Tài khoản hoặc mật khẩu không đúng."`, `B screenshot --path dang-nhap/02-sai-mat-khau.png`. URL vẫn là `/dang-nhap`, ô mật khẩu bị xóa.
- **Đúng mật khẩu.** Chạy `B fill --label "Mật khẩu" --value 'Admin@123'`, `B click --role button --name "Vào bảng điều khiển"`, `B wait-url /quan-ly/dashboard`, `B text --path dang-nhap/03-sau-dang-nhap.txt`, `B screenshot --path dang-nhap/03-sau-dang-nhap.png`. Menu trái có "Tổng quan" … "Audit log", đầu trang có "HTX Thí điểm (dữ liệu mẫu)" / "Quản trị HTX".
- **Phiên đúng người.** Chạy `B eval "fetch('/api/session').then(r=>r.json())"`. `role` là `TENANT_ADMIN`, `tenantName` là `HTX Thí điểm (dữ liệu mẫu)`.
- **Tác dụng phụ đăng nhập.** Chạy `V psql "select u.email, r.created_at, r.revoked_at from refresh_token r join app_user u on u.id=r.user_id order by r.created_at desc limit 1"`. Một dòng mới của `admin@htx-demo.local`, `revoked_at` trống.
- **Đăng xuất.** Chạy `B click --role button --name "HTX Thí điểm (dữ liệu mẫu)" --prefix`, `B click --role menuitem --name "Đăng xuất"`, `B wait-url /dang-nhap`. Rồi `V psql` câu trên: `revoked_at` đã có giá trị.
- **Bị chặn khi chưa đăng nhập.** Chạy `B goto /quan-ly/dashboard` rồi `B url`. URL là `/dang-nhap?next=%2Fquan-ly%2Fdashboard`.

## Gotchas

- Nút mở menu người dùng không có `aria-label`; tên của nó là cả khối chữ "HTX Thí điểm (dữ liệu mẫu) Quản trị HTX NV", nên phải `--prefix`. Trên khổ < 1024px menu nằm trong ngăn "Mở menu" và đăng xuất là `button` "Đăng xuất", không phải `menuitem`.
- Trang có khối "Đăng nhập nhanh (bản demo)" (vì `DEVTOOLS_ENABLED=true`). Không bấm nó khi chứng minh đăng nhập; nó đi `/api/dev/login`, không qua mật khẩu và không tạo `refresh_token`.
- Sai mật khẩu 5 lần khóa tài khoản 15 phút (`AUTH_LOGIN_MAX_FAILURES`, `AUTH_LOGIN_LOCK`). Chỉ thử sai một lần mỗi run; bị khóa thì `V down` + `V up`.
- Giới hạn 30 lần đăng nhập/phút/IP (`AUTH_IP_LIMIT_PER_MINUTE`).
- Đăng nhập nông hộ là tab "Nông hộ" với OTP gửi vào `/api/dev/inbox`; chưa có công thức ở đây.
