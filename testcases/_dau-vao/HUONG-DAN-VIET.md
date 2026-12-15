# Quy tắc viết test case

Áp dụng cho mọi tệp `testcases/<khu>.yaml`. Kiểm bằng `python3 automation/testcase.py --khu <KHU>`: xong khi in `0 lỗi, 0 lỗ hổng coverage`.

## Đầu vào

| Tệp | Dùng để |
|---|---|
| `testcases/_dau-vao/<khu>.yaml` | Phiếu việc: mục SRS (MF/AF/EX) phải phủ kèm trạng thái mobile, màn, câu hỏi mở. Sinh tự động, không sửa. |
| `requirements/uc/<UC>.yaml` | Luồng SRS đầy đủ: bước, quy tắc BR, ngoại lệ EX kèm thông báo nguyên văn, dòng đối chiếu. |
| `requirements/man-hinh.yaml` | Đặc tả rút gọn từng màn: route, trường nhập và lỗi nguyên văn, hành động, "Khác SRS", gợi ý kiểm thử. |
| `requirements/cau-hoi-mo.yaml` | Điểm nghi lỗi đội phát triển tự ghi. Ưu tiên kiểm. |
| SUT `/Users/macos/Downloads/truyXuatNongsan/apps/mobile/docs/dac-ta-man-hinh/<khu>.md` | Đặc tả đầy đủ (chỉ đọc). |
| SUT `apps/mobile/docs/huong-dan-kiem-thu.md` mục 5 | Ca chung (quyền, mạng, phiên, giao diện). |
| `testcases/01-cong-khai-va-xac-thuc.yaml` (3 ca đầu) | Mẫu văn phong và độ chi tiết. |

## Thước đo đúng/sai

SRS là thước đo (oracle). `mong_doi` ghi hành vi SRS yêu cầu. Khi đặc tả mobile ghi khác SRS ("Khác SRS", trạng thái "Một phần"/"Chưa làm") thì vẫn ghi theo SRS và thêm `ghi_chu: Đặc tả mobile ghi <khác gì> → dự kiến Fail`. Không đoán kết quả chạy.

| Trạng thái mobile của mục | Cách viết |
|---|---|
| Đủ | Ca chạy bình thường. |
| Một phần, Chưa làm, (chưa đối chiếu) | Ca chạy bình thường theo SRS; ghi chú chỗ lệch nếu đặc tả đã nêu. |
| Bỏ (đã duyệt) | Có ca, `thuc_thi: khong-chay`, `ly_do_khong_chay: Đã duyệt bỏ trên mobile (doi-chieu-srs.md, <trạng thái/ghi chú>)`. |
| Chỉ xem (đã duyệt) | Phần xem: ca chạy. Phần ghi (tạo/sửa/xóa): `khong-chay`, lý do "Chỉ xem trên mobile, thao tác ghi làm trên web (đã duyệt)". |

## Trường của một ca

| Trường | Bắt buộc | Giá trị |
|---|---|---|
| `ma` | Có | `TC-<mã màn chính>-NN` (NN đánh từ 01 theo từng màn), ví dụ `TC-MB-NH-03-01`, `TC-MB-QL-LT02-04`, `TC-TP-BĐ-01`. Nhóm chung: `TC-CHUNG-<NHÓM>-NN`. Màn trong mã phải có trong `man`. |
| `ten` | Có | Một câu nêu hành vi được kiểm. |
| `uc` | Có | Mã UC (`UC_NT_01`), nhóm chung ghi `CHUNG`. |
| `muc` | Có | Danh sách mục SRS của UC đó mà ca phủ: `MF01`, `AF02`, `EX03`, `BR04`, `MH01`. Nhóm chung: mã trong `requirements/chung.yaml` (`BR-C06`, `NFR01`, `PQ`). |
| `man` | Có (trừ nhóm chung) | Mã màn, ví dụ `[MB-XT-01]`. |
| `cau_hoi_mo` | Khi ca kiểm một câu hỏi mở | Ví dụ `[CH-CK-XT-04]`. |
| `loai` | Có | Một trong: Positive, Negative, Boundary, Security, Usability, Accessibility, Compatibility, Network, Permission, Performance. |
| `uu_tien` | Có | High (luồng chính, mất dữ liệu, bảo mật, câu hỏi mở nghi lỗi nặng), Normal (luồng thay thế, ngoại lệ), Low (hiển thị, chữ). |
| `thuc_thi` | Có | `tu-dong`, `tay`, `khong-chay` (xem dưới). |
| `ly_do_khong_chay` | Khi `khong-chay` | Lý do cụ thể. |
| `tien_dieu_kien` | Có | Tài khoản, dữ liệu, màn đang mở. |
| `du_lieu` | Nên có | Giá trị nhập cụ thể. |
| `buoc` | Có | Danh sách bước, mỗi bước một hành động người dùng làm được, dùng đúng tên nút/nhãn tiếng Việt có dấu. |
| `mong_doi` | Có | Kết quả quan sát được: màn, chữ, trạng thái nút, dữ liệu lưu. |
| `ghi_chu` | Tùy | Chỗ đặc tả mobile lệch SRS, mã dòng CSDL cần kiểm... |

