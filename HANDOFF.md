# HANDOFF: kiemthu-truyXuatNongSan

Đọc hết tệp này trước khi làm tiếp. Cập nhật: 2026-12-16 (**HOÀN TẤT TOÀN BỘ 7 BƯỚC VÒNG 1 + BỘ 25 SLIDE PPTX + BÁO CÁO HTML CHI TIẾT** — đã kiểm 0 lỗi và dừng sạch mọi tiến trình/container; nhánh `buoc-1-4`; **đã push** lên repo công khai `https://github.com/Nanhhhhhhh/kiemthu-truyXuatNongSan` (remote `origin`; PR #1 đã gộp vào `main` bằng merge commit `879d9c6` ngày 2026-12-16, `main` và `buoc-1-4` cùng nội dung; làm tiếp trên `main` hoặc nhánh mới từ `main`)).

## Mở rộng bộ thuyết trình từ 20 lên 25 slide (2026-12-16)

- Mở rộng bộ slide tại `presentation/BaoCao_KiemThu_truyXuatNongSan.pptx` từ 20 lên **25 trang** (+5 trang mới), giữ nguyên mọi chỉnh sửa trước đó (lọc công khai 0 lộ chi tiết nội bộ, 3 ảnh chụp thật Jira/Zephyr tự cắt lấp đầy khung ở Slide 20–22, bỏ dòng "Mời đặt câu hỏi" ở Slide 25, giữ `presentation/` và `BAO_CAO_KIEM_THU.*` ngoài git theo `.git/info/exclude`):
  - **Slide 03 (mới):** Bản đồ hệ thống SUT (4 vai trò nối tiếp 6 khu, 78 màn hình + 2 thành phần dùng chung, sơ đồ `ban_do_sut.png`).
  - **Slide 06 (mới):** Kế hoạch kiểm thử 10 mục trên Test Plan `TXNS-P1` (Trong/Ngoài phạm vi, 3 cổng Bắt đầu / Dừng / Phát hành, 3 rủi ro & cách đỡ).
  - **Slide 11 (mới):** Kiến trúc môi trường cô lập `verify-agritrace` và 10 thao tác `api.js` (sơ đồ 3 lớp `kien_truc_moi_truong.png`).
  - **Slide 14 (mới):** Tiến độ thực thi theo ngày (08–13/12, biểu đồ cột chồng gốc) và cơ cấu minh bạch 130 ca Not Executed (22 không chạy + 108 ca tay phân theo 6 khu).
  - **Slide 23 (mới):** Truy vết hai chiều 5 mắt xích (`truy_vet_kiem_chung.png`), kiểm chứng 1 lệnh (`kiem_tat_ca.py`) và chế độ trình diễn trực tiếp trên Android (`CUA_SO=1` + `chay_ca.py --demo`).
- Chia gọn mã sinh slide thành 3 mô-đun `automation/slide_phan1.py` (01–08), `automation/slide_phan2.py` (09–16), `automation/slide_phan3.py` (17–25); cập nhật `kiem_slide.py` và `kiem_tat_ca.py` đọc số slide động từ `sinh_slide.BUILDERS` (không còn gán cứng 20); cập nhật `do_hoa_slide.py`, `bao_cao_html.py`, `html_noi_dung.py` và `README.md` sang 25 slide.
- Kiểm chứng: `kiem_slide.py` → `0 lỗi OOXML, 0 lỗi nội dung` (25/25 trang đã duyệt ảnh PNG trực quan), `ruff check` → `0 lỗi`, `python3 automation/kiem_tat_ca.py --offline` → `7/7 OK, 0 mục lệch`.

## Làm sạch sản phẩm công khai (2026-12-16)

- Repo GitHub đã chuyển **công khai** (2026-12-16). Quyết định của người dùng: slide, HTML, README, báo cáo MD và Jira/Zephyr chỉ trình bày bộ 391 ca; ghi chú nội bộ về quá trình chọn bộ ca để ở tệp md **chỉ có trên máy** (khai báo trong `.git/info/exclude`, không trong `.gitignore`). Giữ nguyên lịch sử git.
- Slide 6 đổi thành "391 test case phủ 100% SRS" (nguồn yêu cầu → kiểm tự động → 391 ca). HTML còn 7 quyết định và 9 câu Q&A, số đếm tính từ dữ liệu.
- `kiem_tat_ca.py` có thêm mục "Không lộ chi tiết nội bộ": quét chữ slide (kể cả Speaker Notes) và mọi tệp sẽ lên repo; lộ thì báo `LỆCH`.
- **Chờ người dùng:** xóa trên giao diện Zephyr các test case không thuộc bộ vòng 1 cùng thư mục chứa chúng (API v2 không xóa được, `DELETE` trả 405). Tới khi xóa xong, `zephyr_kiem.py` và `kiem_tat_ca.py` bản đủ sẽ báo lệch, đó là đúng.

## Báo cáo, slide ra khỏi repo; Objective của Test Plan (2026-12-16)

- `BAO_CAO_KIEM_THU.md`, `BAO_CAO_KIEM_THU.html` và cả thư mục `presentation/` đã gỡ khỏi repo (vẫn ở máy, khai báo trong `.git/info/exclude`), theo yêu cầu người dùng; lịch sử git cũ vẫn còn chúng. README ghi báo cáo và slide nộp riêng. `kiem_tat_ca.py` vẫn quét chúng nếu có trên máy và bỏ qua phần so nguồn trên máy không có.
- Objective của `TXNS-P1` cần đủ 10 mục kế hoạch (nội dung ở `PLAN_MUC_TIEU`, in bằng `python3 automation/zephyr_exec.py --muc-tieu`). API Zephyr không sửa được Plan (`PUT` 405) nên người dùng đã dán trên giao diện (2026-12-16); `zephyr_exec.py --kiem` → 0 chỗ lệch, 11/11 dòng khớp `PLAN_MUC_TIEU`.

## Traceability của Cycle và Plan (2026-12-16)

- `TXNS-R1` và `TXNS-P1` liên kết tới 26 Story và web link Dashboard 10034 (`ensure_links` trong `zephyr_exec.py`, chạy lại không tạo trùng; `--kiem` báo nếu thiếu). Plan không có endpoint `GET /links`, đọc liên kết từ `GET /testplans/{key}`.
- Zephyr chỉ còn đúng 391 test case của bộ vòng 1 (người dùng đã archive các ca thừa trên giao diện 2026-12-16; API không liệt kê ca đã archive). `zephyr_kiem.py` → 391 ca, 0 chỗ lệch.

## Bằng chứng và kết quả từng bước trên execution Zephyr (2026-12-16)

- API Zephyr v2 không cho tải tệp lên execution (`POST`/`PUT .../attachments` trả 405, chỉ `GET` được). Thay vào đó comment của 71 execution Fail có link tới từng ảnh của đúng ca đó trên bug Jira (lọc tên tệp theo mã ca). Kiểm 2026-12-16: 71/71 ca Fail có link ảnh.
- Kết quả từng bước: Pass thì mọi bước Pass; Fail thì các bước trước Pass, bước cuối Fail với Actual result = phần thực tế của bug kèm mã Jira. Not Executed giữ nguyên.
- Bẫy: ghi `PUT /testexecutions/{key}/teststeps` làm Zephyr đặt executedBy = tài khoản gọi API; `zephyr_exec.py` ghi bước trước rồi ghi lại execution. `--kiem` so cả comment và từng bước → 0 chỗ lệch.

## Kiểm tổng và README (2026-12-15)

- **`python3 automation/kiem_tat_ca.py`**: một lệnh kiểm 10 mục, thoát 1 nếu có chỗ lệch. Nó chạy song song 5 lệnh `--kiem` có sẵn và `kiem_slide.py`, sinh lại báo cáo MD, báo cáo HTML và chữ slide trong bộ nhớ để so với tệp trong repo, rồi đếm độc lập Pass/Fail/NE/Bug. Thêm `--offline` thì bỏ 4 lệnh gọi API, chạy khoảng 8 giây; chạy đủ mất khoảng 9 phút, chủ yếu do API Zephyr. Lần chạy 2026-12-15 cho 10/10 OK. Đã thử sửa tay một số trong `BAO_CAO_KIEM_THU.md`: lệnh báo `LỆCH` và thoát 1.
- **`README.md`** ở gốc repo cho người chấm: kết quả, liên kết, cấu trúc thư mục, cách kiểm lại.
- Ba bộ sinh (`bao_cao.py`, `bao_cao_html.py`, `sinh_slide.py`) tất định: sinh lại không đổi byte nào và không đụng `presentation/assets/`.

## Bộ slide thuyết trình và báo cáo HTML chi tiết (2026-12-15)

- **Template PPTX mã nguồn mở (MIT):** `presentation/templates/minimal_elegant_template.pptx` (từ `sky-awe/minimal-elegant-ppt-skill`, giấy phép ở `presentation/templates/LICENSE_minimal_elegant.txt`, tông xanh rừng `#315F4D` / `#20382F` / `#EDF2EE`, đã chuẩn hóa font sang `Arial` đủ dấu tiếng Việt).
- **Bộ 20 slide thuyết trình (`presentation/BaoCao_KiemThu_truyXuatNongSan.pptx`):** sinh tự động bởi `python3 automation/sinh_slide.py` (kèm `automation/do_hoa_slide.py`, `automation/du_lieu_trinh_bay.py`, `automation/pptx_khung.py`, `automation/slide_phan1.py`, `automation/slide_phan2.py`), nâng cấp nhịp bố cục đa dạng (Dark Hero nền gradient QR/lá, Split Two-Tone, Soft Sage thẻ nổi có bóng, White Data), 16 icon vector tròn, vòng đo Donut `72,8%`, luồng thiết kế test case (nguồn yêu cầu → kiểm tự động → 391 ca), lộ trình 7 bước, 4 thẻ thành viên avatar, battlecards chọn/loại, khung điện thoại giả lập cho 5 Bug High và cửa sổ trình duyệt macOS cho 3 slide Jira/Zephyr (16, 17, 18), kèm Speaker Notes đủ 20 trang.
  - Kiểm chứng: `python3 automation/kiem_slide.py` → `0 lỗi OOXML, 0 lỗi nội dung`; đã xuất và duyệt trực quan đủ 20/20 slide PNG qua `qlmanage`.
- **Báo cáo HTML tương tác độc lập (`BAO_CAO_KIEM_THU.html`):** sinh tự động bởi `python3 automation/bao_cao_html.py` (kèm `automation/html_noi_dung.py`, `automation/html_template.py`), đồng bộ bảng màu Agritech (Deep Pine, Emerald, Harvest Gold, Coral Red trên nền Soft Sage), tự chứa CSS/JS, tích hợp 4 vòng đo KPI SVG, sơ đồ 7 bước SVG bấm chọn, 4 thẻ thành viên avatar, battlecards 7 quyết định, 4 biểu đồ SVG, 7 ảnh điện thoại đặt trong khung bezel thật, 3 cửa sổ trình duyệt Jira/Zephyr, bộ lọc tìm kiếm 56 Bug, ma trận 26 UC và 9 câu Q&A bảo vệ.
  - Kiểm chứng: chạy trên headless Chrome cho `0 lỗi console JS`, render đủ 56 Bug, 26 UC, 7 bước quy trình, khớp 100% số liệu với `BAO_CAO_KIEM_THU.md` và bộ slide `.pptx`.
- **Ảnh Jira/Zephyr đã chèn (2026-12-16):** đủ 3 ảnh `01_dashboard.png`, `02_zephyr_cycle.png`, `03_jira_bug.png` do người dùng chụp từ Safari, đã cắt bỏ thanh menu/Safari/tab cá nhân. Slide 16–18 và HTML không còn khung trống. Bộ sinh slide nay lấp đầy khung ảnh (cắt đáy hoặc hai bên) và slide 16 bỏ câu hướng dẫn thả ảnh. Ảnh slide 17 là tab "Test cases 391" của `TXNS-R1` (thấy danh sách ca, nhãn, người phụ trách và "Total estimated time 25h 51m" khớp 1.551 phút ước lượng); số Pass/Fail chỉ có ở Test Player, không có trong ảnh.
- **Cập nhật ảnh Jira/Zephyr tự động:** chụp 3 ảnh đặt vào `presentation/jira_screenshots/` theo hướng dẫn trong `presentation/jira_screenshots/README.md` (`01_dashboard.png`, `02_zephyr_cycle.png`, `03_jira_bug.png`), rồi chạy lại `python3 automation/sinh_slide.py && python3 automation/bao_cao_html.py` để tự động chèn ảnh thay thế khung trống trên cả slide lẫn HTML.

## Trạng thái hoàn tất Vòng 1 (2026-12-14)

- **Token Jira:** đã lưu dự phòng bản cũ hết hạn sang `~/jira_token.txt.expired` và chép `~/new_jira_token.txt` sang `~/jira_token.txt` (không in, không commit).
- **Bước 6 XONG (commit `0e86a1c`):**
  - **Jira (`TXNS`):** `python3 automation/jira_bugs.py` đã tạo đủ **56 Bug (`TXNS-27..82`, theo thứ tự `BUG-01..56`)**: 5 High, 9 Medium, 42 Low; nhãn `BUG-nn`, `bug-vong-1`, `severity-major|minor|trivial`, UC; assignee = owner; link `Relates` tới 26 Story; đính kèm đủ **252 tệp bằng chứng** (8,25 MB, đoán MIME type, retry 429). Khóa Jira đã ghi ngược về `results/bugs.yaml` và id số lưu ở `automation/bugs_jira.json`. `jira_bugs.py --kiem` → `0 chỗ lệch`.
  - **Zephyr Scale (`TXNS`):** `python3 automation/zephyr_exec.py` đã tạo Test Plan **`TXNS-P1`** gắn Test Cycle **`TXNS-R1`** ("Vòng 1 - Kiểm thử app mobile (2026-12-08..13)") với đủ **391 execution** (190 Pass, 71 Fail, 130 Not Executed = 22 `khong-chay` + 108 `tay`), kế thừa đúng `estimatedTime`, `executionTime` = số giây đo thật, `executedById`/`assignedToId` = owner, và liên kết đủ **71/71 ca Fail** tới Bug Jira. `zephyr_exec.py --kiem` → `0 chỗ lệch`.
- **Bước 7 XONG (commit `c3c82e3`, nâng cấp `dbd940d`, Component `3fe6482`):**
  - **6 Component theo khu vực (`automation/components.json`):** `CK-XT`, `NH`, `SX`, `QL`, `QT-NT`, `CHUNG` gắn đủ cho 26 Story (`jira_setup.py`), 56 Bug (`jira_bugs.py`) và 391 Test Case Zephyr (`zephyr_import.py` + `zephyr_kiem.py`).
  - **Bộ lọc & Dashboard Jira:** `python3 automation/jira_dash.py` tạo 4 bộ lọc (`10039..10042`, sắp theo `priority DESC, key ASC`) và Dashboard riêng **`10034`** (`https://nanhyeager.atlassian.net/jira/dashboards/10034`) với **bố cục `BA` (trái 67% rộng / phải 33% gọn)** gồm **13 gadget cân bằng hai cột** (5 Jira + 8 Zephyr) theo **3 màu ngữ nghĩa** (`blue` tiến độ/chất lượng, `red` rủi ro/bug, `gray` tra cứu/effort), tiêu đề dạng `Danh mục · Chỉ số` (bỏ tiền tố `"Zephyr – "` và số liệu cứng), phụ đề + mô tả dashboard tính tự động từ dữ liệu nguồn:
    - Cột trái 67% (6 gadget): Bảng điểm Cycle `TXNS-R1`, Bug mức High chặn phát hành (có cột `status`), Kết quả theo 6 Component, Ma trận Bug Khu vực × Mức độ, Truy vết 25 UC + CHUNG, Danh mục 56 Bug ưu tiên High → Low (10 dòng/trang, 6 cột).
    - Cột phải 33% (7 gadget): Tiến độ thực thi Vòng 1, Pie Bug theo Mức độ, Hoàn thành thực thi theo ngày (`overtime-completed`, loại nhiễu 130 ca `Not Executed` mang ngày tạo 13/12), Kết quả theo Độ ưu tiên TC, Kết quả theo Owner, Ma trận Bug Thành viên × Mức độ, Effort theo Thành viên (bỏ `effort-overall` trùng lặp).
    - Không đụng dashboard `10001` của ORAN+UMED. `jira_dash.py --kiem` kiểm đủ 4 filter, mô tả dashboard, layout `BA`, màu, vị trí, `moduleKey`/`uri` và cấu hình Jira/Zephyr → `0 chỗ lệch`. Cấu hình lưu ở `automation/jira_dash.json`.
  - **Báo cáo Markdown:** `python3 automation/bao_cao.py` sinh [BAO_CAO_KIEM_THU.md](BAO_CAO_KIEM_THU.md) (296 dòng) trực tiếp từ dữ liệu nguồn (Executive Summary, liên kết nộp bài, phân công 4 thành viên, effort ước lượng vs thực tế, ma trận truy vết 25 UC + CHUNG, phân tích 5 Bug High + 9 Bug Medium + bảng 56 Bug, phạm vi 130 ca Not Executed, điểm mở & cách tái lập).
- **Môi trường & tiến trình nền (đã xác nhận 2026-12-14 10:43):** `0` tiến trình kiểm thử (Maestro, emulator, Metro, backend, script), `0` container Docker đang chạy, `0` tác vụ nền.
- **Việc tùy chọn còn lại cho người dùng:**
  - Mở `https://nanhyeager.atlassian.net/jira/dashboards/10034` trên trình duyệt để soát hiển thị trực quan các gadget Zephyr (đã cấu hình tự động qua API).
  - Quyết định 2 điểm mở với đội phát triển (`BUG-06` MST 10 vs 13 số, và định dạng ngày `dd/mm` vs `dd/MM/yyyy`).
  - Push nhánh `buoc-1-4` lên remote khi sẵn sàng; hoặc chạy bổ sung 108 ca `tay` nếu muốn tăng độ phủ thực thi vòng 1.

## Chi tiết bước 5 (đã chốt phần tự động 2026-12-13)

- **Quyết định (2026-12-13):** tạm bỏ qua 108 ca `tay` trong đợt vòng 1 (đã ghi `Not Executed` kèm lý do trên Cycle `TXNS-R1`).
- **Môi trường kiểm thử:** đã dừng sạch toàn bộ emulator, Metro, backend và Docker (`0` tiến trình, `0` container). Chỉ cần dựng lại nếu chạy bổ sung ca `tay`.

### Tình hình bước 5 (đã chốt phần tự động)

| Khu | Ca `tu-dong` | Flow đã viết | Đã chạy | Pass | Fail | Trạng thái |
|---|---|---|---|---|---|---|
| CK-XT | 66 | 66 | 66 | 49 | 17 | xong (2026-12-09 01:02) |
| NH | 14 | 14 | 14 | 11 | 3 | xong (2026-12-09 07:13) |
| SX | 42 | 42 | 42 | 35 | 7 | xong (2026-12-12 20:42, commit `cc06822`) |
| QT-NT | 48 | 48 | 48 | 33 | 15 | xong (2026-12-13 09:00, commit `217132d`, BUG-27..33) |
| QL | 77 | 77 | 77 | 49 | 28 | xong (2026-12-13 10:58, commit `83353b8`, BUG-34..55) |
| CHUNG | 14 | 14 | 14 | 13 | 1 | xong (2026-12-13 11:55, BUG-56) |

Tổng đang có trên `results/vong1_execution.json`: **261/261 ca `tu-dong` có bản ghi (190 Pass, 71 Fail — toàn bộ đã xem ảnh và phân loại vào `BUG-01..56`, 0 lỗi đối chiếu)**; **22/22 ca `khong-chay` đã ghi `Not Executed` kèm lý do**; **261/261 flow tự động qua lint (`0 flow sai`)**. Ca `tay` (108 ca) **chưa đụng tới**.

Kiểm nhanh mọi lúc: `python3 automation/chay_ca.py --kiem` → hiện báo `261 flow, 283 ca có kết quả {'Blocked': 0, 'Fail': 71, 'Not Executed': 22, 'Pass': 190}, 0 flow sai, 0 lỗi kết quả`.

### Khu CHUNG — chi tiết (xong 2026-12-13)

14/14 ca `tu-dong`: **13 Pass, 1 Fail** (`TC-CHUNG-NGHIEPVU-05` → `BUG-56` mức Medium: thẻ `"Sự kiện điều chỉnh"` trong Audit log thiếu giá trị cũ → mới và lý do do `describeDetail` không đọc khóa `cu`/`moi`/`lyDo`). Đã sửa 5 lỗi flow (`NGHIEPVU-02`, `04`, `05`, `07`, `TUONGTHICH-01`).

### Khu QL — chi tiết (xong 2026-12-13)

77/77 ca `tu-dong`: **49 Pass, 28 Fail** (`BUG-34..55`, gom thêm vào `BUG-19` và `BUG-22`). Nổi bật: `BUG-48` (High — kích hoạt đợt tem `#T-0010` gắn `P-2026-0002` vẫn thành công dù thửa A-05 có cảnh báo cách ly), `BUG-36` (Medium — chọn vụ rỗng trên Tổng quan không về 0), `BUG-45` (Medium — backend bỏ qua tham số `q` tìm kiếm ở Lô & tem), `BUG-50` (Medium — Quét nội bộ từ chối URL tem thùng SSCC AI 00), `BUG-55` (Medium — thu hồi 1 tem serial từ cảnh báo không tăng thẻ `"Đã thu hồi"`). Đã sửa 14 lỗi flow (bấm nhầm tiêu đề trùng tên nút `Tách lô`/`Đóng gói`/`Tạo đợt tem`, cuộn danh sách dài, `hideKeyboard` sau `Enter`, `ql-thua-khong-tuoi` gửi `{version, steps}` và lọc `workType`).

### Khu QT-NT — chi tiết (xong 2026-12-13)

48/48 ca `tu-dong`: **33 Pass, 15 Fail**. Flow ở `flows/qt-nt/` (đã sửa 3 lỗi flow cuộn màn `TC-MB-QT-01-08`, `TC-MB-QT-03-01`, `TC-MB-QT-05-07` và cả 3 Pass).
- **15 ca Fail thật (đều đã xem ảnh và phân loại):**
  - `BUG-30` (High): `TC-MB-NT-02-07` — mở chi tiết đơn vị đã từ chối/có `reviewed_by` bị backend HTTP 500 `IllegalStateException` tại `TenantQueryService.reviewerName` (gọi `IamFacade.findLoginById` `@SystemTask` trong giao dịch `@Transactional`).
  - `BUG-27` (Low): `TC-MB-QT-01-06` — thanh tab dưới khu Quản lý không ẩn tab theo quyền (Chỉ xem vẫn thấy "Nhật ký", "Lô & tem").
  - `BUG-28` (Low): `TC-MB-QT-02-31` — rời màn Hồ sơ đơn vị khi có thay đổi chưa lưu không hiện hộp thoại hỏi (UC_NT_03 AF01).
  - `BUG-29` (Low): `TC-MB-QT-03-06`, `03-07`, `03-08` — Ma trận phân quyền không có nút "+ Thêm vai trò" trên mobile (UC_NT_02 MF04).
  - `BUG-31` (Low): `TC-MB-NT-02-16` — duyệt đơn vị trùng email liên hệ báo câu lỗi 409 trực tiếp thay cho câu EX04 SRS.
  - `BUG-32` (Low): `TC-MB-NT-04-09` — danh mục Thuốc BVTV dùng chung khu Nền tảng thiếu nút "+ Thêm" trên mobile (UC_NT_06 MF01).
  - `BUG-33` (Low): `TC-MB-NT-04-02` — ngừng dùng mục danh mục dùng chung hiện "Đã lưu." thay cho "Đã ngừng dùng [tên mục]." (UC_NT_06 MF02).
  - Gom vào bug đã có: `TC-MB-QT-02-07` → `BUG-06`; `TC-MB-QT-02-38`, `02-39`, `03-10`, `06-16` → `BUG-22`; `TC-MB-NT-03-09` → `BUG-19`.
- **Lưu ý môi trường cho `demo-data.mjs`:** script gửi `occurredAt: daysAgo(n) + 'T08:30'` cho các bước `Nhập hộ`; nếu chạy trước 08:30 giờ địa phương sẽ gặp lỗi 400 vượt thời điểm hiện tại. Chạy sau 08:30 cho kết quả 0 lỗi.

### Môi trường (đã dừng sạch — chỉ cần dựng lại nếu chạy bổ sung ca `tay`)

Toàn bộ emulator, Metro, backend và Docker đã dừng sạch (`M down && V down`). Bằng chứng các đợt chạy được giữ nguyên trong:
- `runs/20261208-133745/evidence/`, `runs/20261208-135311/evidence/` (CK-XT, NH)
- `runs/20261212-121240/evidence/` (SX, QT-NT đợt 1)
- `runs/20261213-011751/evidence/` (QT-NT phần còn lại)
- `runs/20261213-015915/evidence/` (QL)
- `runs/20261213-035700/evidence/` (CHUNG)

Nếu sau này cần chạy bổ sung ca `tay`: bật Docker, chạy `V up && M up`, rồi nạp `node /Users/macos/Downloads/truyXuatNongsan/scripts/demo-data.mjs http://localhost:54000/api` (**sau 08:30 giờ địa phương** để các bước `Nhập hộ` không lỗi 400). Runner `automation/chay_ca.py` tự xóa `device-logcat*.txt` ở ca Pass và giữ logcat cho ca Fail cùng ảnh chụp cho mọi ca.

### Danh sách bug (`results/bugs.yaml`, `BUG-01..56` → `TXNS-27..82`)

Mức = Priority = Severity. Nguồn chuẩn cho mã ca là `results/bugs.yaml` (không chép từ bảng tóm tắt). `ca: []` nghĩa là bug tìm được lúc chạy nhưng không ca `tu-dong` nào Fail vì nó (bằng chứng vẫn có trong `bang_chung`).

| Mã | Mức | Tóm tắt | Ca Fail |
|---|---|---|---|
| BUG-01 | High | Mở app khi chưa đăng nhập vào màn Đăng nhập, khách không có lối về Trang chủ | TC-MB-CK-01-01 |
| BUG-02 | Low | Màn quét tem / nhập mã thiếu nút "Xem ví dụ kết quả tem không hợp lệ" | TC-MB-CK-02-09 |
| BUG-03 | Low | Màn nhập mã tem không có "Báo tem nghi giả" ở chân màn | TC-MB-CK-03-15 |
| BUG-04 | Low | Màn Đăng nhập thiếu liên kết "Đăng ký thí điểm" | TC-MB-XT-01-29 |
| BUG-05 | Low | Đăng xuất (nông hộ, mục "Tôi") về Trang chủ thay vì màn Đăng nhập | TC-MB-CK-01-22 |
| BUG-06 | Low | Form đăng ký thí điểm nhận MST 13 số, SRS chỉ cho 10 — **chờ nhóm chốt** | TC-MB-CK-10-10 |
| BUG-07 | Medium | Đang đăng nhập mà mở liên kết đặt lại mật khẩu thì im lặng về Trang chủ | TC-MB-XT-03-11 |
| BUG-08 | Low | Màn kích hoạt gặp liên kết mời sai thì chỉ còn banner lỗi, không có lối thử lại | TC-MB-XT-04-07 |
| BUG-09 | Low | Liên kết đặt lại hết hạn thiếu link "Gửi lại hướng dẫn" | TC-MB-XT-03-04 |
| BUG-10 | Low | Đặt lại mật khẩu hai ô không khớp thì không xóa ô "Nhập lại mật khẩu" | TC-MB-XT-03-08 |
| BUG-11 | Low | Trang chủ không có ô mã truy xuất và nút kiểm tra ở khối đầu | TC-MB-CK-01-04 |
| BUG-12 | Low | Trang tem không hợp lệ thiếu nút "Về trang chủ" | TC-MB-CK-05-06 |
| BUG-13 | Low | Báo tem giả vượt giới hạn báo câu chung thay câu vượt giới hạn | TC-MB-CK-07-21 |
| BUG-14 | High | Hồ sơ hành trình hiện "Tem chính hãng" trước khi kiểm chữ ký | TC-MB-CK-04-06, TC-MB-CK-04-07 |
| BUG-15 | Low | Hồ sơ hành trình không có nút "Thu gọn kết quả" | TC-MB-CK-04-08 |
| BUG-16 | Low | Dòng "Lịch sử quét" bất thường không kèm link "Báo tem nghi giả" | TC-MB-CK-04-13 |
| BUG-17 | High | Khu NH: mọi dải cảnh báo có chèn dữ liệu không hiện chữ, thay bằng lỗi "Text strings must be rendered within a `<Text>` component." | `ca: []` |
| BUG-18 | Low | Nhãn mục "Thửa" ở thanh dưới đổi thành "Thửa của tôi" sau khi mở tab | `ca: []` |
| BUG-19 | Low | Vai trò khác mở route khu NH thì về Trang chủ công khai, thiếu câu EX10/EX06 | TC-MB-NH-01-18, TC-MB-NH-03-21 |
| BUG-20 | Medium | Ô "Liều lượng" bước Phun thuốc không áp EX07 (nhận 0 và chữ) | TC-MB-NH-02-11 |
| BUG-21 | Low | Màn Sản phẩm khi đơn vị chưa có sản phẩm hiện "Chưa có sản phẩm phù hợp." và thiếu hướng dẫn thêm | TC-MB-SX-15-02 |
| BUG-22 | Low | Màn chặn phân quyền khu Quản lý hiện "Bạn không có quyền truy cập trang này." thay cho câu SRS | TC-MB-SX-10-05, TC-MB-SX-13-08 |
| BUG-23 | Low | Trường "Chứng nhận" ở chi tiết vùng trồng hiện mã "VIETGAP" thay vì tên "VietGAP" | TC-MB-SX-03-02 |
| BUG-24 | Medium | Sửa thửa đã có vụ bắt buộc nhập "Vụ hiện tại", không cho xóa trắng vụ | TC-MB-SX-06-08 |
| BUG-25 | Medium | Đổi loại vật tư từ Thuốc BVTV sang Phân bón vẫn gửi và lưu nhóm cũ "Trừ sâu" | TC-MB-SX-12-11 |
| BUG-26 | Low | Lưu sản phẩm mới xong quay về danh sách thay vì mở khóa thêm chứng nhận, kiểm nghiệm ngay | TC-MB-SX-17-03 |
| BUG-27 | Low | Thanh tab dưới khu Quản lý không ẩn tab theo quyền (Chỉ xem vẫn thấy Nhật ký, Lô & tem) | TC-MB-QT-01-06 |
| BUG-28 | Low | Rời màn Hồ sơ đơn vị khi có thay đổi chưa lưu không hiện hộp xác nhận | TC-MB-QT-02-31 |
| BUG-29 | Low | Ma trận phân quyền thiếu chức năng "+ Thêm vai trò" riêng trên mobile | TC-MB-QT-03-06, 03-07, 03-08 |
| BUG-30 | High | Mở chi tiết đơn vị đã có người xử lý (sau từ chối/duyệt) bị backend HTTP 500 `IllegalStateException` | TC-MB-NT-02-07 |
| BUG-31 | Low | Duyệt đơn vị trùng email liên hệ hiện lỗi 409 trực tiếp thay câu EX04 của SRS | TC-MB-NT-02-16 |
| BUG-32 | Low | Danh mục Thuốc BVTV dùng chung khu Nền tảng thiếu nút "+ Thêm" trên mobile | TC-MB-NT-04-09 |
| BUG-33 | Low | Ngừng dùng mục danh mục dùng chung hiện "Đã lưu." thay cho "Đã ngừng dùng [tên mục]." | TC-MB-NT-04-02 |
| BUG-34 | Low | Tổng quan thiếu dòng phụ trên 4 thẻ chỉ số theo SRS | TC-MB-QL-TQ01-01 |
| BUG-35 | Low | Khối Cần xử lý và Tỷ lệ ghi đủ nhật ký thiếu nút "Xem tất cả", "Chi tiết" và liên kết "nhập hộ" | TC-MB-QL-TQ01-12, 13, 15 |
| BUG-36 | Medium | Chọn vụ rỗng trên Tổng quan vẫn giữ số liệu toàn đơn vị, không khóa Xuất Excel, thiếu câu EX03 | TC-MB-QL-TQ01-19 |
| BUG-37 | Low | Danh sách Cảnh báo tem thiếu nút "Bỏ qua" và "Thu hồi tem" ngay trên dòng "Mới" | TC-MB-QL-CB01-04 |
| BUG-38 | Low | Mở chi tiết cảnh báo "Mới" không tự chuyển sang "Đang điều tra" | TC-MB-QL-CB02-02 |
| BUG-39 | Low | Nhật ký canh tác rỗng hiện "Không có nhật ký" thay câu SRS | TC-MB-QL-NK01-04 |
| BUG-40 | Low | Điều chỉnh nhật ký hiện "Đã lưu điều chỉnh." thay "Đã lưu sự kiện điều chỉnh." | TC-MB-QL-NK02-09 |
| BUG-41 | Low | Đóng yêu cầu kiểm tra ngắn hơn 5 ký tự hiện câu "kết quả kiểm tra" thay "lý do" | TC-MB-QL-NK02-20 |
| BUG-42 | Low | Nhập hộ nông hộ chưa có thửa hiện thiếu chữ "này" so với SRS | TC-MB-QL-NK03-02 |
| BUG-43 | Low | Tạo lô thành công hiện "Đã tạo lô thu hoạch" + mã thay "Đã tạo lô [mã]." | TC-MB-QL-LT02-01 |
| BUG-44 | Low | Form Tạo lô thu hoạch thiếu nút "Huỷ" | TC-MB-QL-LT02-16 |
| BUG-45 | Medium | Ô tìm kiếm Lô & tem không lọc danh sách do backend bỏ qua tham số `q` | TC-MB-QL-LT01-06 |
| BUG-46 | Low | Đồ thị lô thiếu nút "Tem sản phẩm" trong cây và nhãn cách ly không nêu số lô nguồn | TC-MB-QL-LT07-01 |
| BUG-47 | Low | Đồ thị lô nhiều thùng không thu gọn 2 thùng đầu kèm "+ N thùng khác" | TC-MB-QL-LT07-02 |
| BUG-48 | High | Kích hoạt đợt tem gắn lô sản phẩm từ thửa có cảnh báo cách ly vẫn thành công "Đã kích hoạt tem." | TC-MB-QL-LT09-03 |
| BUG-49 | Low | Xem trước tem thiếu câu giải thích tham số s dưới URL và tách 2 dòng Lô/HSD | TC-MB-QL-LT09-12 |
| BUG-50 | Medium | Màn Quét tem nội bộ từ chối URL tem thùng SSCC (AI 00) hợp lệ | TC-MB-QL-LT10-03 |
| BUG-51 | Low | Đóng gói xong hiện "Đã đóng gói" + mã thay "Đã đóng gói lô [mã], sinh [N] mã SSCC." | TC-MB-QL-LT06-01 |
| BUG-52 | Low | Lô sản phẩm đóng gói từ 1 lô nguồn không hiện "Gộp từ 1 lô" ở danh sách | TC-MB-QL-LT06-02 |
| BUG-53 | Low | Tách lô xong hiện "Đã tách lô" + "cha → con" thay mẫu SRS | TC-MB-QL-LT05-01 |
| BUG-54 | Low | Hộp thoại Thu hồi đợt tem thiếu câu cảnh báo không thể khôi phục | TC-MB-QL-LT09-05 |
| BUG-55 | Medium | Thu hồi 1 tem serial từ cảnh báo không làm tăng thẻ "Đã thu hồi" (giữ nguyên 10) | TC-MB-QL-CB02-07 |
| BUG-56 | Medium | Dòng "Sự kiện điều chỉnh" trên Audit log thiếu giá trị cũ → mới và lý do (lỗi `describeDetail`) | TC-CHUNG-NGHIEPVU-05 |

**Tất cả BUG-01..21 và BUG-27..56 đã được xem ảnh trực tiếp (gồm cả BUG-07, BUG-08 xem chéo ngày 2026-12-12);** BUG-22..26 do subagent SX phân loại kèm bằng chứng trong `runs/20261212-121240/evidence/ca/`.

**Cần nhóm chốt (không tự quyết):**
- BUG-06: MST 13 số — đội phát triển ghi "nhận 10 hoặc 13 số", SRS UC_NT_04 BR02 ghi 10.
- **Định dạng ngày `dd/mm` của SRS so với `dd/MM/yyyy` app đang in.** Bằng chứng mới của khu NH: hộp xác nhận "Báo HTX kiểm tra" ghi "lần phun [Tên thuốc C] ngày **07/12/2026**", SRS UC_NK_02 MF02 ghi mẫu "ngày dd/mm" (ảnh ca TC-MB-NH-03-11, TC-MB-NH-03-12). BR-C13 lại ghi định dạng chung là `dd/mm/yyyy`. Chốt xong mới biết có phải bug không (nếu có thì mức thấp, gom một bug cho cả app).

### Trạng thái các bước cuối (đã xong)

1. ~~**Bước 5 (phần tự động): CK-XT, NH, SX, QT-NT, QL, CHUNG**~~ **XONG 2026-12-13**: đủ 261/261 ca `tu-dong` (190 Pass, 71 Fail, `BUG-01..56`, `0 lỗi kết quả`) và 22/22 ca `khong-chay` (`Not Executed`). **108 ca `tay` tạm bỏ qua** theo quyết định người dùng (2026-12-13).
2. ~~**Bước 6:**~~ **XONG 2026-12-14** (`0e86a1c`): 56 Bug Jira (`TXNS-27..82`, 252 tệp đính kèm, 56 link Story), Test Plan `TXNS-P1`, Cycle `TXNS-R1` với 391 execution và 71/71 link Bug (`jira_bugs.py --kiem` & `zephyr_exec.py --kiem` đều 0 lệch).
3. ~~**Bước 7:**~~ **XONG 2026-12-14** (`c3c82e3`, `dbd940d`, `3fe6482`, nâng cấp `BA` 13 gadget): 4 bộ lọc (`10039..10042`), Dashboard `10034` (layout `BA` 67%/33%, 13 gadget 3 màu ngữ nghĩa, `jira_dash.py --kiem` 0 lệch) và `BAO_CAO_KIEM_THU.md` sinh tự động bởi `automation/bao_cao.py`.

### Runner `automation/chay_ca.py`

- Gộp cả đợt vào **một** lần gọi Maestro; tự chạy lại ca đỏ **một** lần, trừ flow có dòng `# chay-lai: khong`.
- `--kiem` kiểm flow + kết quả. `--ghi <mã> --ghi-chu "…" [--bug BUG-nn --phan-loai]` để phân loại; `--ghi <mã> --trang-thai Blocked|"Not Executed" --ghi-chu "lý do"`.
- Truyền sẵn `-e METRO=` và `-e API=` cho flow.
- **Lint `assertVisible`:** mọi chuỗi `assertVisible` phải có nguyên văn trong `mong_doi` (hoặc `du_lieu`) của ca; `.*` là phần động, từng khúc còn lại vẫn phải khớp. `extendedWaitUntil`, `tapOn`, `scrollUntilVisible`, `assertNotVisible` **không** bị lint.
- Truyền danh sách mã theo thứ tự thì runner chạy **đúng thứ tự đó**; `--khu <KHU>` thì chạy theo thứ tự chữ cái (cẩn thận với ca phụ thuộc thứ tự).

### Flow con dùng chung (`flows/_chung/`)

`mo.yaml` (ca khách), `dang-xuat-sach.yaml`, `khoi-dong.yaml` (runner tự gọi một lần đầu đợt), `dang-nhap-nhanh.yaml`, `dien-dang-ky.yaml`, `nhan-otp.yaml`, `api.js`.

**`api.js` — dựng tiền điều kiện qua API** (`runScript` + `env: {VIEC: …}`, kết quả ở `output.*`). Chỉ dùng cho tiền điều kiện và dữ liệu đầu vào, không thay cho bước cần chứng minh trên app.

| VIEC | Làm gì | Trả lại trạng thái cũ bằng |
|---|---|---|
| `tem` | Lấy URL tem có chữ ký của các đợt tem demo, đổi thành deep link | — (chỉ đọc) |
| `otp` | Đọc mã OTP mới nhất trong hộp thư giả lập | — (chỉ đọc) |
| `dat-lai` / `dat-mat-khau` | Yêu cầu và dùng liên kết đặt lại mật khẩu | — |
| `moi` | Mời tài khoản và lấy liên kết kích hoạt | — |
| `tam-ngung-htx-b` | Tạm ngừng HTX B | `mo-lai-htx-b` |
| `dong-ho` + `NGAY` | Ghim "hôm nay" của máy chủ (`PUT /dev/clock`); `NGAY: ""` là trả về giờ thật | `dong-ho` với `NGAY: ""` |
| `cam-het-thuoc` | Chuyển 5 thuốc BVTV đơn vị dùng được sang Cấm | `mo-lai-thuoc` |
| `chuyen-thua` | Chuyển A-03, A-04 sang nông hộ NH-002 | `tra-thua` |
| `bat-nhac` + `VU` | Bật lịch nhắc hết cách ly của một vụ | tự nó (ca kết thúc ở trạng thái bật) |
| `dong-bao-htx` + `PHUN` | HTX đóng yêu cầu kiểm tra ngày phun còn mở | tự nó (dọn ở **đầu** ca) |

**Quy tắc dọn tiền điều kiện (quan trọng):** ca nào đổi dữ liệu dùng chung thì phải trả lại trong `onFlowComplete` (chạy cả khi flow đỏ), **hoặc** tự dọn ở đầu ca cho thao tác một chiều. Chạy xong khu thì kiểm lại bằng API trước khi commit.

### Bẫy đã gặp (đọc trước khi chạy ca)

- **Chỉ một emulator.** Hai tiến trình `maestro` cùng lúc làm chết device server (`DeviceServerDiedException`, mọi ca đỏ 0 giây). Trước khi chạy đợt mới: `ps aux | grep '[m]aestro.cli.AppKt'` và `ps aux | grep '[c]hay_ca.py'` phải trống; tiến trình `java` của Maestro **sống sót** sau khi shell gọi nó bị kill, phải `pkill -9 -f maestro.cli.AppKt`.
- **Bất biến "giữa hai ca app chưa đăng nhập".** Màn "Đăng nhập nhanh" nằm trong nhóm route `(auth)`, chỉ được đăng ký khi **không có phiên** (`app/_layout.tsx`, `Stack.Protected guard={!area}`). Còn phiên thì deep link `/--/dang-nhap-nhanh` rơi về Trang chủ công khai và flow đỏ ở bước chờ "Chọn một tài khoản mẫu…". Ca đổi vai trò giữa chừng phải chạy `../_chung/dang-xuat-sach.yaml` trước khi gọi lại (xem `flows/nh/TC-MB-NH-03-11.yaml`). Ca bị kill giữa chừng cũng để lại phiên, làm ca sau đỏ oan.
- **Maestro khớp CẢ chuỗi** (regex full match), không phải chuỗi con: `assertVisible "A-03"` không khớp ô "A-03 · Bưởi · Vụ Đông Xuân 2026", phải viết `"A-03.*Vụ Đông Xuân 2026"`. Ký tự `?`, `(`, `)`, `[`, `]` trong nhãn là ký tự đặc biệt: nhãn "Ghi sai ngày phun? Báo HTX kiểm tra" khớp bằng `"Ghi sai ngày phun.*Báo HTX kiểm tra"`.
- **Maestro không phân biệt hoa thường**, nên `"Ghi nhật ký hôm nay"` vẫn khớp chữ in hoa trên màn. Ca kiểm chữ hoa/thường phải xem ảnh hoặc `uiautomator dump`.
- **Nhãn ô nhập có đơn vị**: `nhanTruong` ghép `label (unit)`, nên ô "Nước" có nhãn trợ năng "Nước (lít)" → `tapOn: "Nước.*"`. Ô bắt buộc thêm dấu `*` vào **nhãn chữ** nhưng không vào nhãn trợ năng, nên `tapOn: "Thuốc sử dụng"` trúng đúng ô chọn.
- **Ô chọn (Select)**: nhãn chữ và nút bấm cùng mang một chuỗi → chạm vào nhãn chữ thì không mở. Chạm vào **giá trị đang hiện** (ví dụ `tapOn: "A-04 · Bưởi · Vụ Đông Xuân 2026"`).
- **Công tắc (Switch)**: nhãn chữ và công tắc cùng mang chuỗi; lọc bằng `checked: true` khi đang bật, bằng `index: 0` khi đang tắt (Maestro xếp theo vị trí, công tắc nằm cao hơn nhãn chữ).
- **Nút bị khóa**: React Native bỏ luôn nút trợ năng, cây phần tử chỉ còn TextView `enabled=true`, nên **không assert được** `enabled: false`. Kiểm bằng mắt trên ảnh.
- **Hộp lỗi dev của React Native (BUG-17) ghim ở dải đáy** `[10,568]-[310,615]` (khổ 320×640) và **nuốt cú chạm** vào nút cuối màn ("Đã hiểu"). Đóng nó bằng dấu ✕ của chính nó: `tapOn: {point: "92%,92%"}` trong `runFlow when: visible: "Text strings must be rendered within a <Text> component."`.
- **Biểu mẫu dài hơn một màn 320×640**: đừng `extendedWaitUntil` vào nút "Lưu nhật ký" (nằm dưới mép) — chờ ô đầu tiên rồi `scrollUntilVisible` tới nút.
- **Trạng thái tải thoáng qua không bắt được**: backend chạy ngay trên máy nên "Đang kiểm tra cách ly…" xong nhanh hơn một nhịp đọc màn của Maestro (đo 3/3 lần hụt). Để bước chờ `optional: true` và ghi rõ vào `ghi_chu` là chưa kiểm được.
- **Thứ tự ca có ràng buộc**: ca gửi dữ liệu một chiều phải chạy sau ca kiểm trạng thái "chưa gửi" (TC-MB-NH-03-12 trước TC-MB-NH-03-11); ca đổi dữ liệu dùng chung nên chạy cuối (TC-MB-NH-01-04).

### Bẫy riêng của khu CK-XT (giữ lại từ phiên trước)
- Maestro gõ từng ký tự, kể cả `pasteText`: màn kích hoạt/đặt lại mật khẩu đọc token ngay khi ô có "?token=" + 1 ký tự nên token cụt. Dán thật qua Android: hộp thư giả lập → chạm giữ thân thư → Select all → Copy; ô đích → chạm giữ → Paste.
- Chạm lại vào ô đặt con trỏ giữa chuỗi; chạm mép phải trong ô để con trỏ về cuối. Bàn phím số che nút ở 320×640: `hideKeyboard` trước khi kiểm nút.
- `assertVisible` khớp cả chuỗi (regex): câu có đuôi động dùng `"tiền tố.*"`.
- Khóa OTP: 15 phút tính từ lượt gửi thứ 3 (không trượt); sai 5 lần khóa cả xác nhận lẫn gửi. Hộp thư giả lập còn OTP cũ của số khác: chọn đúng tin theo mã mới.
- Đặt lại mật khẩu trong 60 giây cooldown bị bỏ im lặng. Báo tem giả: giới hạn 5/giờ theo `ip_hash`, demo-data dùng chung IP với emulator.
- Quyền camera Expo Go cấp theo dự án: sau mỗi `M up` bấm "Cho phép dùng camera" → ALLOW một lần.
- Hồ sơ hành trình có khi mở ra đã cuộn giữa trang (chưa rõ vì sao): cuộn lên "Số lô" trước khi kiểm. Nhật ký dài cần timeout 60–120 giây.
- Đợt tem theo lô sau kích hoạt ở trạng thái ACTIVATED.
- Thời gian máy CK-XT: khoảng 21 phút (phiên đầu) + 64 phút (phiên nối, gồm chờ cooldown OTP). Ca 5–105 giây; OTP chậm nhất.

### Khu NH — chi tiết (xong 2026-12-09)

14/14 ca `tu-dong`: **11 Pass, 3 Fail**. Flow ở `flows/nh/`. Thời gian máy khoảng 45 phút kể cả các lần sửa flow; mỗi ca 26–70 giây.

- **Fail (đều là lỗi sản phẩm, tái hiện 2/2 lần):** TC-MB-NH-01-18 và TC-MB-NH-03-21 → BUG-19; TC-MB-NH-02-11 → BUG-20.
- **Pass:** 01-02, 01-04, 01-05, 01-16, 02-09, 02-16, 03-01, 03-05, 03-09, 03-11, 03-12. Mọi ca đều có `ghi_chu` nói rõ phần nào kiểm bằng flow, phần nào bằng mắt trên ảnh.
- **Phần `mong_doi` chưa kiểm được:** TC-MB-NH-03-01 không bắt được chữ "Đang kiểm tra cách ly…"; TC-MB-NH-03-11 không assert được "nút không bấm được" (xem Bẫy ở trên). Cả hai đã ghi vào `ghi_chu` của ca.
- **Dữ liệu seed lệch tiền điều kiện của ca:** lần phun quyết định ngày thu hoạch của A-03 là **[Tên thuốc C] ngày 07/12/2026 (cách ly 3 ngày)**, không phải "[Tên thuốc A] ngày 01/12" như ca mô tả; điều ca thật sự cần ("thửa đang bị chặn") vẫn đúng. Ca TC-MB-NH-03-05 ghim đồng hồ sang 10/12/2026 để rơi đúng ngày biên AC03.
- **Trả lời câu hỏi mở CH-NH-08:** ô **chọn** bỏ trống vẫn báo "Vui lòng nhập nguồn nước." (không phải "Vui lòng chọn"), khớp mẫu câu SRS EX06 — ảnh ca TC-MB-NH-02-09.
- **Tài khoản nông hộ demo:** `nongho@htx-demo.local` (Hoàng Văn Nông Hộ, NH-001) có trong "Đăng nhập nhanh", nên không cần đi đường OTP để dựng tiền điều kiện.

### Ghi chép cũ (phiên 1–2) — vẫn đúng, chỗ nào chồng lấn thì mục "Bẫy đã gặp" ở trên là bản mới hơn

Một lưu ý đã lỗi thời: "ca trạng thái rỗng chạy trước `demo-data.mjs`" không còn làm được trên run
`20261208-135311` vì demo-data đã nạp lúc 23:39 ngày 2026-12-08. Ca cần CSDL trống phải đợi một run mới
(`V down && V up`), hoặc ghi `Blocked` kèm lý do.

**Bài học từ lát dọc (đọc trước khi viết flow):**
- **BUG-01 chặn Trang chủ:** ca cần "đang ở Trang chủ" làm tiền điều kiện thì mở `exp://127.0.0.1:${METRO}/--/(cong-khai)` và ghi `ghi_chu` nói rõ. Chỉ ca kiểm chính việc mở app mới đi qua `/--/`.
- **Maestro so chữ không phân biệt hoa thường** (`assertVisible "ABC"` khớp ô chứa "abc"). Ca kiểm chữ hoa/thường phải kiểm bằng mắt trên ảnh hoặc `uiautomator dump`.
- **Maestro gõ qua adb**, không qua bàn phím ảo, nên thuộc tính bàn phím như `autoCapitalize` không có tác dụng (suy đoán từ ảnh).
- Ô nhập không có nhãn trợ năng riêng thì chạm vào **placeholder** (`tapOn: "8938500123450-L0412"`); ô Đăng nhập thì chạm theo nhãn ("Mật khẩu").
- Mỗi lần Maestro chạy một ca mất khoảng 20–30 giây (đo thật), trong đó flow con đăng xuất chiếm khoảng 10 giây.
- Phần mong đợi không kiểm được bằng flow (viền đỏ, "không gọi API") ghi rõ trong `ghi_chu`: kiểm bằng mắt trên ảnh, hoặc nói là chưa kiểm.

**Bước 5** (chạy ca và ghi kết quả thật). Gợi ý gốc từ phiên 1 (mục 1 đã làm xong):

1. **Lát dọc trước.** Chọn khoảng 5 ca `tu-dong` của một khu và đi trọn đường:
   - flow Maestro → chạy trên emulator → ảnh và log ở `runs/<runId>/evidence/` → một bản ghi kết quả.
   - Bản ghi kết quả là `results/vong1_execution.json`, dạng `{ma: {status, sec, evidence, comment, bug}}`.
   - Chỉ mở rộng khi lát này chạy ổn định 2 lần.
2. **Flow ở `flows/<khu>/<ma-ca>.yaml`.**
   - Dùng lại khuôn của `prototype/maestro/`: flow con `_dang-xuat-sach.yaml`, deep link `exp://127.0.0.1:${METRO}/--/<route>`, `run.sh` tự đọc serial và cổng Metro.
   - Thêm flow con đăng nhập theo vai trò. Màn Đăng nhập có "Đăng nhập nhanh tài khoản demo", chỉ dùng để dựng tiền điều kiện, không dùng làm bằng chứng cho ca đăng nhập.
   - Mọi chuỗi kiểm lấy nguyên văn từ `mong_doi` của ca.
3. **Emulator là tài nguyên dùng chung duy nhất** (một bản `M up` cho mỗi checkout).
   - Viết flow song song được (mỗi agent một khu, mỗi agent ghi thư mục riêng).
   - **Chạy** thì phải tuần tự.
4. **Thứ tự chạy** (xem "Lưu ý cho bước 5" ở mục bước 3):
   - ca trạng thái rỗng chạy trước `demo-data.mjs`;
   - nhóm ca chạm giới hạn tần suất (OTP, sai mật khẩu, báo tem giả, đăng ký thí điểm) xếp cuối, hoặc `V down/up` giữa các nhóm.
5. **Ca `tay`:**
   - Nhiều ca làm được bằng adb thay cho thao tác tay: `adb shell svc wifi disable` / `svc data disable`, `pm revoke host.exp.exponent android.permission.CAMERA`, `adb emu geo fix`, `settings put system font_scale 1.3`. Đánh dấu cách đã chạy trong comment.
   - Ca thật sự cần người thì lập danh sách theo owner.
6. **Không bịa kết quả.**
   - Pass/Fail chỉ khi đã chạy thật và có bằng chứng.
   - Ca không chạy được thì Not Executed (hoặc Blocked) kèm lý do.
   - `ghi_chu` "dự kiến Fail" trong YAML chỉ là dự đoán.
7. **Xong bước 5** thì sang bước 6: tạo cycle, rồi tạo execution qua API. Tạo mới, không PUT, để execution kế thừa estimate. Đặt `executedById` = owner. Mỗi Fail link tới bug. Đọc `references/workflow.md` của skill.

**Công cụ:**
- Maestro ở `~/.maestro/bin/maestro` (không có trên PATH), cần `JAVA_HOME=/opt/homebrew/opt/openjdk@17` và `MAESTRO_CLI_NO_ANALYTICS=1`.
- Gemini CLI **không dùng được** (tài khoản bị Google ngừng hỗ trợ), nên việc nặng giao cho subagent Claude.
- Script trong `automation/` đều chạy lại được: `trich_yeu_cau.py`, `testcase.py`, `jira_setup.py`, `zephyr_import.py`, `zephyr_kiem.py`. Kiểm nhanh trạng thái: `python3 automation/testcase.py && python3 automation/zephyr_kiem.py`, cả hai phải ra 0 lỗi.

## Mục tiêu

Bài tập nhóm cuối kỳ môn Kiểm thử: kiểm thử **toàn bộ app mobile** (`apps/mobile`) của codebase truyXuatNongSan, theo quy trình skill `qa-jira-zephyr` (`/Users/macos/.claude/skills/qa-jira-zephyr/`):

yêu cầu → test case → import Zephyr → chạy (tự động + tay) → log bug kèm bằng chứng → dashboard → báo cáo Markdown.

Yêu cầu của người dùng: làm chi tiết, đề cao khả năng giải thích (explainability) và chia module (modularity), dashboard và báo cáo trông chuyên nghiệp ("production-grade").

## Hai dự án độc lập

| | Dự án phát triển (SUT) | Dự án kiểm thử (repo này) |
|---|---|---|
| Đường dẫn | `/Users/macos/Downloads/truyXuatNongsan` | `/Users/macos/Projects/kiemthu-truyXuatNongSan` |
| Chủ | đội phát triển, gửi code cho nhóm | nhóm kiểm thử (4 người) |
| Quyền của ta | **chỉ đọc**; không sửa, không commit, không push | toàn quyền |
| Phiên bản được kiểm | ghim commit `0f65843` (nhánh `main`) | |

SUT có sẵn nhánh `feature/verify-agritrace-skill` (commit `5f8e135`, chưa push) chứa bản cũ của skill kiểm chứng; bản dùng thật đã chép sang repo này. Không xóa nhánh đó (thao tác xóa cần người dùng đồng ý). `package-lock.json` của SUT bị sửa bởi `npm install`; để nguyên, không commit.

## Quyết định đã chốt

1. **Thước đo đúng/sai (oracle):** SRS `docs/srs/srs.md` của SUT là yêu cầu gốc. Mục đặc tả ghi "Bỏ / Chỉ xem (đã duyệt)" → test case có nhưng Not Executed, ghi lý do. "Chưa làm", "Một phần" không có duyệt → Fail + log bug (severity thấp nếu chỉ thiếu tính năng phụ).
2. **Phạm vi:** toàn bộ app mobile, gồm cả phi chức năng (bảo mật: tách dữ liệu hai HTX, phân quyền vai trò, lưu token; khả năng truy cập: nhãn, vùng bấm 44pt; tương thích khổ màn nhỏ; mất mạng; quyền camera/vị trí; thời gian mở màn). Không chạy tải nặng. Ước 300–400 test case (ước tính).
3. **Môi trường chạy:** bản cô lập dựng bằng skill `verify-agritrace` (Postgres/S3/backend riêng, CSDL trống mỗi run, mật khẩu seed `Admin@123`, hộp thư OTP giả). **Không** dùng máy chủ demo chung `tsng.hopphu.vn`.
4. **Thiết bị:** Android emulator `Pixel_API_30` (Android 11, 320×640) trên máy này. Ca riêng iOS, máy thật, camera thật → Not Executed kèm lý do, giao thành viên chạy tay nếu có.
5. **Công cụ tự động hóa: đã chốt Maestro** (2026-12-08, bước 1). Bằng chứng ở run `20261208-090834` (`runs/.../evidence/mobile/maestro/`):
   - `dang-nhap.yaml` (đăng nhập form thật → "Tổng quan" → đăng xuất) xanh 2 lần liên tiếp, khoảng 45 giây mỗi lần.
   - `tieng-viet.yaml` (`inputText` "Hợp tác xã Nông nghiệp Đồng Tháp", "Nguyễn Thị Hằng") xanh 2 lần, khoảng 40 giây mỗi lần. `uiautomator` xác nhận ô chứa đúng nguyên văn. Vậy Maestro 2.13 gõ tiếng Việt có dấu trên Android 11 được.
   - `tieng-viet-clipboard.yaml` (`setClipboard` + `pasteText`) cũng xanh 2 lần, khoảng 25 giây. Giữ làm phương án dự phòng.
   - `mobile.mjs` bị loại cho việc chạy ca vì `fill` từ chối ký tự ngoài ASCII (giới hạn `adb input text`). Nó vẫn dùng để dựng môi trường (`M up/down`) và đọc màn (`M text`).
   - Prototype (bản bỏ đi, chỉ làm mẫu) ở `prototype/maestro/`, gồm cả `run.sh` (chạy một flow N lần, tự đọc serial và cổng Metro từ `runs/current.json`). Bản thật làm ở bước 5.
6. **Jira:** site `https://nanhyeager.atlassian.net` (cloudId `6b1a2110-2942-4230-9f77-fb4b86f33caf`). Tạo project **company-managed (classic) software**, key `TXNS`, tên "kiemthu-truyXuatNongSan". Không dùng `SCRUM` (team-managed, script và gadget Zephyr chưa thử trên loại này). Bật Zephyr cho project phải làm **tay trên giao diện** (Space settings → Apps → Zephyr), cần người dùng.
7. **Story:** một Story cho mỗi UC của SRS (25 UC: `UC_CK_01..05`, `UC_LT_01..04`, `UC_NK_01..04`, `UC_NT_01..07`, `UC_SX_01..05`). Mã màn mobile `MB-xx-nn` nằm trong tên test case. Thêm Story cho nhóm ca phi chức năng nếu cần truy vết.
8. **Thành viên và owner** (accountId đủ 4 người trong `automation/config.json`): Bá Bách = công khai + xác thực; Đoàn Huy = nông hộ + quản lý sản xuất; Hoàng Nam = nhật ký, lô, tem; Nam Anh = quản trị + nền tảng + nhóm chung (chủ site Jira). Vòng 1: 91–103 ca mỗi người.
9. **Không mời giáo viên** vào project.
10. **Bug** chỉ ghi trong Jira của dự án kiểm thử; báo cáo MD có bảng bug để người dùng tự chuyển cho đội phát triển. Không sửa code SUT.
11. **Lịch:** một vòng chạy, kết thúc kế hoạch sau 7 ngày (2026-12-15).
12. **Dashboard:** dashboard riêng cho `TXNS`, tham khảo và mở rộng dashboard cũ của ORAN+UMED (id `10001`, script `/Users/macos/Projects/kiemthu/automation/jira_dash.py`, cấu hình `jira_gadgets.json`, `jira_filters.json`). Báo cáo Markdown chuyên nghiệp ở repo này.

## Tài nguyên đã có

- Token: `~/zephyr_token.txt`, `~/jira_token.txt` (có nội dung; không in, không commit).
- Nguồn yêu cầu trong SUT: `apps/mobile/docs/dac-ta-man-hinh/01..05-*.md` (đặc tả từng màn, thông báo lỗi nguyên văn, "Câu hỏi mở"), `apps/mobile/docs/doi-chieu-srs.md` (UC ↔ màn, trạng thái: 177 Đủ, 64 Một phần, 6 Chỉ xem, 17 Bỏ, 17 Chưa làm, 65 câu hỏi mở), `apps/mobile/docs/huong-dan-kiem-thu.md` (quy ước mã `TC-MB-NH-03-01`, mẫu test case, ca chung mục 5). App có 79 màn (`apps/mobile/src/app/**`).
- Bài trước cùng nhóm: `/Users/macos/Projects/kiemthu/` (`HANDOFF_KiemThu_Assignment.md`, `automation/` có `zephyr_exec.py`, `zephyr_meta.py`, `zephyr_time.py`, `jira_dash.py`, `upload_evidence.py`, `bugs.json`). Dùng làm mẫu, không sửa.
- Skill kiểm chứng: `.claude/skills/verify-agritrace/` (đọc `SKILL.md`). Đã chạy thử từ repo này: `V up` → doctor 10/10, `M up` → doctor 7/7, đăng nhập web và app OK, dọn sạch (run `20261208-085014`).

## Các bước tiếp theo (theo thứ tự, mỗi bước kết thúc bằng một kiểm tra)

1. ~~**Prototype công cụ**~~ **XONG 2026-12-08**: chốt Maestro (quyết định 5). Xem "Maestro: điều đã học" bên dưới trước khi viết flow ở bước 5.
2. ~~**Trích yêu cầu**~~ **XONG 2026-12-08**: `python3 automation/trich_yeu_cau.py` sinh `requirements/` và tự kiểm tra (thoát mã 1 nếu sai). Đọc `requirements/README.md` trước (ma trận UC, kết quả kiểm). Kết quả:
   - **Tệp sinh ra:** 25 tệp `requirements/uc/UC_*.yaml` (luồng MF, bảng AF/EX/BR kèm thông báo nguyên văn, dòng đối chiếu, màn), `man-hinh.yaml` (78 màn và 2 thành phần dùng chung), `cau-hoi-mo.yaml` (65 câu hỏi), `ngoai-uc.yaml` (2 dòng). Mọi mục có `nguon: tệp:dòng`.
   - **Dòng đối chiếu:** 282 dòng, mỗi dòng nằm đúng một chỗ. Trong đó 1 dòng trạng thái lạ (dòng 90, "(ngoài phạm vi tệp này)") được giữ nhưng không đếm, theo quy ước của chính tài liệu.
   - **Script đọc tài liệu ở commit ghim** bằng `git show 0f65843:…`, không phụ thuộc nhánh SUT đang checkout. SUT hiện ở `5f8e135` (nhánh `feature/verify-agritrace-skill`), commit này chỉ thêm `.claude/skills/` lên trên `0f65843`. Đã kiểm bằng `git diff --stat`: mã app và tài liệu giống hệt, nên `V up`/`M up` vẫn chạy đúng phiên bản được kiểm.
   - **Lỗi tài liệu SUT:** bảng "Tóm tắt" của `doi-chieu-srs.md` ghi khu SX có Chỉ xem 3 và Bỏ 7. Bảng chi tiết thực có 2 và 8. Dòng 193 có trạng thái "Bỏ", ghi chú "Chỉ xem trên mobile". Script ghi lệch này ở `LECH_DA_BIET`; tài liệu đổi thì kiểm tra báo SAI lại. Có thể đưa vào báo cáo như một lỗi tài liệu (mức thấp).
   - **25 mục MF/AF/EX của SRS chưa có dòng đối chiếu nào** (cột "Chưa đối chiếu" trong README; khóa `muc_srs_chua_doi_chieu` trong từng UC). Ví dụ UC_CK_01 EX01–EX03, UC_NK_02 AF01/AF04/EX05. Đã kiểm tay với bảng gốc. Bước 3 vẫn phải có ca cho chúng, lấy SRS làm thước đo.
   - **Câu hỏi mở:** 25/65 câu gắn được màn, qua mã màn hoặc tệp nguồn nhắc trong câu. 40 câu còn lại là vấn đề chung của khu (`roles.ts`, `ui/index.tsx`, backend), ghi `pham_vi: chung (khu X)`. Không ép gắn.
3. ~~**Thiết kế test case**~~ **XONG 2026-12-08**: bộ vòng 1 có **391 ca**. `python3 automation/testcase.py` → `391 ca, 0 lỗi, 0 lỗ hổng coverage`, sinh `testcases/zephyr_import.csv` (dự phòng, không cần nữa vì đẩy bằng API) và `testcases/README.md`. Chi tiết:
   - **Nguồn chuẩn** là `testcases/0[1-6]-*.yaml`, mỗi khu một tệp; nhóm `06-chung-va-phi-chuc-nang` phủ BR-C, NFR, phân quyền và mục 5 của hướng dẫn kiểm thử. Quy tắc viết ở `testcases/_dau-vao/HUONG-DAN-VIET.md`. Phiếu việc từng khu `_dau-vao/<khu>.yaml` do script sinh, gán mỗi mục SRS cho đúng một khu.
   - **Script kiểm từng ca:**
     - cấu trúc, mã ca, tham chiếu (UC, mục, màn, câu hỏi mở);
     - ca chỉ phủ mục "Bỏ" phải ghi `khong-chay`;
     - **chống bịa**: mọi chuỗi trong ngoặc kép (từ 4 ký tự) ở `mong_doi` phải có nguyên văn trong SRS, tài liệu mobile hoặc `apps/mobile/src` ở commit ghim.
   - **Coverage:** đủ 25 UC, 380 mục MF/AF/EX, 78 màn, 65 câu hỏi mở và 23 mục chung.
   - **Phân bổ:**

     | Khu | Ca | Tự động | Tay | Không chạy | Owner |
     |---|---|---|---|---|---|
     | CK-XT | 97 | 66 | 24 | 7 | Bá Bách |
     | NH | 34 | 14 | 18 | 2 | Đoàn Huy |
     | SX | 69 | 42 | 23 | 4 | Đoàn Huy |
     | QL | 100 | 77 | 22 | 1 | Hoàng Nam |
     | QT-NT | 67 | 48 | 14 | 5 | Nam Anh |
     | CHUNG | 24 | 14 | 7 | 3 | Nam Anh |

     Tải theo owner: Đoàn Huy 103, Hoàng Nam 100, Bá Bách 97, Nam Anh 91.
   - Ca dự kiến Fail có `ghi_chu` "→ dự kiến Fail" nêu chỗ đặc tả mobile lệch SRS. Đây chỉ là dự đoán, **không phải kết quả**.
   - **Cách làm:** 6 subagent Claude viết song song, mỗi agent một khu, tự chạy `--khu` tới khi sạch. Gemini CLI không dùng được: lỗi `IneligibleTierError`, Google ngừng hỗ trợ tài khoản cá nhân trên client này, mọi model đều lỗi. Đây không phải lỗi OAuth.
   - **Chưa chốt (nhóm quyết):**
     - Thông báo mẫu SRS ghi ngày dạng `dd/mm` (không năm), còn app hiện `dd/MM/yyyy`. Khoảng 10 ca NH ghi "dự kiến Fail" vì điểm này, trong khi BR-C13 lại ghi định dạng chung là `dd/mm/yyyy`. Cần chốt có tính là lỗi không (nếu có thì mức thấp).
     - Câu không có quyền "Bạn không có quyền truy cập trang này." (thay câu EX01 của SRS) lặp ở hàng chục ca nhiều khu. Khi log bug, gom thành **một** bug gốc, các ca Fail cùng link tới nó.
   - **Lưu ý cho bước 5** (rút từ báo cáo của agent, chưa kiểm bằng chạy thật):
     - **Giới hạn tần suất của backend:** OTP 3 lần/15 phút mỗi số, báo tem giả 5 lần mỗi IP, đăng ký thí điểm 5 lần/giờ mỗi IP, sai mật khẩu 5 lần thì khóa 15 phút. Phải xếp thứ tự chạy hoặc `V down/up` giữa các nhóm ca, không thì có Fail giả.
     - **Thứ tự dữ liệu:** ca trạng thái rỗng của HTX B và của lô/cảnh báo phải chạy **trước** `demo-data.mjs`. Một số ca SX dùng dữ liệu do ca trước tạo (Vùng xoài Kiểm thử, thửa T-01/T-02, Bưởi Kiểm thử).
     - **Bản đồ:** khoảng 15 ca tự động cần Google Maps hiển thị trên emulator. Chưa có API key thì các ca này chuyển sang `tay` hoặc Blocked.
     - **Mã kiểm tra GS1** agent tự tính cho dữ liệu thử đều đúng (đã kiểm bằng script).
4. ~~**Jira + Zephyr**~~ **XONG 2026-12-08**:
   - **Project `TXNS`** (company-managed, id 10003) và 26 Story (TXNS-1..25 = UC, TXNS-26 = CHUNG) tạo bằng `python3 automation/jira_setup.py`. Script chạy lại không tạo trùng (tìm theo nhãn mã UC). Map ở `automation/stories.json`, id số ở `stories_ids.json`.
   - **Zephyr:** người dùng bật trên giao diện (API không có endpoint bật). `python3 automation/zephyr_import.py [--cap-nhat]` đẩy test case bằng REST API, không qua CSV:
     - mỗi ca được tạo với thư mục khu/UC, Approved, owner, nhãn, estimatedTime, từng bước thành step, link Coverage tới Story;
     - mỗi ca tự hoàn tất (thiếu link hoặc bước thì bổ sung), 8 luồng song song;
     - Zephyr chỉ được chứa đúng các ca của bộ vòng 1. API Zephyr v2 không xóa được test case (`DELETE` trả 405); ca thừa phải xóa trên giao diện.
   - **Kiểm:** `python3 automation/zephyr_kiem.py` → `391 ca, YAML vòng 1 391 ca, 0 chỗ lệch` (ca nào trên Zephyr không thuộc vòng 1 đều tính là lệch), đối chiếu từng ca: tên, owner, priority, trạng thái, ước lượng, nhãn, thư mục, số bước, link.
   - **estimatedTime là quy ước của nhóm, không phải số đo:** tay High 10 phút, Normal 6, Low 4; tu-dong 3; khong-chay 0 (`UOC_LUONG_PHUT` trong `zephyr_import.py`).
   - **Bài học:**
     - Nhãn Zephyr là giá trị dùng chung của project: hai luồng cùng tạo một nhãn mới thì luồng sau nhận 409 "Option Value with the given name already exists". Script tạo tuần tự trước một ca cho mỗi nhãn mới.
     - Dùng `html.escape(quote=False)`, không thì dấu ngoặc kép lưu thành `&quot;`.
   - Client chung `automation/atl.py` (Jira Basic bằng `email` trong config + `~/jira_token.txt`; Zephyr Bearer `~/zephyr_token.txt`).
5. ~~**Chạy (bước 5)**~~ **XONG PHẦN TỰ ĐỘNG 2026-12-13**: 261/261 ca `tu-dong` (190 Pass, 71 Fail, `BUG-01..56`), 22/22 ca `khong-chay` (`Not Executed`); 108 ca `tay` tạm bỏ qua theo quyết định người dùng.
6. ~~**Cycle + execution + bug (bước 6)**~~ **XONG 2026-12-14**: 56 Bug Jira (`TXNS-27..82`, 252 tệp đính kèm, 56 link Story), Test Plan `TXNS-P1`, Test Cycle `TXNS-R1` với 391 execution (190 Pass, 71 Fail link đủ Bug Jira, 130 Not Executed); `jira_bugs.py --kiem` và `zephyr_exec.py --kiem` đều `0 chỗ lệch`.
7. ~~**Dashboard + báo cáo (bước 7)**~~ **XONG 2026-12-14**: 6 Component (`automation/components.json`) gắn đủ 26 Story / 56 Bug / 391 TC, 4 bộ lọc Jira (`10039..10042`), Dashboard `10034` (`https://nanhyeager.atlassian.net/jira/dashboards/10034`, layout `BA` 13 gadget 3 màu ngữ nghĩa, `jira_dash.py --kiem` → `0 chỗ lệch`), và `BAO_CAO_KIEM_THU.md` sinh tự động bởi `automation/bao_cao.py`.

## Maestro: điều đã học (bước 1)

- Cài ở `~/.maestro/bin/maestro` (2.13.0), **không** có trên PATH. Cần `JAVA_HOME=/opt/homebrew/opt/openjdk@17` (Java mặc định là 11, không đủ). Đặt `MAESTRO_CLI_NO_ANALYTICS=1` để tắt gửi analytics.
- `appId: host.exp.exponent` (Expo Go). Mở dự án bằng `openLink: exp://127.0.0.1:${METRO}`. Mỗi ca mở thẳng màn bắt đầu bằng deep link Expo Router: `exp://127.0.0.1:${METRO}/--/dang-ky-thi-diem`, `/--/dang-nhap`.
- Ca phải chạy lại được (idempotent). Mỗi ca mở đầu bằng flow con `_dang-xuat-sach.yaml`: `stopApp`, mở dự án, đóng menu dev của Expo Go (bật lên sau mỗi lần mở nguội), đăng xuất nếu còn phiên. Phiên nằm trong SecureStore nên vẫn còn sau `stopApp`.
- Sau khi đăng xuất, mở nguội vào thẳng màn Đăng nhập. Ở đó bấm Back là thoát khỏi app, nên không dùng `back` để về trang chủ. Hành vi này cần đối chiếu SRS ở bước 3, **chưa** kết luận là bug.
- Màn 320×640: bàn phím che ô phía dưới, nên `hideKeyboard` sau mỗi lần gõ. Sau `hideKeyboard` form có thể cuộn về đầu, nên kiểm chữ bằng `scrollUntilVisible` thay vì `assertVisible`.
- `eraseText` chỉ xóa lùi từ con trỏ, mà cú chạm đặt con trỏ giữa chuỗi. Không dựa vào nó để làm trống ô, hãy làm form mới bằng `stopApp` + deep link.
- `takeScreenshot` chỉ nhận đường dẫn tương đối, ghi vào `--test-output-dir`.

## Lệnh nhanh

```bash
cd /Users/macos/Projects/kiemthu-truyXuatNongSan
V() { node .claude/skills/verify-agritrace/scripts/verify.mjs "$@"; }
M() { node .claude/skills/verify-agritrace/scripts/mobile.mjs "$@"; }
V up && M up      # dựng backend + app Android
M down && V down  # dọn, giữ bằng chứng ở runs/<runId>/evidence
```
