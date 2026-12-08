# Mobile: đăng nhập cán bộ HTX

Trên app Android, cán bộ HTX đăng nhập bằng email và mật khẩu ở màn "Đăng nhập" (UC_NT_01), vào khu quản lý với các tab Tổng quan, Nhật ký, Quét, Lô & tem, Thêm, thấy thông báo chuẩn khi sai mật khẩu, và đăng xuất ở cuối tab "Thêm".

## Sub-features

- `m-dang-nhap-sai` mật khẩu sai hiện "Tài khoản hoặc mật khẩu không đúng.", ở lại màn.
- `m-dang-nhap-dung` mật khẩu đúng vào tab "Tổng quan" của khu quản lý, tạo phiên.
- `m-dang-xuat` "Đăng xuất" ở cuối tab "Thêm" đưa về trang công khai, thu hồi phiên.
- `m-dang-nhap-nhanh` "Đăng nhập nhanh tài khoản demo" (chỉ bản dev, không dùng làm bằng chứng).

## How to get to it (user POV)

- Mở app lần đầu (chưa đăng nhập): màn "Đăng nhập", tab "Cán bộ HTX" chọn sẵn.
- Từ trang công khai của app: nút "Đăng nhập".
- Đăng xuất: tab "Thêm" ở thanh dưới, cuộn tới cuối, "Đăng xuất".

## Driving it with verify-agritrace

Preconditions:

- `V up` rồi `M up` đã in SẴN SÀNG, `M doctor` exit 0.
- App đang ở màn "Đăng nhập" (máy read-only nên mỗi `M up` bắt đầu chưa đăng nhập).
- Tài khoản seed `admin@htx-demo.local`, mật khẩu `Admin@123`.

- **Màn đăng nhập.** Chạy `M text --path dang-nhap/01-form.txt`. Có `desc="Cán bộ HTX"`, `desc="Nông hộ"`, `[EditText] ... desc="Tài khoản"`, `desc="Mật khẩu"`, "Vào bảng điều khiển".
- **Sai mật khẩu.** Chạy `M fill --desc "Tài khoản" --value admin@htx-demo.local`, `M fill --desc "Mật khẩu" --value sai-mat-khau-1`, `M tap --desc "Vào bảng điều khiển"`, `M wait-text "Tài khoản hoặc mật khẩu không đúng."`, `M screenshot --path dang-nhap/02-sai-mat-khau.png`. Khung báo lỗi đỏ hiện dưới ô mật khẩu.
- **Đúng mật khẩu.** Chạy `M fill --desc "Mật khẩu" --value 'Admin@123'`, `M tap --desc "Vào bảng điều khiển"`, `M wait-text "Tổng quan"`, `M text --path dang-nhap/03-sau-dang-nhap.txt`, `M screenshot --path dang-nhap/03-sau-dang-nhap.png`. Có "HTX Thí điểm (dữ liệu mẫu)", "Lô đang mở", thanh tab "Tổng quan / Nhật ký / Quét / Lô & tem / Thêm".
- **Phiên do app native tạo.** Chạy `V psql "select u.email, r.created_at, r.revoked_at, r.user_agent from refresh_token r join app_user u on u.id=r.user_id order by r.created_at desc limit 1"`. Dòng mới của `admin@htx-demo.local`, `user_agent` bắt đầu bằng `okhttp/`, `revoked_at` trống.
- **Đăng xuất.** Chạy `M tap --text "Thêm"`, `M tap --text "Đăng xuất" --timeout 40000` (helper tự cuộn tới cuối), `M wait-text "Quét tem QR"`, `M screenshot --path dang-nhap/04-sau-dang-xuat.png`. App về trang công khai "Biết rõ nông sản bạn mua đến từ đâu" có nút "Đăng nhập". Chạy lại câu `V psql` trên: `revoked_at` đã có giá trị.

## Gotchas

- Sau khi nút từng ở trạng thái tải, RN Android để `content-desc` của nút là `busy`. `M tap --desc` tự rơi về khớp chữ hiển thị; đừng dựa vào `desc` của nút trong `M text`.
- Bàn phím ảo che nửa dưới màn và các ô bị che **không có** trong cây giao diện. `M fill` tự ẩn bàn phím sau khi gõ; tự gõ bằng adb thì phải ẩn trước khi tìm phần tử tiếp theo.
- `adb input text` không gõ được chữ có dấu: mật khẩu, email phải là ASCII (seed đã vậy).
- Sau đăng xuất app về **trang công khai**, không về màn "Đăng nhập" như web.
- Sai mật khẩu 5 lần khóa tài khoản 15 phút; khóa chung với web vì cùng backend.
- AVD `Pixel_API_30` có màn 320×640: chữ dài xuống dòng, nhiều mục nằm dưới màn đầu. `M tap` cuộn tìm, nhưng nên đặt `--timeout` dài hơn (30–40s) cho mục ở cuối danh sách.