## Chống bịa (script kiểm tự động)

Mọi chuỗi trong ngoặc kép ở `mong_doi` phải có **nguyên văn** trong SRS, tài liệu mobile hoặc mã nguồn `apps/mobile/src` ở commit ghim. Chỉ đặt trong ngoặc kép chữ chép đúng từ nguồn (thông báo lỗi, tên nút, tiêu đề màn). Diễn giải thì không đặt ngoặc kép. Không tự đặt câu thông báo.

## Môi trường chạy và cách chọn `thuc_thi`

Bản cô lập (skill verify-agritrace): backend thật, CSDL trống mỗi lần dựng, Android emulator `Pixel_API_30` (Android 11, 320×640) chạy app qua Expo Go, công cụ tự động là Maestro (gõ được tiếng Việt, mở màn bằng deep link `exp://127.0.0.1:<metro>/--/<route>`).

- Dữ liệu sau khi dựng chỉ có seed: hai đơn vị (HTX Thí điểm, HTX B), tài khoản, vùng trồng, danh mục, nhật ký, sản phẩm mẫu. **Không có lô, tem, lượt quét**: ca cần chúng ghi tiền điều kiện "đã chạy `scripts/demo-data.mjs`".
- Tài khoản (mật khẩu `Admin@123`): `admin@htx-demo.local` (Quản trị HTX), `kythuat@htx-demo.local` (Kỹ thuật), `donggoi@htx-demo.local` (Đóng gói), `chixem@htx-demo.local` (Chỉ xem), `platform@agri.local` (Quản trị nền tảng), `admin@htx-b.local` (Quản trị HTX B, kiểm tách dữ liệu), `nongho@htx-demo.local` (Nông hộ, OTP qua số `0912345678`).
- OTP và thư (đặt lại mật khẩu, mời) vào hộp thư giả lập `/hop-thu`. Có đồng hồ demo để đặt "ngày hôm nay" (NFR08) cho ca cách ly.
- `tu-dong`: chạy được trên emulator bằng thao tác chạm, gõ, cuộn, deep link, đọc chữ màn.
- `tay`: chạy được trên emulator nhưng cần thao tác ngoài app hoặc khó tự động: bật/tắt mạng, hộp thoại quyền hệ thống, đổi cỡ chữ hệ thống, chọn tệp/ảnh, đo thời gian bằng mắt, so với web.
- `khong-chay`: mục "Bỏ"/phần ghi của "Chỉ xem", chỉ có trên iOS, cần máy thật (camera quét tem in thật, SMS, GPS thật, NFC), cần thao tác phá hủy ngoài phạm vi. Lý do phải cụ thể.

## Độ phủ và độ chi tiết

- Mỗi mục trong `muc_can_phu`, mỗi màn trong `man_can_phu`, mỗi câu hỏi trong `cau_hoi_mo_can_phu` có ít nhất một ca. Một ca có thể phủ vài mục khi cùng một hành vi, nhưng mỗi ca kiểm **một** hành vi.
- Ngoại lệ EX có thông báo: một ca riêng, `mong_doi` chép thông báo nguyên văn.
- Trường nhập có ràng buộc: thêm ca biên (Boundary) cho độ dài, định dạng, giá trị nhỏ nhất/lớn nhất khi đặc tả nêu.
- Câu hỏi mở: viết ca tái hiện đúng tình huống câu hỏi mô tả; `uu_tien: High` nếu nghi mất dữ liệu, sai quyền, sai số liệu.
- Màn có vai trò khác nhau: thêm ca phân quyền (Chỉ xem không thấy nút ghi...).
- Không tạo ca trùng nhau. Không tạo ca không gắn mục SRS.
- Viết tiếng Việt có dấu.
