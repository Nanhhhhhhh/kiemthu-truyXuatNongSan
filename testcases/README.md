# Test case app mobile

Nguồn chuẩn: `testcases/<khu>.yaml`. CSV Zephyr và tệp này sinh bởi `automation/testcase.py` (SUT `0f65843`). Phiếu việc từng khu ở `_dau-vao/`.

**Tổng 391 ca.** Lỗi kiểm tra: 0. Lỗ hổng coverage: 0.

## Theo khu

| Khu | Owner | Ca | Tự động | Tay | Không chạy | High |
|---|---|---|---|---|---|---|
| Công khai và xác thực | Bá Bách | 97 | 66 | 24 | 7 | 23 |
| Nông hộ | Đoàn Huy | 34 | 14 | 18 | 2 | 13 |
| Quản lý – sản xuất | Đoàn Huy | 69 | 42 | 23 | 4 | 19 |
| Quản lý – nhật ký, lô, tem | Hoàng Nam | 100 | 77 | 22 | 1 | 39 |
| Quản trị đơn vị và nền tảng | Nam Anh | 67 | 48 | 14 | 5 | 18 |
| Chung và phi chức năng | Nam Anh | 24 | 14 | 7 | 3 | 13 |

## Theo loại

| Loại | Ca |
|---|---|
| Positive | 137 |
| Negative | 124 |
| Network | 34 |
| Security | 23 |
| Usability | 22 |
| Permission | 22 |
| Boundary | 14 |
| Compatibility | 9 |
| Performance | 5 |
| Accessibility | 1 |

## Theo owner

| Owner | Ca |
|---|---|
| Đoàn Huy | 103 |
| Hoàng Nam | 100 |
| Bá Bách | 97 |
| Nam Anh | 91 |

## Coverage theo UC

| UC | Tên | Ca |
|---|---|---|
| UC_CK_01 | Xem trang chủ | 13 |
| UC_CK_02 | Tra cứu nguồn gốc | 16 |
| UC_CK_03 | Xem hành trình sản phẩm và tự kiểm chứng | 18 |
| UC_CK_04 | Báo tem nghi giả | 11 |
| UC_CK_05 | Xem tổng quan và xuất báo cáo | 12 |
| UC_LT_01 | Tạo lô thu hoạch | 13 |
| UC_LT_02 | Tách, gộp, đóng gói lô | 13 |
| UC_LT_03 | Phát hành và quản lý vòng đời tem QR | 18 |
| UC_LT_04 | Xử lý cảnh báo tem | 14 |
| UC_NK_01 | Nông hộ ghi nhật ký canh tác | 21 |
| UC_NK_02 | Nông hộ ghi thu hoạch khi còn cách ly | 13 |
| UC_NK_03 | Duyệt và điều chỉnh nhật ký | 14 |
| UC_NK_04 | Nhập hộ nhật ký | 16 |
| UC_NT_01 | Đăng nhập, đăng xuất, quên mật khẩu | 28 |
| UC_NT_02 | Quản lý tài khoản và phân quyền | 19 |
| UC_NT_03 | Cập nhật hồ sơ đơn vị | 17 |
| UC_NT_04 | Đăng ký đơn vị thí điểm | 11 |
| UC_NT_05 | Duyệt đơn vị đăng ký | 13 |
| UC_NT_06 | Quản lý danh mục dùng chung và quy trình chuẩn | 8 |
| UC_NT_07 | Tra cứu audit log | 10 |
| UC_SX_01 | Quản lý vùng trồng, cơ sở và thửa | 23 |
| UC_SX_02 | Quản lý nông hộ | 14 |
| UC_SX_03 | Quản lý danh mục vật tư | 11 |
| UC_SX_04 | Quản lý quy trình mẫu và biểu mẫu | 5 |
| UC_SX_05 | Quản lý sản phẩm, chứng nhận, kiểm nghiệm | 16 |
