# Yêu cầu app mobile (sinh tự động)

Sinh bởi `automation/trich_yeu_cau.py` từ SUT commit `0f65843`. **Không sửa tay**: sửa script rồi chạy lại.

Nguồn: SRS `docs/srs/srs.md` (thước đo đúng/sai), `apps/mobile/docs/doi-chieu-srs.md` (mục SRS → màn → trạng thái), `apps/mobile/docs/dac-ta-man-hinh/*.md` (đặc tả màn, câu hỏi mở). Mỗi mục trong YAML có `nguon: tệp:dòng` để lần về gốc.

## Tự kiểm tra

| Kiểm tra | Kết quả | Chi tiết |
|---|---|---|
| Đủ 25 UC trong SRS | OK | 25 UC |
| Quy tắc chung BR-C01..14 và NFR01..08 | OK | BR-C 14, NFR 8, cộng mục phân quyền |
| Mọi dòng đối chiếu nằm đúng một chỗ | OK | 282 dòng, 2 ngoài UC |
| Dòng có trạng thái lạ: giữ trong UC, không đếm (theo quy ước của doi-chieu-srs.md) | OK | 90 UC_NT_01 AF07 Nông hộ đăng xuất: '(ngoài phạm vi tệp này)' |
| Tổng số dòng theo trạng thái khớp bảng Tóm tắt | OK | Chỉ xem 5 (Tóm tắt ghi 6; lệch đã biết: Bảng SX chỉ có 2 dòng 'Chỉ xem' (dòng 192, 196). Dòng 193 trạng thái 'Bỏ', ghi chú 'Chỉ xem trên mobile'); Bỏ 18 (Tóm tắt ghi 17; lệch đã biết: Bảng SX có 8 dòng 'Bỏ' (165, 183, 187, 189, 193, 194, 195, 197)) |
| Số câu hỏi mở khớp bảng Tóm tắt | OK | 65/65 |
| Khu CK-XT: số dòng khớp Tóm tắt | OK | khớp hết Đủ 49, Một phần 20, Chỉ xem 1, Bỏ 3, Chưa làm 4 |
| Khu CK-XT: số câu hỏi mở khớp Tóm tắt | OK | 12 |
| Khu NH: số dòng khớp Tóm tắt | OK | khớp hết Đủ 26, Một phần 7, Chỉ xem 0, Bỏ 1, Chưa làm 0 |
| Khu NH: số câu hỏi mở khớp Tóm tắt | OK | 10 |
| Khu SX: số dòng khớp Tóm tắt | OK | Chỉ xem 2 (Tóm tắt ghi 3; lệch đã biết: Bảng SX chỉ có 2 dòng 'Chỉ xem' (dòng 192, 196). Dòng 193 trạng thái 'Bỏ', ghi chú 'Chỉ xem trên mobile'); Bỏ 8 (Tóm tắt ghi 7; lệch đã biết: Bảng SX có 8 dòng 'Bỏ' (165, 183, 187, 189, 193, 194, 195, 197)) |
| Khu SX: số câu hỏi mở khớp Tóm tắt | OK | 15 |
| Khu QL: số dòng khớp Tóm tắt | OK | khớp hết Đủ 40, Một phần 18, Chỉ xem 0, Bỏ 1, Chưa làm 4 |
| Khu QL: số câu hỏi mở khớp Tóm tắt | OK | 13 |
| Khu QT-NT: số dòng khớp Tóm tắt | OK | khớp hết Đủ 29, Một phần 10, Chỉ xem 2, Bỏ 5, Chưa làm 7 |
| Khu QT-NT: số câu hỏi mở khớp Tóm tắt | OK | 15 |
| Mã màn trong bảng đối chiếu đều có mục đặc tả | OK | không thiếu |
| Dòng thuộc UC đều tách được mã mục SRS (MF/AF/EX/BR/MH) | OK | 4 dòng chỉ có mô tả chữ, giữ nguyên văn ở muc_srs |

## Ma trận truy vết UC

Cột trạng thái đếm dòng đối chiếu. "Chưa đối chiếu" là số mục MF/AF/EX của SRS không dòng nào nhắc tới: test case vẫn phải phủ chúng, lấy SRS làm thước đo.

| UC | Tên | Đủ | Một phần | Chỉ xem | Bỏ | Chưa làm | Chưa đối chiếu | Màn |
|---|---|---|---|---|---|---|---|---|
| [UC_NT_01](uc/UC_NT_01.yaml) | Đăng nhập, đăng xuất, quên mật khẩu | 9 | 7 |  | 1 | 1 |  | MB-CK-01, MB-NH-08, MB-NT-09, MB-XT-01, MB-XT-02, MB-XT-03, MB-XT-06 |
| [UC_NT_02](uc/UC_NT_02.yaml) | Quản lý tài khoản và phân quyền | 8 | 3 |  |  | 2 | 2 | MB-QT-01, MB-QT-03, MB-QT-04, MB-QT-05, MB-XT-04 |
| [UC_NT_03](uc/UC_NT_03.yaml) | Cập nhật hồ sơ đơn vị | 5 | 3 |  |  | 2 |  | MB-QT-02 |
| [UC_NT_04](uc/UC_NT_04.yaml) | Đăng ký đơn vị thí điểm | 8 | 1 |  |  |  |  | MB-CK-10 |
| [UC_NT_05](uc/UC_NT_05.yaml) | Duyệt đơn vị đăng ký | 7 | 3 |  | 1 |  |  | MB-NT-01, MB-NT-02, MB-NT-09 |
| [UC_NT_06](uc/UC_NT_06.yaml) | Quản lý danh mục dùng chung và quy trình chuẩn | 4 |  | 1 | 3 | 1 | 2 | MB-NT-03, MB-NT-04, MB-NT-05, MB-NT-06 |
| [UC_NT_07](uc/UC_NT_07.yaml) | Tra cứu audit log | 5 | 1 |  | 1 | 2 | 2 | MB-QT-06 |
| [UC_SX_01](uc/UC_SX_01.yaml) | Quản lý vùng trồng, cơ sở và thửa | 9 | 3 |  | 1 |  |  | MB-SX-01, MB-SX-02, MB-SX-03, MB-SX-04, MB-SX-05, MB-SX-06, TP-BĐ |
| [UC_SX_02](uc/UC_SX_02.yaml) | Quản lý nông hộ | 8 | 2 |  |  | 1 |  | MB-SX-07, MB-SX-08, MB-SX-09, TP-TEP |
| [UC_SX_03](uc/UC_SX_03.yaml) | Quản lý danh mục vật tư | 7 | 1 |  | 3 |  |  | MB-SX-10, MB-SX-11, MB-SX-12 |
| [UC_SX_04](uc/UC_SX_04.yaml) | Quản lý quy trình mẫu và biểu mẫu |  | 1 | 2 | 4 |  |  | MB-SX-13, MB-SX-14 |
| [UC_SX_05](uc/UC_SX_05.yaml) | Quản lý sản phẩm, chứng nhận, kiểm nghiệm | 9 | 2 |  |  | 1 |  | MB-SX-01, MB-SX-15, MB-SX-16, MB-SX-17, MB-SX-18, MB-SX-19, TP-TEP |
| [UC_NK_01](uc/UC_NK_01.yaml) | Nông hộ ghi nhật ký canh tác | 18 | 3 |  |  |  |  | MB-NH-01, MB-NH-02, MB-NH-03, MB-NH-04, MB-NH-05, MB-NH-06, MB-NH-07, MB-NH-08 |
| [UC_NK_02](uc/UC_NK_02.yaml) | Nông hộ ghi thu hoạch khi còn cách ly | 8 | 4 |  | 1 |  | 3 | MB-NH-02, MB-NH-03, MB-NH-07 |
| [UC_NK_03](uc/UC_NK_03.yaml) | Duyệt và điều chỉnh nhật ký | 8 | 5 |  |  |  |  | MB-QL-NK01, MB-QL-NK02 |
| [UC_NK_04](uc/UC_NK_04.yaml) | Nhập hộ nhật ký | 8 | 3 |  |  |  | 1 | MB-QL-NK03, MB-QL-NK04 |
| [UC_LT_01](uc/UC_LT_01.yaml) | Tạo lô thu hoạch | 4 | 3 |  |  |  | 1 | MB-QL-LT01, MB-QL-LT02, MB-QL-LT03, MB-QL-LT04 |
| [UC_LT_02](uc/UC_LT_02.yaml) | Tách, gộp, đóng gói lô | 4 | 1 |  |  |  | 1 | MB-QL-LT01, MB-QL-LT04, MB-QL-LT05, MB-QL-LT06, MB-QL-LT07 |
| [UC_LT_03](uc/UC_LT_03.yaml) | Phát hành và quản lý vòng đời tem QR | 6 | 2 |  |  |  | 2 | MB-QL-LT01, MB-QL-LT08, MB-QL-LT09, MB-QL-LT10 |
| [UC_LT_04](uc/UC_LT_04.yaml) | Xử lý cảnh báo tem | 5 | 1 |  |  | 2 | 1 | MB-QL-CB01, MB-QL-CB02, MB-QL-CB03, MB-QL-CB04, MB-QL-CB05, MB-QL-LT01 |
| [UC_CK_01](uc/UC_CK_01.yaml) | Xem trang chủ | 5 | 2 | 1 | 1 |  | 3 | MB-CK-01, MB-CK-02, MB-CK-03, MB-CK-07, MB-CK-08, MB-CK-09, MB-CK-10, MB-NT-07, MB-XT-01 |
| [UC_CK_02](uc/UC_CK_02.yaml) | Tra cứu nguồn gốc | 10 | 4 |  |  | 1 | 1 | MB-CK-01, MB-CK-02, MB-CK-03, MB-CK-04, MB-CK-05, MB-CK-06, MB-CK-07 |
| [UC_CK_03](uc/UC_CK_03.yaml) | Xem hành trình sản phẩm và tự kiểm chứng | 9 | 5 |  | 1 | 2 |  | MB-CK-04, MB-CK-05, MB-CK-07 |
| [UC_CK_04](uc/UC_CK_04.yaml) | Báo tem nghi giả | 8 | 1 |  | 1 |  |  | MB-CK-07, MB-QL-CB04, MB-QL-CB05 |
| [UC_CK_05](uc/UC_CK_05.yaml) | Xem tổng quan và xuất báo cáo | 4 | 3 |  |  | 2 | 2 | MB-QL-TQ01 |

Dòng đối chiếu không thuộc UC nào: 2 (xem [ngoai-uc.yaml](ngoai-uc.yaml)).

## Màn theo khu

| Khu | Số màn | Có trường nhập | Câu hỏi mở |
|---|---|---|---|
| Công khai và xác thực (CK-XT) | 16 | 7 | 12 |
| Nông hộ (NH) | 8 | 2 | 10 |
| Quản lý – sản xuất (SX) | 19 | 7 | 15 |
| Quản lý – nhật ký, lô, tem (QL) | 20 | 12 | 13 |
| Quản trị đơn vị và nền tảng (QT-NT) | 15 | 5 | 15 |

Chi tiết: [man-hinh.yaml](man-hinh.yaml), [cau-hoi-mo.yaml](cau-hoi-mo.yaml).
