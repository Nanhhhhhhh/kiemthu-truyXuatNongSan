# Báo cáo Kiểm thử App Mobile – truyXuatNongSan (Vòng 1)

*Sinh tự động bởi `automation/bao_cao.py` từ dữ liệu nguồn (SRS, `testcases/`, `results/`, Jira & Zephyr). Cập nhật: 2026-12-14.*

## 1. Tóm tắt điều hành (Executive Summary)

Nhóm 4 thành viên đã thực hiện kiểm thử **toàn bộ ứng dụng mobile** (`apps/mobile`, 78 màn hình) của hệ thống **truyXuatNongSan** (SUT ghim commit `0f65843`, không chỉnh sửa mã nguồn SUT), lấy SRS `docs/srs/srs.md` làm thước đo đúng/sai chuẩn.

| Chỉ số chính | Giá trị | Ghi chú |
|---|---|---|
| Tổng số test case (Vòng 1, đã duyệt) | **391** | Phủ 25/25 UC (380 mục MF/AF/EX), 78/78 màn, 65/65 câu hỏi mở, 23 mục chung |
| Đã thực thi (tự động Maestro) | **261 / 391** (66,8%) | 100% bộ tự động (261/261 ca), chạy 2026-12-08..13 |
| **Pass** | **190** | **72,8%** trên số ca đã chạy (48,6% trên tổng 391 ca) |
| **Fail** | **71** | **27,2%** trên số ca đã chạy; 100% đã xem ảnh, phân loại và link Bug Jira |
| **Not Executed** | **130** | 22 ca không chạy được (đã duyệt bỏ/hạ tầng) + 108 ca chạy tay tạm bỏ qua |
| **Tổng số Bug ghi nhận trên Jira** | **56** | **5 High (Major)** · **9 Medium (Minor)** · **42 Low (Trivial)** |
| Effort ước lượng vs thực tế đo được | **1.551,0 phút** (25,9 giờ) vs **179,8 phút** (3,0 giờ) | Ước lượng thủ công (391 ca) vs thời gian máy Maestro (261 ca) |

**Đánh giá mức độ sẵn sàng phát hành:** **CHƯA ĐẠT (No-Go)** cho bản phát hành công khai. Dù tỷ lệ đạt trên các ca đã chạy là 72,8%, ứng dụng còn **5 lỗi mức High (Major)** ảnh hưởng trực tiếp tới luồng khách công khai (`BUG-01`), độ tin cậy xác thực tem chống giả (`BUG-14`), hiển thị cảnh báo cách ly nông hộ (`BUG-17`), sập API HTTP 500 khi xem đơn vị đã xử lý (`BUG-30`), và bỏ lọt kiểm soát an toàn thực phẩm khi kích hoạt đợt tem gắn thửa bị cảnh báo cách ly (`BUG-48`).

## 2. Liên kết nộp bài (Jira, Zephyr & Dashboard)

Toàn bộ dữ liệu nằm trên site `https://nanhyeager.atlassian.net`, project **`TXNS`** (company-managed classic software, id `10003`).

| Hạng mục | Khóa / Số lượng | Liên kết |
|---|---|---|
| **Dashboard thống kê TXNS** | layout `BA`, 13 gadget (5 Jira + 8 Zephyr) | https://nanhyeager.atlassian.net/jira/dashboards/10034 |
| Project Jira `TXNS` | 6 Component + 26 Story + 56 Bug | https://nanhyeager.atlassian.net/jira/software/c/projects/TXNS/summary |
| Zephyr Test Plan | `TXNS-P1` | https://nanhyeager.atlassian.net/projects/TXNS?selectedItem=com.atlassian.plugins.atlassian-connect-plugin:com.kanoah.test-manager__main-project-page#!/testPlan/TXNS-P1 |
| Zephyr Test Cycle | `TXNS-R1` (391 execution) | https://nanhyeager.atlassian.net/projects/TXNS?selectedItem=com.atlassian.plugins.atlassian-connect-plugin:com.kanoah.test-manager__main-project-page#!/testCycle/TXNS-R1 |
| Bộ lọc `TXNS - BUG Tất cả` | filter `10039` | https://nanhyeager.atlassian.net/issues/?filter=10039 |
| Bộ lọc `TXNS - BUG Mức High (Major)` | filter `10040` | https://nanhyeager.atlassian.net/issues/?filter=10040 |
| Bộ lọc `TXNS - BUG Mức High & Medium` | filter `10041` | https://nanhyeager.atlassian.net/issues/?filter=10041 |
| Bộ lọc `TXNS - Story Yêu cầu (UC)` | filter `10042` | https://nanhyeager.atlassian.net/issues/?filter=10042 |

## 3. Phân công thành viên & Kết quả thực thi

### 3.1. Theo thành viên (Owner / Executed by)

> **Ghi chú minh bạch về tài khoản chạy:** Bộ 261 ca tự động chạy bằng Maestro trên máy kiểm thử cục bộ dùng một tài khoản đẩy API; trường `executedById` và `assignedToId` trên Zephyr được gán theo đúng thành viên phụ trách khu vực (`automation/config.json`) để báo cáo năng suất theo từng người phản ánh đúng phân công.

| Thành viên | Khu phụ trách | Tổng TC | Pass | Fail | Not Executed | Tỷ lệ Pass (đã chạy) | Bug phụ trách (H/M/L) |
|---|---|---:|---:|---:|---:|---:|---|
| Bá Bách | Công khai & Xác thực (CK-XT) | 97 | 49 | 17 | 31 | 74,2% | **16** (2H / 1M / 13L) |
| Đoàn Huy | Nông hộ (NH) + Quản lý SX (SX) | 103 | 46 | 10 | 47 | 82,1% | **10** (1H / 3M / 6L) |
| Hoàng Nam | Nhật ký, Lô & Tem (QL) | 100 | 49 | 28 | 23 | 63,6% | **22** (1H / 4M / 17L) |
| Nam Anh | Quản trị & Nền tảng (QT-NT) + Chung (CHUNG) | 91 | 46 | 16 | 29 | 74,2% | **8** (1H / 1M / 6L) |
| **Tổng** | **6 khu vực** | **391** | **190** | **71** | **130** | **72,8%** | **56** (5H / 9M / 42L) |

### 3.2. Theo khu vực chức năng

| Khu | Tên khu vực | Owner | Tổng | Tự động | Tay | Không chạy | Pass | Fail | Not Executed |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `CK-XT` | Công khai và xác thực | Bá Bách | 97 | 66 | 24 | 7 | 49 | 17 | 31 |
| `NH` | Nông hộ | Đoàn Huy | 34 | 14 | 18 | 2 | 11 | 3 | 20 |
| `SX` | Quản lý – sản xuất | Đoàn Huy | 69 | 42 | 23 | 4 | 35 | 7 | 27 |
| `QL` | Quản lý – nhật ký, lô, tem | Hoàng Nam | 100 | 77 | 22 | 1 | 49 | 28 | 23 |
| `QT-NT` | Quản trị đơn vị và nền tảng | Nam Anh | 67 | 48 | 14 | 5 | 33 | 15 | 19 |
| `CHUNG` | Chung và phi chức năng | Nam Anh | 24 | 14 | 7 | 3 | 13 | 1 | 10 |

### 3.3. Phân loại test case & Effort kiểm thử

**Phân loại 391 test case:** Positive: **137** · Negative: **124** · Network: **34** · Security: **23** · Usability: **22** · Permission: **22** · Boundary: **14** · Compatibility: **9** · Performance: **5** · Accessibility: **1**.

**Effort ước lượng (quy ước thủ công) vs Thực tế đo được (tự động Maestro):**
- Quy ước ước lượng thủ công: `tay` High = 10 phút, Normal = 6 phút, Low = 4 phút; `tu-dong` = 3 phút (chạy flow + soát ảnh); `khong-chay` = 0 phút.
- Thời gian thực tế đo được chỉ gồm 261 ca tự động chạy trên emulator Android 11 (không bao gồm thời gian viết flow, dựng môi trường và soát ảnh bằng mắt).

| Thành viên | Ước lượng toàn bộ 391 ca (phút) | Ước lượng 261 ca tự động (phút) | Thực tế đo được – tự động (phút) | Số ca đã chạy |
|---|---:|---:|---:|---:|
| Bá Bách | 366,0 | 198,0 | 30,5 | 66 |
| Đoàn Huy | 456,0 | 168,0 | 36,4 | 56 |
| Hoàng Nam | 395,0 | 231,0 | 57,0 | 77 |
| Nam Anh | 334,0 | 186,0 | 56,0 | 62 |
| **Tổng** | **1.551,0** (25,9 giờ) | **783,0** (13,1 giờ) | **179,8** (3,0 giờ) | **261** |

## 4. Độ phủ yêu cầu & Kết quả theo Use Case (Traceability Matrix)

| UC | Story | Tên Use Case | Tổng TC | Pass | Fail | Not Executed | Bug phát hiện |
|---|---|---|---:|---:|---:|---:|---|
| `UC_CK_01` | [TXNS-1](https://nanhyeager.atlassian.net/browse/TXNS-1) | Xem trang chủ | 13 | 9 | 2 | 2 | BUG-01 ([TXNS-27](https://nanhyeager.atlassian.net/browse/TXNS-27)), BUG-11 ([TXNS-37](https://nanhyeager.atlassian.net/browse/TXNS-37)) |
| `UC_CK_02` | [TXNS-2](https://nanhyeager.atlassian.net/browse/TXNS-2) | Tra cứu nguồn gốc | 16 | 6 | 2 | 8 | BUG-02 ([TXNS-28](https://nanhyeager.atlassian.net/browse/TXNS-28)), BUG-03 ([TXNS-29](https://nanhyeager.atlassian.net/browse/TXNS-29)) |
| `UC_CK_03` | [TXNS-3](https://nanhyeager.atlassian.net/browse/TXNS-3) | Xem hành trình sản phẩm và tự kiểm chứng | 18 | 5 | 5 | 8 | BUG-12 ([TXNS-38](https://nanhyeager.atlassian.net/browse/TXNS-38)), BUG-14 ([TXNS-40](https://nanhyeager.atlassian.net/browse/TXNS-40)), BUG-15 ([TXNS-41](https://nanhyeager.atlassian.net/browse/TXNS-41)), BUG-16 ([TXNS-42](https://nanhyeager.atlassian.net/browse/TXNS-42)) |
| `UC_CK_04` | [TXNS-4](https://nanhyeager.atlassian.net/browse/TXNS-4) | Báo tem nghi giả | 11 | 8 | 1 | 2 | BUG-13 ([TXNS-39](https://nanhyeager.atlassian.net/browse/TXNS-39)) |
| `UC_CK_05` | [TXNS-5](https://nanhyeager.atlassian.net/browse/TXNS-5) | Xem tổng quan và xuất báo cáo | 12 | 3 | 6 | 3 | BUG-19 ([TXNS-45](https://nanhyeager.atlassian.net/browse/TXNS-45)), BUG-34 ([TXNS-60](https://nanhyeager.atlassian.net/browse/TXNS-60)), BUG-35 ([TXNS-61](https://nanhyeager.atlassian.net/browse/TXNS-61)), BUG-36 ([TXNS-62](https://nanhyeager.atlassian.net/browse/TXNS-62)) |
| `UC_LT_01` | [TXNS-6](https://nanhyeager.atlassian.net/browse/TXNS-6) | Tạo lô thu hoạch | 13 | 9 | 2 | 2 | BUG-43 ([TXNS-69](https://nanhyeager.atlassian.net/browse/TXNS-69)), BUG-44 ([TXNS-70](https://nanhyeager.atlassian.net/browse/TXNS-70)) |
| `UC_LT_02` | [TXNS-7](https://nanhyeager.atlassian.net/browse/TXNS-7) | Tách, gộp, đóng gói lô | 13 | 3 | 5 | 5 | BUG-46 ([TXNS-72](https://nanhyeager.atlassian.net/browse/TXNS-72)), BUG-47 ([TXNS-73](https://nanhyeager.atlassian.net/browse/TXNS-73)), BUG-51 ([TXNS-77](https://nanhyeager.atlassian.net/browse/TXNS-77)), BUG-52 ([TXNS-78](https://nanhyeager.atlassian.net/browse/TXNS-78)), BUG-53 ([TXNS-79](https://nanhyeager.atlassian.net/browse/TXNS-79)) |
| `UC_LT_03` | [TXNS-8](https://nanhyeager.atlassian.net/browse/TXNS-8) | Phát hành và quản lý vòng đời tem QR | 18 | 7 | 7 | 4 | BUG-22 ([TXNS-48](https://nanhyeager.atlassian.net/browse/TXNS-48)), BUG-45 ([TXNS-71](https://nanhyeager.atlassian.net/browse/TXNS-71)), BUG-48 ([TXNS-74](https://nanhyeager.atlassian.net/browse/TXNS-74)), BUG-49 ([TXNS-75](https://nanhyeager.atlassian.net/browse/TXNS-75)), BUG-50 ([TXNS-76](https://nanhyeager.atlassian.net/browse/TXNS-76)), BUG-54 ([TXNS-80](https://nanhyeager.atlassian.net/browse/TXNS-80)), BUG-55 ([TXNS-81](https://nanhyeager.atlassian.net/browse/TXNS-81)) |
| `UC_LT_04` | [TXNS-9](https://nanhyeager.atlassian.net/browse/TXNS-9) | Xử lý cảnh báo tem | 14 | 7 | 3 | 4 | BUG-22 ([TXNS-48](https://nanhyeager.atlassian.net/browse/TXNS-48)), BUG-37 ([TXNS-63](https://nanhyeager.atlassian.net/browse/TXNS-63)), BUG-38 ([TXNS-64](https://nanhyeager.atlassian.net/browse/TXNS-64)) |
| `UC_NK_01` | [TXNS-10](https://nanhyeager.atlassian.net/browse/TXNS-10) | Nông hộ ghi nhật ký canh tác | 21 | 7 | 2 | 12 | BUG-18 ([TXNS-44](https://nanhyeager.atlassian.net/browse/TXNS-44)), BUG-19 ([TXNS-45](https://nanhyeager.atlassian.net/browse/TXNS-45)), BUG-20 ([TXNS-46](https://nanhyeager.atlassian.net/browse/TXNS-46)) |
| `UC_NK_02` | [TXNS-11](https://nanhyeager.atlassian.net/browse/TXNS-11) | Nông hộ ghi thu hoạch khi còn cách ly | 13 | 4 | 1 | 8 | BUG-17 ([TXNS-43](https://nanhyeager.atlassian.net/browse/TXNS-43)), BUG-19 ([TXNS-45](https://nanhyeager.atlassian.net/browse/TXNS-45)) |
| `UC_NK_03` | [TXNS-12](https://nanhyeager.atlassian.net/browse/TXNS-12) | Duyệt và điều chỉnh nhật ký | 14 | 9 | 3 | 2 | BUG-39 ([TXNS-65](https://nanhyeager.atlassian.net/browse/TXNS-65)), BUG-40 ([TXNS-66](https://nanhyeager.atlassian.net/browse/TXNS-66)), BUG-41 ([TXNS-67](https://nanhyeager.atlassian.net/browse/TXNS-67)), BUG-56 ([TXNS-82](https://nanhyeager.atlassian.net/browse/TXNS-82)) |
| `UC_NK_04` | [TXNS-13](https://nanhyeager.atlassian.net/browse/TXNS-13) | Nhập hộ nhật ký | 16 | 11 | 2 | 3 | BUG-22 ([TXNS-48](https://nanhyeager.atlassian.net/browse/TXNS-48)), BUG-42 ([TXNS-68](https://nanhyeager.atlassian.net/browse/TXNS-68)) |
| `UC_NT_01` | [TXNS-14](https://nanhyeager.atlassian.net/browse/TXNS-14) | Đăng nhập, đăng xuất, quên mật khẩu | 28 | 16 | 5 | 7 | BUG-04 ([TXNS-30](https://nanhyeager.atlassian.net/browse/TXNS-30)), BUG-05 ([TXNS-31](https://nanhyeager.atlassian.net/browse/TXNS-31)), BUG-07 ([TXNS-33](https://nanhyeager.atlassian.net/browse/TXNS-33)), BUG-09 ([TXNS-35](https://nanhyeager.atlassian.net/browse/TXNS-35)), BUG-10 ([TXNS-36](https://nanhyeager.atlassian.net/browse/TXNS-36)) |
| `UC_NT_02` | [TXNS-15](https://nanhyeager.atlassian.net/browse/TXNS-15) | Quản lý tài khoản và phân quyền | 19 | 10 | 6 | 3 | BUG-08 ([TXNS-34](https://nanhyeager.atlassian.net/browse/TXNS-34)), BUG-22 ([TXNS-48](https://nanhyeager.atlassian.net/browse/TXNS-48)), BUG-27 ([TXNS-53](https://nanhyeager.atlassian.net/browse/TXNS-53)), BUG-29 ([TXNS-55](https://nanhyeager.atlassian.net/browse/TXNS-55)) |
| `UC_NT_03` | [TXNS-16](https://nanhyeager.atlassian.net/browse/TXNS-16) | Cập nhật hồ sơ đơn vị | 17 | 8 | 4 | 5 | BUG-06 ([TXNS-32](https://nanhyeager.atlassian.net/browse/TXNS-32)), BUG-22 ([TXNS-48](https://nanhyeager.atlassian.net/browse/TXNS-48)), BUG-28 ([TXNS-54](https://nanhyeager.atlassian.net/browse/TXNS-54)) |
| `UC_NT_04` | [TXNS-17](https://nanhyeager.atlassian.net/browse/TXNS-17) | Đăng ký đơn vị thí điểm | 11 | 6 | 1 | 4 | BUG-06 ([TXNS-32](https://nanhyeager.atlassian.net/browse/TXNS-32)) |
| `UC_NT_05` | [TXNS-18](https://nanhyeager.atlassian.net/browse/TXNS-18) | Duyệt đơn vị đăng ký | 13 | 7 | 2 | 4 | BUG-30 ([TXNS-56](https://nanhyeager.atlassian.net/browse/TXNS-56)), BUG-31 ([TXNS-57](https://nanhyeager.atlassian.net/browse/TXNS-57)) |
| `UC_NT_06` | [TXNS-19](https://nanhyeager.atlassian.net/browse/TXNS-19) | Quản lý danh mục dùng chung và quy trình chuẩn | 8 | 2 | 3 | 3 | BUG-19 ([TXNS-45](https://nanhyeager.atlassian.net/browse/TXNS-45)), BUG-32 ([TXNS-58](https://nanhyeager.atlassian.net/browse/TXNS-58)), BUG-33 ([TXNS-59](https://nanhyeager.atlassian.net/browse/TXNS-59)) |
| `UC_NT_07` | [TXNS-20](https://nanhyeager.atlassian.net/browse/TXNS-20) | Tra cứu audit log | 10 | 5 | 1 | 4 | BUG-22 ([TXNS-48](https://nanhyeager.atlassian.net/browse/TXNS-48)) |
| `UC_SX_01` | [TXNS-21](https://nanhyeager.atlassian.net/browse/TXNS-21) | Quản lý vùng trồng, cơ sở và thửa | 23 | 14 | 2 | 7 | BUG-23 ([TXNS-49](https://nanhyeager.atlassian.net/browse/TXNS-49)), BUG-24 ([TXNS-50](https://nanhyeager.atlassian.net/browse/TXNS-50)) |
| `UC_SX_02` | [TXNS-22](https://nanhyeager.atlassian.net/browse/TXNS-22) | Quản lý nông hộ | 14 | 6 | 0 | 8 | — |
| `UC_SX_03` | [TXNS-23](https://nanhyeager.atlassian.net/browse/TXNS-23) | Quản lý danh mục vật tư | 11 | 7 | 2 | 2 | BUG-22 ([TXNS-48](https://nanhyeager.atlassian.net/browse/TXNS-48)), BUG-25 ([TXNS-51](https://nanhyeager.atlassian.net/browse/TXNS-51)) |
| `UC_SX_04` | [TXNS-24](https://nanhyeager.atlassian.net/browse/TXNS-24) | Quản lý quy trình mẫu và biểu mẫu | 5 | 2 | 1 | 2 | BUG-22 ([TXNS-48](https://nanhyeager.atlassian.net/browse/TXNS-48)) |
| `UC_SX_05` | [TXNS-25](https://nanhyeager.atlassian.net/browse/TXNS-25) | Quản lý sản phẩm, chứng nhận, kiểm nghiệm | 16 | 6 | 2 | 8 | BUG-21 ([TXNS-47](https://nanhyeager.atlassian.net/browse/TXNS-47)), BUG-26 ([TXNS-52](https://nanhyeager.atlassian.net/browse/TXNS-52)) |
| `CHUNG` | [TXNS-26](https://nanhyeager.atlassian.net/browse/TXNS-26) | Quy tắc chung (BR-C01..14), phi chức năng (NFR01..08), phân quyền | 24 | 13 | 1 | 10 | BUG-56 ([TXNS-82](https://nanhyeager.atlassian.net/browse/TXNS-82)) |

## 5. Tổng hợp lỗi (56 Bug trên Jira)

Tất cả 56 bug hiện ở trạng thái **To Do** (chưa có bản sửa từ đội phát triển để retest). Jira Cloud không có trường Severity riêng nên nhóm quy ước **Priority = Severity** (`High = Major`, `Medium = Minor`, `Low = Trivial`) kèm nhãn `severity-major|minor|trivial`. Mỗi bug đã đính kèm ảnh chụp màn hình / log bằng chứng (tổng **252 tệp**) và liên kết `Relates` tới Story UC; 71/71 execution Fail trên Zephyr đều đã liên kết tới issue Bug tương ứng. Riêng `BUG-17` và `BUG-18` (`ca: []`) là lỗi thật phát hiện trong quá trình chạy dù không làm Fail trực tiếp ca tự động nào.

### 5.1. Chi tiết 5 Bug mức High (Major) – Ưu tiên khắc phục trước khi phát hành

#### BUG-01 ([TXNS-27](https://nanhyeager.atlassian.net/browse/TXNS-27)) – Mở app khi chưa đăng nhập vào màn Đăng nhập thay vì Trang chủ, khách không có lối về Trang chủ
- **UC / Màn:** `UC_CK_01` ([TXNS-1](https://nanhyeager.atlassian.net/browse/TXNS-1)) · `MB-CK-01`, `MB-XT-01` · **Assignee:** Bá Bách
- **Test case liên quan:** `TC-MB-CK-01-01`
- **Thực tế:** Màn đầu là "Đăng nhập" ("Chọn vai trò của bạn để tiếp tục."), không phải Trang chủ. Màn này không có nút quay lại hay liên kết về Trang chủ; bấm Back thì thoát ra launcher. Trang chủ vẫn tồn tại: mở thẳng route (cong-khai) hoặc bấm mũi tên lùi ở màn "Nhập mã tem" (mở bằng deep link /tra-cuu) thì tới Trang chủ.
- **Mong đợi (SRS):** Theo đặc tả MB-CK-01 (Trang chủ "Mở từ: Mở app; ... sau đăng xuất") và UC_CK_01 MF01: khách mở app thấy Trang chủ "Biết rõ nông sản bạn mua đến từ đâu", với nút "Quét tem QR", "Nhập mã in dưới tem", không bị yêu cầu đăng nhập.
- **Tác động:** Người tiêu dùng (khách) mở app không tới được quét tem, tra mã, báo tem giả, đăng ký thí điểm.
- **Nguyên nhân nghi ngờ (đọc mã SUT):** Suy đoán, chưa kiểm: (auth)/_layout.tsx đặt unstable_settings.anchor = 'dang-nhap' và nhóm (auth) được Stack.Protected mở khi chưa có phiên, nên route "/" rơi vào màn Đăng nhập thay vì (cong-khai)/index.

#### BUG-14 ([TXNS-40](https://nanhyeager.atlassian.net/browse/TXNS-40)) – Hồ sơ hành trình hiện khối "Tem chính hãng" trước khi kiểm chữ ký, kể cả khi mở bằng mã gõ tay (không có chữ ký để kiểm)
- **UC / Màn:** `UC_CK_03` ([TXNS-3](https://nanhyeager.atlassian.net/browse/TXNS-3)) · `MB-CK-04` · **Assignee:** Bá Bách
- **Test case liên quan:** `TC-MB-CK-04-06`, `TC-MB-CK-04-07`
- **Thực tế:** Khối mang tiêu đề "Tem chính hãng" ("Dữ liệu hành trình được ký số và nối chuỗi, không sửa được sau khi ghi.") hiện ngay, khi chưa có kết quả kiểm chữ ký nào. Với mã gõ tay cũng vậy, dù không có chữ ký tem để kiểm.
- **Mong đợi (SRS):** UC_CK_03 BR01: chỉ hiện "Tem chính hãng" sau khi chữ ký tem đã kiểm và khớp. AF01 (mở từ mã gõ tay): không khẳng định tem chính hãng; dòng "Chữ ký tem" ghi chưa kiểm.
- **Tác động:** App khẳng định tem chính hãng khi chưa kiểm, đi ngược mục đích chống hàng giả: người mua tra một mã chép từ tem giả vẫn thấy "Tem chính hãng". Vì vậy để High.
- **Nguyên nhân nghi ngờ (đọc mã SUT):** Đọc mã, chưa kiểm bằng sửa: apps/mobile/src/features/cong-khai/JourneyView.tsx (khối VerifyBox, dòng 135–147) luôn vẽ tiêu đề "Tem chính hãng", chỉ đổi khi có dòng kết quả ✕. Bảng đối chiếu của đội phát triển cũng ghi BR01 "Một phần, hiện cả khi chưa kiểm" và AF01 "Một phần, vẫn hiện Tem chính hãng".

#### BUG-17 ([TXNS-43](https://nanhyeager.atlassian.net/browse/TXNS-43)) – Khu Nông hộ - mọi banner có chèn dữ liệu không hiện chữ, thay bằng lỗi "Text strings must be rendered within a <Text> component."
- **UC / Màn:** `UC_NK_02` ([TXNS-11](https://nanhyeager.atlassian.net/browse/TXNS-11)) · `MB-NH-01`, `MB-NH-03`, `MB-NH-02`, `MB-NH-05`, `MB-NH-06`, `MB-NH-08` · **Assignee:** Đoàn Huy
- **Test case liên quan:** *Phát hiện khi chạy (không làm Fail trực tiếp ca tự động)*
- **Thực tế:** Cả hai màn đều KHÔNG hiện câu cảnh báo cách ly. Thay vào đó app bật một hộp lỗi đỏ ở chân màn, nội dung "Text strings must be rendered within a <Text> component." Hộp lỗi này bám lại khi chuyển sang tab Nhật ký, Thửa, Tôi. Kết xuất cây phần tử (uiautomator dump) của cả hai màn không có nút văn bản nào chứa "Chưa được thu hoạch" hay "Đang cách ly thuốc", nhưng có nút lỗi nói trên.
- **Mong đợi (SRS):** Theo UC_NK_02 MH01 (STT 4, 5, 6) và BR01: màn chặn hiện nhãn "Chưa được thu hoạch", câu giải thích và ngày được thu hoạch; Trang chính hiện "Đang cách ly thuốc. Chưa được thu hoạch đến [ngày]." Không có hộp lỗi kỹ thuật nào.
- **Tác động:** Nông hộ mất hẳn thông tin quan trọng nhất của UC_NK_02 (còn cách ly tới ngày nào) ở cả Trang chính lẫn màn chặn, và thấy một câu lỗi kỹ thuật tiếng Anh. Trong bản phát hành (không phải dev) React Native ném lỗi thay vì vẽ hộp đỏ, nên nguy cơ màn trắng. Cùng lỗi gốc còn làm hỏng 3 dải cảnh báo khác của khu (xem nguyen_nhan_nghi_ngo). Trên bản dev, hộp lỗi còn phủ dải đáy màn (đo: [10,568]-[310,615] ở khổ 320×640) và nuốt cú chạm, nên nút "Đã hiểu" ở cuối màn chặn không bấm được nếu không cuộn cho nút lên giữa màn.
- **Nguyên nhân nghi ngờ (đọc mã SUT):** Đọc mã nguồn ở commit ghim: `src/ui/index.tsx:193` `Banner` chỉ bọc con vào `<Text>` khi `typeof children === 'string'`; con là mảng (chữ + biểu thức) thì render thẳng chuỗi vào `<View>`. Năm chỗ gọi trong khu nông hộ rơi vào trường hợp này: `features/nong-dan/chung.tsx:48` (Trang chính, Thửa), `features/nong-dan/ThuHoach.tsx:110` (màn chặn), `features/nong-dan/GhiNhatKy.tsx:278` (xem trước ngày thu hoạch khi ghi phun thuốc), `features/nong-dan/Toi.tsx:30` (còn nhật ký lưu trên máy), `features/nong-dan/ChiTietNhatKy.tsx:76` (HTX yêu cầu bổ sung). Đã kiểm chạy thật 3 chỗ đầu (Trang chính + màn Thửa, màn chặn thu hoạch, dải xem trước ngày thu hoạch ở biểu mẫu Phun thuốc); 2 chỗ còn lại (màn Tôi, chi tiết nhật ký) suy từ mã nguồn, cần ca riêng xác nhận.

#### BUG-30 ([TXNS-56](https://nanhyeager.atlassian.net/browse/TXNS-56)) – Mở chi tiết đơn vị đã có người xử lý (sau khi từ chối hoặc duyệt) bị lỗi 500 trên máy chủ, màn hình chỉ hiện "Có lỗi xảy ra, vui lòng thử lại"
- **UC / Màn:** `UC_NT_05` ([TXNS-18](https://nanhyeager.atlassian.net/browse/TXNS-18)) · `MB-NT-02` · **Assignee:** Nam Anh
- **Test case liên quan:** `TC-MB-NT-02-07`
- **Thực tế:** Màn chi tiết "Hồ sơ đơn vị" báo lỗi "Có lỗi xảy ra, vui lòng thử lại" kèm nút "Thử lại", không xem được lý do từ chối, người từ chối, thời điểm xử lý hay bất kỳ thông tin nào của đơn vị. Trên log backend (`api.log` lúc 08:47:53), `GET /api/tenants/{id}` ném HTTP 500 `IllegalStateException: Không được đổi ngữ cảnh tenant khi giao dịch đang mở`.
- **Mong đợi (SRS):** Theo SRS UC_NT_05 MF03: sau khi từ chối, mở chi tiết đơn vị ở tab "Bị từ chối" hiển thị đầy đủ hồ sơ cùng "Lý do từ chối", "Người từ chối", "Xử lý lúc".
- **Tác động:** Quản trị nền tảng không thể xem lại chi tiết bất kỳ đơn vị nào đã được duyệt/từ chối có ghi nhận `reviewed_by`, làm gãy hoàn toàn nghiệp vụ tra cứu hồ sơ và tạm ngừng/mở lại đơn vị vừa duyệt.
- **Nguyên nhân nghi ngờ (đọc mã SUT):** Đọc stack trace trong `runs/20261213-011751/logs/api.log`: `TenantQueryService.get` (TenantQueryService.java:117) chạy trong giao dịch `@Transactional`, khi đơn vị có `reviewed_by != null` thì gọi `reviewerName` (dòng 134) → `IamFacade.findLoginById` (đánh dấu `@SystemTask`) → `SystemTaskAspect` gọi `TenantContextHolder.switchTo` giữa giao dịch đang mở nên bị chặn bằng `IllegalStateException`.

#### BUG-48 ([TXNS-74](https://nanhyeager.atlassian.net/browse/TXNS-74)) – Kích hoạt đợt tem gắn lô sản phẩm (P-2026-0002) từ thửa bị điều chỉnh lùi ngày phun (cảnh báo cách ly) vẫn thành công "Đã kích hoạt tem."
- **UC / Màn:** `UC_LT_03` ([TXNS-8](https://nanhyeager.atlassian.net/browse/TXNS-8)) · `MB-QL-LT09` · **Assignee:** Hoàng Nam
- **Test case liên quan:** `TC-MB-QL-LT09-03`
- **Thực tế:** Hệ thống KHÔNG chặn kích hoạt mà báo thành công "Đã kích hoạt tem." (đợt #T-0010 chuyển sang Đã kích hoạt). Cờ cảnh báo cách ly chỉ gắn lên lô thu hoạch chưa đóng gói của A-05 mà không lan sang lô sản phẩm đã đóng gói P-2026-0002 nên tem vẫn kích hoạt và lưu hành được.
- **Mong đợi (SRS):** Theo SRS UC_LT_03 EX04 (và UC_LT_01 TBD04): từ chối kích hoạt với thông báo "Lô [mã lô] đang bị cảnh báo cách ly. Không thể kích hoạt tem tới khi Quản trị HTX xử lý.", giữ đợt tem ở trạng thái "Đã tạo".
- **Tác động:** Vi phạm kiểm soát an toàn thực phẩm / cách ly thuốc BVTV: lô sản phẩm đã đóng gói từ thửa vi phạm thời gian cách ly vẫn được kích hoạt tem QR đưa ra thị trường.

### 5.2. Tóm tắt 9 Bug mức Medium (Minor)

| Mã | Jira | UC | Assignee | Tóm tắt | Ca Fail |
|---|---|---|---|---|---|
| `BUG-07` | [TXNS-33](https://nanhyeager.atlassian.net/browse/TXNS-33) | `UC_NT_01` | Bá Bách | Đang đăng nhập mà mở liên kết đặt lại mật khẩu thì app im lặng về Trang chủ, không mở màn đặt lại cũng không báo phải đăng xuất | TC-MB-XT-03-11 |
| `BUG-20` | [TXNS-46](https://nanhyeager.atlassian.net/browse/TXNS-46) | `UC_NK_01` | Đoàn Huy | Ô "Liều lượng" của bước Phun thuốc nhận số 0 và chữ bất kỳ, không áp quy tắc "phải là số lớn hơn 0" (EX07) | TC-MB-NH-02-11 |
| `BUG-24` | [TXNS-50](https://nanhyeager.atlassian.net/browse/TXNS-50) | `UC_SX_01` | Đoàn Huy | Sửa thửa đã có vụ thì bắt buộc nhập "Vụ hiện tại", không cho xóa trắng vụ dù SRS khai trường này không bắt buộc (MH02 STT 6) | TC-MB-SX-06-08 |
| `BUG-25` | [TXNS-51](https://nanhyeager.atlassian.net/browse/TXNS-51) | `UC_SX_03` | Đoàn Huy | Thêm vật tư chọn nhóm của Thuốc BVTV ("Trừ sâu") rồi đổi loại sang Phân bón vẫn gửi và lưu nhóm cũ "Trừ sâu" cho phân bón | TC-MB-SX-12-11 |
| `BUG-36` | [TXNS-62](https://nanhyeager.atlassian.net/browse/TXNS-62) | `UC_CK_05` | Hoàng Nam | Chọn vụ chưa có dữ liệu trên Tổng quan vẫn giữ số liệu toàn đơn vị, không hiện hướng dẫn EX03 và không khóa nút "Xuất Excel" | TC-MB-QL-TQ01-19 |
| `BUG-45` | [TXNS-71](https://nanhyeager.atlassian.net/browse/TXNS-71) | `UC_LT_03` | Hoàng Nam | Ô tìm kiếm ở màn Lô & tem (Đợt tem, Lô thu hoạch, Lô sản phẩm) không lọc danh sách do backend bỏ qua tham số q | TC-MB-QL-LT01-06 |
| `BUG-50` | [TXNS-76](https://nanhyeager.atlassian.net/browse/TXNS-76) | `UC_LT_03` | Hoàng Nam | Màn Quét tem nội bộ từ chối URL tem thùng SSCC (AI 00) hợp lệ của chính đơn vị với lỗi "Mã không đúng dạng tem GS1 Digital Link" | TC-MB-QL-LT10-03 |
| `BUG-55` | [TXNS-81](https://nanhyeager.atlassian.net/browse/TXNS-81) | `UC_LT_03` | Hoàng Nam | Thu hồi một tem serial từ chi tiết cảnh báo không làm tăng số đếm thẻ "Đã thu hồi" ở màn Vòng đời tem (vẫn giữ 10) | TC-MB-QL-CB02-07 |
| `BUG-56` | [TXNS-82](https://nanhyeager.atlassian.net/browse/TXNS-82) | `UC_NK_03` | Nam Anh | Dòng "Sự kiện điều chỉnh" trên màn Audit log thiếu hoàn toàn giá trị cũ → mới và lý do điều chỉnh | TC-CHUNG-NGHIEPVU-05 |

### 5.3. Danh mục đầy đủ 56 Bug (bàn giao đội phát triển)

| Mã | Jira | Mức độ | UC | Màn | Assignee | Ca Fail | Tóm tắt |
|---|---|---|---|---|---|---:|---|
| `BUG-01` | [TXNS-27](https://nanhyeager.atlassian.net/browse/TXNS-27) | High (Major) | `UC_CK_01` | MB-CK-01, MB-XT-01 | Bá Bách | 1 | Mở app khi chưa đăng nhập vào màn Đăng nhập thay vì Trang chủ, khách không có lối về Trang chủ |
| `BUG-02` | [TXNS-28](https://nanhyeager.atlassian.net/browse/TXNS-28) | Low (Trivial) | `UC_CK_02` | MB-CK-02, MB-CK-03 | Bá Bách | 1 | Màn quét tem và màn nhập mã thiếu nút "Xem ví dụ kết quả tem không hợp lệ" (UC_CK_02 AF04) |
| `BUG-03` | [TXNS-29](https://nanhyeager.atlassian.net/browse/TXNS-29) | Low (Trivial) | `UC_CK_02` | MB-CK-03, MB-CK-07 | Bá Bách | 1 | Màn nhập mã tem không có nút "Báo tem nghi giả" ở chân màn (UC_CK_02 AF05) |
| `BUG-04` | [TXNS-30](https://nanhyeager.atlassian.net/browse/TXNS-30) | Low (Trivial) | `UC_NT_01` | MB-XT-01 | Bá Bách | 1 | Màn Đăng nhập thiếu liên kết "Đăng ký thí điểm" (UC_NT_01 AF04) |
| `BUG-05` | [TXNS-31](https://nanhyeager.atlassian.net/browse/TXNS-31) | Low (Trivial) | `UC_NT_01` | MB-NH-08, MB-XT-01 | Bá Bách | 1 | Đăng xuất (nông hộ, mục "Tôi") đưa về Trang chủ thay vì màn Đăng nhập (UC_NT_01 MF03 bước 3) |
| `BUG-06` | [TXNS-32](https://nanhyeager.atlassian.net/browse/TXNS-32) | Low (Trivial) | `UC_NT_04` | MB-CK-10, MB-QT-02 | Bá Bách | 2 | Kiểm tra Mã số thuế cho phép 10 hoặc 13 chữ số (đăng ký thí điểm nhận MST 13 số; hồ sơ đơn vị báo câu 10 hoặc 13 chữ số), SRS chỉ cho 10 chữ số |
| `BUG-07` | [TXNS-33](https://nanhyeager.atlassian.net/browse/TXNS-33) | Medium (Minor) | `UC_NT_01` | MB-XT-03 | Bá Bách | 1 | Đang đăng nhập mà mở liên kết đặt lại mật khẩu thì app im lặng về Trang chủ, không mở màn đặt lại cũng không báo phải đăng xuất |
| `BUG-08` | [TXNS-34](https://nanhyeager.atlassian.net/browse/TXNS-34) | Low (Trivial) | `UC_NT_02` | MB-XT-04 | Bá Bách | 1 | Màn kích hoạt tài khoản gặp liên kết mời sai thì chỉ còn banner lỗi, không có ô dán liên kết khác hay nút thử lại |
| `BUG-09` | [TXNS-35](https://nanhyeager.atlassian.net/browse/TXNS-35) | Low (Trivial) | `UC_NT_01` | MB-XT-03 | Bá Bách | 1 | Liên kết đặt lại mật khẩu đã dùng hoặc hết hạn chỉ báo lỗi, thiếu link "Gửi lại hướng dẫn" (UC_NT_01 EX12) |
| `BUG-10` | [TXNS-36](https://nanhyeager.atlassian.net/browse/TXNS-36) | Low (Trivial) | `UC_NT_01` | MB-XT-03 | Bá Bách | 1 | Đặt lại mật khẩu với hai ô không khớp thì báo lỗi nhưng không xóa ô "Nhập lại mật khẩu" (UC_NT_01 EX14) |
| `BUG-11` | [TXNS-37](https://nanhyeager.atlassian.net/browse/TXNS-37) | Low (Trivial) | `UC_CK_01` | MB-CK-01 | Bá Bách | 1 | Trang chủ không có ô mã truy xuất và nút kiểm tra ở khối đầu (UC_CK_01 MF02, MH01 STT 9–10) |
| `BUG-12` | [TXNS-38](https://nanhyeager.atlassian.net/browse/TXNS-38) | Low (Trivial) | `UC_CK_03` | MB-CK-05 | Bá Bách | 1 | Trang tem không hợp lệ thiếu nút "Về trang chủ" (UC_CK_03 AF07, MH02 STT 10) |
| `BUG-13` | [TXNS-39](https://nanhyeager.atlassian.net/browse/TXNS-39) | Low (Trivial) | `UC_CK_04` | MB-CK-07 | Bá Bách | 1 | Báo tem nghi giả vượt giới hạn của thiết bị thì app báo chung "Chưa gửi được báo cáo. Vui lòng thử lại." thay câu vượt giới hạn |
| `BUG-14` | [TXNS-40](https://nanhyeager.atlassian.net/browse/TXNS-40) | High (Major) | `UC_CK_03` | MB-CK-04 | Bá Bách | 2 | Hồ sơ hành trình hiện khối "Tem chính hãng" trước khi kiểm chữ ký, kể cả khi mở bằng mã gõ tay (không có chữ ký để kiểm) |
| `BUG-15` | [TXNS-41](https://nanhyeager.atlassian.net/browse/TXNS-41) | Low (Trivial) | `UC_CK_03` | MB-CK-04 | Bá Bách | 1 | Hồ sơ hành trình không có nút "Thu gọn kết quả" sau khi tự kiểm chứng |
| `BUG-16` | [TXNS-42](https://nanhyeager.atlassian.net/browse/TXNS-42) | Low (Trivial) | `UC_CK_03` | MB-CK-04 | Bá Bách | 1 | Dòng "Lịch sử quét" báo quét bất thường nhưng không kèm link "Báo tem nghi giả" |
| `BUG-17` | [TXNS-43](https://nanhyeager.atlassian.net/browse/TXNS-43) | High (Major) | `UC_NK_02` | MB-NH-01, MB-NH-03, MB-NH-02, MB-NH-05, MB-NH-06, MB-NH-08 | Đoàn Huy | 0 | Khu Nông hộ - mọi banner có chèn dữ liệu không hiện chữ, thay bằng lỗi "Text strings must be rendered within a <Text> component." |
| `BUG-18` | [TXNS-44](https://nanhyeager.atlassian.net/browse/TXNS-44) | Low (Trivial) | `UC_NK_01` | MB-NH-01, MB-NH-06 | Đoàn Huy | 0 | Nhãn mục "Thửa" trên thanh điều hướng dưới đổi thành "Thửa của tôi" sau khi mở tab, không về lại |
| `BUG-19` | [TXNS-45](https://nanhyeager.atlassian.net/browse/TXNS-45) | Low (Trivial) | `UC_NK_01` | MB-NH-01, MB-NH-03, MB-NT-03, MB-QL-TQ01 | Đoàn Huy | 4 | Vai trò khác mở đường dẫn khu không thuộc quyền (Nông hộ, Nền tảng, Quản lý) thì bị đưa về Trang chủ công khai, không có câu "Bạn không có quyền thực hiện thao tác này." |
| `BUG-20` | [TXNS-46](https://nanhyeager.atlassian.net/browse/TXNS-46) | Medium (Minor) | `UC_NK_01` | MB-NH-02 | Đoàn Huy | 1 | Ô "Liều lượng" của bước Phun thuốc nhận số 0 và chữ bất kỳ, không áp quy tắc "phải là số lớn hơn 0" (EX07) |
| `BUG-21` | [TXNS-47](https://nanhyeager.atlassian.net/browse/TXNS-47) | Low (Trivial) | `UC_SX_05` | MB-SX-15 | Đoàn Huy | 1 | Màn Sản phẩm & chứng nhận khi đơn vị chưa có sản phẩm hiện "Chưa có sản phẩm phù hợp." và thiếu câu hướng dẫn bấm Thêm sản phẩm |
| `BUG-22` | [TXNS-48](https://nanhyeager.atlassian.net/browse/TXNS-48) | Low (Trivial) | `UC_SX_03` | MB-SX-10, MB-SX-13, MB-QT-02, MB-QT-03, MB-QT-06, MB-QL-CB01, MB-QL-NK03, MB-QL-LT08 | Đoàn Huy | 9 | Màn chặn phân quyền khu Quản lý hiện "Bạn không có quyền truy cập trang này." thay cho câu SRS và lộ tên route thô trên thanh tiêu đề |
| `BUG-23` | [TXNS-49](https://nanhyeager.atlassian.net/browse/TXNS-49) | Low (Trivial) | `UC_SX_01` | MB-SX-03 | Đoàn Huy | 1 | Trường "Chứng nhận" ở chi tiết vùng trồng hiện mã nội bộ viết hoa ("VIETGAP") thay vì tên loại chứng nhận ("VietGAP") |
| `BUG-24` | [TXNS-50](https://nanhyeager.atlassian.net/browse/TXNS-50) | Medium (Minor) | `UC_SX_01` | MB-SX-06 | Đoàn Huy | 1 | Sửa thửa đã có vụ thì bắt buộc nhập "Vụ hiện tại", không cho xóa trắng vụ dù SRS khai trường này không bắt buộc (MH02 STT 6) |
| `BUG-25` | [TXNS-51](https://nanhyeager.atlassian.net/browse/TXNS-51) | Medium (Minor) | `UC_SX_03` | MB-SX-12, MB-SX-11 | Đoàn Huy | 1 | Thêm vật tư chọn nhóm của Thuốc BVTV ("Trừ sâu") rồi đổi loại sang Phân bón vẫn gửi và lưu nhóm cũ "Trừ sâu" cho phân bón |
| `BUG-26` | [TXNS-52](https://nanhyeager.atlassian.net/browse/TXNS-52) | Low (Trivial) | `UC_SX_05` | MB-SX-17 | Đoàn Huy | 1 | Lưu sản phẩm mới xong quay về danh sách sản phẩm thay vì mở khóa thêm chứng nhận và kết quả kiểm nghiệm ngay cho sản phẩm vừa tạo |
| `BUG-27` | [TXNS-53](https://nanhyeager.atlassian.net/browse/TXNS-53) | Low (Trivial) | `UC_NT_02` | MB-QT-01 | Nam Anh | 1 | Thanh tab dưới khu Quản lý không ẩn tab theo quyền, vai trò Chỉ xem vẫn thấy tab "Nhật ký" và "Lô & tem" |
| `BUG-28` | [TXNS-54](https://nanhyeager.atlassian.net/browse/TXNS-54) | Low (Trivial) | `UC_NT_03` | MB-QT-02 | Nam Anh | 1 | Rời màn Hồ sơ đơn vị khi có thay đổi chưa lưu không hiện hộp thoại hỏi xác nhận, làm mất dữ liệu vừa sửa (UC_NT_03 AF01) |
| `BUG-29` | [TXNS-55](https://nanhyeager.atlassian.net/browse/TXNS-55) | Low (Trivial) | `UC_NT_02` | MB-QT-03 | Nam Anh | 3 | Màn Ma trận phân quyền không có chức năng "+ Thêm vai trò" riêng trên mobile (UC_NT_02 MF04) |
| `BUG-30` | [TXNS-56](https://nanhyeager.atlassian.net/browse/TXNS-56) | High (Major) | `UC_NT_05` | MB-NT-02 | Nam Anh | 1 | Mở chi tiết đơn vị đã có người xử lý (sau khi từ chối hoặc duyệt) bị lỗi 500 trên máy chủ, màn hình chỉ hiện "Có lỗi xảy ra, vui lòng thử lại" |
| `BUG-31` | [TXNS-57](https://nanhyeager.atlassian.net/browse/TXNS-57) | Low (Trivial) | `UC_NT_05` | MB-NT-02 | Nam Anh | 1 | Duyệt đơn vị khi không tạo được tài khoản quản trị (trùng email liên hệ) hiện câu lỗi chi tiết của máy chủ thay cho câu EX04 của SRS |
| `BUG-32` | [TXNS-58](https://nanhyeager.atlassian.net/browse/TXNS-58) | Low (Trivial) | `UC_NT_06` | MB-NT-04 | Nam Anh | 1 | Danh mục dùng chung (Thuốc BVTV) khu Nền tảng không có nút "+ Thêm" để thêm mục mới trên mobile (UC_NT_06 MF01) |
| `BUG-33` | [TXNS-59](https://nanhyeager.atlassian.net/browse/TXNS-59) | Low (Trivial) | `UC_NT_06` | MB-NT-04 | Nam Anh | 1 | Ngừng dùng mục danh mục dùng chung hiện "Đã lưu." thay cho thông báo "Đã ngừng dùng [tên mục]." theo SRS (UC_NT_06 MF02) |
| `BUG-34` | [TXNS-60](https://nanhyeager.atlassian.net/browse/TXNS-60) | Low (Trivial) | `UC_CK_05` | MB-QL-TQ01 | Hoàng Nam | 1 | Màn Tổng quan thiếu dòng phụ trên 4 thẻ chỉ số theo SRS ("trên N tem đã tạo", "% so với tháng trước", "Điều tra ngay →") |
| `BUG-35` | [TXNS-61](https://nanhyeager.atlassian.net/browse/TXNS-61) | Low (Trivial) | `UC_CK_05` | MB-QL-TQ01 | Hoàng Nam | 3 | Khối Cần xử lý và Tỷ lệ hộ ghi đủ nhật ký trên màn Tổng quan thiếu nút "Xem tất cả", "Chi tiết" và liên kết "nhập hộ" (UC_CK_05 AF02, AF03, AF05) |
| `BUG-36` | [TXNS-62](https://nanhyeager.atlassian.net/browse/TXNS-62) | Medium (Minor) | `UC_CK_05` | MB-QL-TQ01 | Hoàng Nam | 1 | Chọn vụ chưa có dữ liệu trên Tổng quan vẫn giữ số liệu toàn đơn vị, không hiện hướng dẫn EX03 và không khóa nút "Xuất Excel" |
| `BUG-37` | [TXNS-63](https://nanhyeager.atlassian.net/browse/TXNS-63) | Low (Trivial) | `UC_LT_04` | MB-QL-CB01 | Hoàng Nam | 1 | Danh sách Cảnh báo tem thiếu nút "Bỏ qua" và "Thu hồi tem" ngay trên dòng cảnh báo "Mới" (UC_LT_04 AF01) |
| `BUG-38` | [TXNS-64](https://nanhyeager.atlassian.net/browse/TXNS-64) | Low (Trivial) | `UC_LT_04` | MB-QL-CB02 | Hoàng Nam | 1 | Mở chi tiết cảnh báo trạng thái "Mới" không tự động chuyển sang "Đang điều tra" theo SRS (UC_LT_04 MF02) |
| `BUG-39` | [TXNS-65](https://nanhyeager.atlassian.net/browse/TXNS-65) | Low (Trivial) | `UC_NK_03` | MB-QL-NK01 | Hoàng Nam | 1 | Danh sách Nhật ký canh tác khi rỗng hiện "Không có nhật ký" thay cho câu SRS "Không có nhật ký nào trong mục này." (UC_NK_03 EX01) |
| `BUG-40` | [TXNS-66](https://nanhyeager.atlassian.net/browse/TXNS-66) | Low (Trivial) | `UC_NK_03` | MB-QL-NK02 | Hoàng Nam | 1 | Lưu sự kiện điều chỉnh nhật ký hiện thông báo "Đã lưu điều chỉnh." thay cho câu SRS "Đã lưu sự kiện điều chỉnh." (UC_NK_03 MF03) |
| `BUG-41` | [TXNS-67](https://nanhyeager.atlassian.net/browse/TXNS-67) | Low (Trivial) | `UC_NK_03` | MB-QL-NK02 | Hoàng Nam | 1 | Đóng yêu cầu kiểm tra ngày phun với kết quả ngắn hơn 5 ký tự hiện "Vui lòng nhập kết quả kiểm tra (tối thiểu 5 ký tự)." thay câu SRS |
| `BUG-42` | [TXNS-68](https://nanhyeager.atlassian.net/browse/TXNS-68) | Low (Trivial) | `UC_NK_04` | MB-QL-NK03 | Hoàng Nam | 1 | Màn Nhập hộ nhật ký khi chọn nông hộ chưa có thửa hiện "Nông hộ chưa có thửa đang canh tác." (thiếu chữ "này" so với SRS) |
| `BUG-43` | [TXNS-69](https://nanhyeager.atlassian.net/browse/TXNS-69) | Low (Trivial) | `UC_LT_01` | MB-QL-LT02 | Hoàng Nam | 1 | Tạo lô thu hoạch thành công hiện hộp thoại "Đã tạo lô thu hoạch" + mã thay cho câu SRS "Đã tạo lô [mã lô]." (UC_LT_01 MF01) |
| `BUG-44` | [TXNS-70](https://nanhyeager.atlassian.net/browse/TXNS-70) | Low (Trivial) | `UC_LT_01` | MB-QL-LT02 | Hoàng Nam | 1 | Form Tạo lô thu hoạch không có nút "Huỷ" để đóng form theo SRS (UC_LT_01 AF03) |
| `BUG-45` | [TXNS-71](https://nanhyeager.atlassian.net/browse/TXNS-71) | Medium (Minor) | `UC_LT_03` | MB-QL-LT01 | Hoàng Nam | 1 | Ô tìm kiếm ở màn Lô & tem (Đợt tem, Lô thu hoạch, Lô sản phẩm) không lọc danh sách do backend bỏ qua tham số q |
| `BUG-46` | [TXNS-72](https://nanhyeager.atlassian.net/browse/TXNS-72) | Low (Trivial) | `UC_LT_02` | MB-QL-LT07 | Hoàng Nam | 1 | Đồ thị lô sản phẩm thiếu nút "Tem sản phẩm" trong cây và nhãn cách ly không nêu số lô nguồn ("Đủ cách ly cả 2 lô nguồn") theo SRS |
| `BUG-47` | [TXNS-73](https://nanhyeager.atlassian.net/browse/TXNS-73) | Low (Trivial) | `UC_LT_02` | MB-QL-LT07 | Hoàng Nam | 1 | Đồ thị lô sản phẩm có nhiều thùng hiển thị toàn bộ danh sách thùng, không thu gọn thành 2 thùng đầu kèm nút "+ N thùng khác" (UC_LT_02 AF02) |
| `BUG-48` | [TXNS-74](https://nanhyeager.atlassian.net/browse/TXNS-74) | High (Major) | `UC_LT_03` | MB-QL-LT09 | Hoàng Nam | 1 | Kích hoạt đợt tem gắn lô sản phẩm (P-2026-0002) từ thửa bị điều chỉnh lùi ngày phun (cảnh báo cách ly) vẫn thành công "Đã kích hoạt tem." |
| `BUG-49` | [TXNS-75](https://nanhyeager.atlassian.net/browse/TXNS-75) | Low (Trivial) | `UC_LT_03` | MB-QL-LT09 | Hoàng Nam | 1 | Khối xem trước tem thiếu câu giải thích tham số chữ ký s dưới URL và không ghép mẫu "Lô [mã] · HSD [ngày]" theo SRS (UC_LT_03 MF04) |
| `BUG-50` | [TXNS-76](https://nanhyeager.atlassian.net/browse/TXNS-76) | Medium (Minor) | `UC_LT_03` | MB-QL-LT10 | Hoàng Nam | 1 | Màn Quét tem nội bộ từ chối URL tem thùng SSCC (AI 00) hợp lệ của chính đơn vị với lỗi "Mã không đúng dạng tem GS1 Digital Link" |
| `BUG-51` | [TXNS-77](https://nanhyeager.atlassian.net/browse/TXNS-77) | Low (Trivial) | `UC_LT_02` | MB-QL-LT06 | Hoàng Nam | 1 | Đóng gói lô sản phẩm thành công hiện hộp "Đã đóng gói" + "Lô sản phẩm [mã]" thay cho mẫu SRS "Đã đóng gói lô [mã], sinh [N] mã SSCC." |
| `BUG-52` | [TXNS-78](https://nanhyeager.atlassian.net/browse/TXNS-78) | Low (Trivial) | `UC_LT_02` | MB-QL-LT01, MB-QL-LT06 | Hoàng Nam | 1 | Lô sản phẩm đóng gói từ 1 lô nguồn không hiển thị chữ "Gộp từ 1 lô" ở danh sách Lô sản phẩm |
| `BUG-53` | [TXNS-79](https://nanhyeager.atlassian.net/browse/TXNS-79) | Low (Trivial) | `UC_LT_02` | MB-QL-LT05 | Hoàng Nam | 1 | Tách lô thành công hiện hộp "Đã tách lô" + "cha → con 1, con 2" thay cho câu SRS "Đã tách lô [cha] thành [con 1], [con 2]." |
| `BUG-54` | [TXNS-80](https://nanhyeager.atlassian.net/browse/TXNS-80) | Low (Trivial) | `UC_LT_03` | MB-QL-LT09 | Hoàng Nam | 1 | Hộp thoại Thu hồi đợt tem thiếu câu cảnh báo "Tem đã thu hồi không thể khôi phục." và thông báo sau thu hồi thiếu số lượng tem (UC_LT_03 AF02) |
| `BUG-55` | [TXNS-81](https://nanhyeager.atlassian.net/browse/TXNS-81) | Medium (Minor) | `UC_LT_03` | MB-QL-CB02, MB-QL-LT01 | Hoàng Nam | 1 | Thu hồi một tem serial từ chi tiết cảnh báo không làm tăng số đếm thẻ "Đã thu hồi" ở màn Vòng đời tem (vẫn giữ 10) |
| `BUG-56` | [TXNS-82](https://nanhyeager.atlassian.net/browse/TXNS-82) | Medium (Minor) | `UC_NK_03` | MB-QT-06, MB-QL-NK02 | Nam Anh | 1 | Dòng "Sự kiện điều chỉnh" trên màn Audit log thiếu hoàn toàn giá trị cũ → mới và lý do điều chỉnh |

## 6. Phạm vi chưa thực thi (130 ca Not Executed) & Lý do

Nhóm tuân thủ nguyên tắc trung thực: không tự điền Pass/Fail cho các ca chưa chạy được hoặc chưa chạy tay.

### 6.1. 108 ca chạy tay (`tay`) – Tạm bỏ qua trong Vòng 1

Theo quyết định chốt ngày 2026-12-13, đợt Vòng 1 tập trung hoàn tất 100% bộ tự động (261 ca); 108 ca cần thao tác tay (camera thật quét QR, bản đồ Google Maps API key, GPS giả lập, mạng chập chờn/offline phức tạp, cỡ chữ hệ thống, thiết bị iOS/máy thật) được ghi nhận trạng thái `Not Executed` trên Cycle `TXNS-R1` để chuyển sang đợt chạy tay bổ sung:

| Khu | Tên khu vực | Owner | Số ca `tay` (Not Executed) |
|---|---|---|---:|
| `CK-XT` | Công khai và xác thực | Bá Bách | 24 |
| `NH` | Nông hộ | Đoàn Huy | 18 |
| `SX` | Quản lý – sản xuất | Đoàn Huy | 23 |
| `QL` | Quản lý – nhật ký, lô, tem | Hoàng Nam | 22 |
| `QT-NT` | Quản trị đơn vị và nền tảng | Nam Anh | 14 |
| `CHUNG` | Chung và phi chức năng | Nam Anh | 7 |
| **Tổng** | | | **108** |

### 6.2. 22 ca không chạy được (`khong-chay`)

Các ca phủ mục SRS đã được đội phát triển ghi trạng thái **"Bỏ"** (đã duyệt) trên mobile hoặc thuộc yêu cầu hạ tầng máy chủ / thiết bị không quan sát được từ app mobile trên emulator:

| Mã ca | UC | Lý do Not Executed |
|---|---|---|
| `TC-CHUNG-BAOMAT-11` | `CHUNG` | Yêu cầu về hạ tầng máy chủ, không quan sát được từ app mobile. Bản cô lập chạy trên máy cá nhân, không phải máy chủ triển khai thật. |
| `TC-CHUNG-TUONGTHICH-05` | `CHUNG` | NFR02 chỉ áp dụng cho web quản trị trên màn máy tính; app mobile không có màn 1280px hay bảng nhiều cột. Ngoài phạm vi kiểm thử app mobile. |
| `TC-CHUNG-TUONGTHICH-06` | `CHUNG` | NFR03 là bố cục web. Trên mobile menu trái được thay bằng thanh tab và lưới ô menu Thêm (đặc tả 05, MB-QT-01), không có thanh đầu trang như web. |
| `TC-MB-CK-01-13` | `UC_CK_01` | Đã duyệt bỏ trên mobile (doi-chieu-srs.md, trạng thái Bỏ). Gộp từ TC-MB-CK-01-13, TC-MB-CK-01-14. |
| `TC-MB-CK-02-01` | `UC_CK_02` | Cần thiết bị thật có camera và tem QR in thật; emulator không quét được tem in (HUONG-DAN-VIET: camera quét tem in thật). |
| `TC-MB-CK-02-07` | `UC_CK_02` | Cần thiết bị thật có camera và tem QR in thật; emulator không quét được tem in (HUONG-DAN-VIET: camera quét tem in thật). |
| `TC-MB-CK-04-09` | `UC_CK_03` | Đã duyệt bỏ trên mobile (doi-chieu-srs.md, trạng thái Bỏ, AF03 Quét tem khác: dùng nút quay lại). |
| `TC-MB-CK-04-22` | `UC_CK_02` | Cần máy thật, camera thật và bản build có App Links/Universal Links; Expo Go trên emulator không đăng ký intent filter tsng.hopphu.vn. |
| `TC-MB-NH-03-19` | `UC_NK_02` | Đã duyệt bỏ trên mobile (doi-chieu-srs.md, Bỏ: Phía máy chủ, không có màn mobile). |
| `TC-MB-NH-03-20` | `UC_NK_02` | Phải làm hỏng kênh gửi tin phía máy chủ (thao tác phá hủy ngoài phạm vi app mobile); mobile không có màn cho trạng thái lịch nhắc. |
| `TC-MB-NT-01-10` | `UC_NT_05` | Đã duyệt bỏ trên mobile (doi-chieu-srs.md, UC_NT_05 AF04: Bỏ theo phạm vi đã duyệt). |
| `TC-MB-NT-04-11` | `UC_NT_06` | Đã duyệt bỏ trên mobile (doi-chieu-srs.md, trạng thái Bỏ). Gộp từ TC-MB-NT-04-11, TC-MB-NT-04-12, TC-MB-NT-04-13, TC-MB-NT-04-14. |
| `TC-MB-QL-TQ01-22` | `UC_CK_05` | Cần tiêm lỗi riêng một khối số liệu ở backend (failedSections); bản cô lập không có công cụ gây lỗi từng khối, tắt mạng làm lỗi cả màn. |
| `TC-MB-QT-06-23` | `UC_NT_07` | Đã duyệt bỏ trên mobile (doi-chieu-srs.md, UC_NT_07 MF02 Xuất Excel: Bỏ theo phạm vi; đặc tả MB-QT-06 ghi bỏ MF02 kèm EX03, EX04). |
| `TC-MB-QT-06-24` | `UC_NT_07` | Đã duyệt bỏ trên mobile (doi-chieu-srs.md, UC_NT_07 MF02 Xuất Excel: Bỏ theo phạm vi; đặc tả MB-QT-06 ghi bỏ MF02 kèm EX03, EX04). |
| `TC-MB-QT-06-25` | `UC_NT_07` | Đã duyệt bỏ trên mobile (doi-chieu-srs.md, UC_NT_07 MF02 Xuất Excel: Bỏ theo phạm vi; đặc tả MB-QT-06 ghi bỏ MF02 kèm EX03, EX04). |
| `TC-MB-SX-07-11` | `UC_SX_02` | Cần làm hỏng việc ghi bảng audit log ở backend (khóa bảng hoặc dừng CSDL giữa chừng), là thao tác phá hủy ngoài phạm vi app; bản cô lập không có công cụ tiêm lỗi này. |
| `TC-MB-SX-10-07` | `UC_SX_03` | Đã duyệt bỏ trên mobile (doi-chieu-srs.md, trạng thái Bỏ). Gộp từ TC-MB-SX-10-07, TC-MB-SX-10-08, TC-MB-SX-10-09, TC-MB-SX-10-10. |
| `TC-MB-SX-13-04` | `UC_SX_04` | Đã duyệt bỏ trên mobile (doi-chieu-srs.md, trạng thái Bỏ). Gộp từ TC-MB-SX-13-04, TC-MB-SX-13-05, TC-MB-SX-13-06, TC-MB-SX-13-07, TC-MB-SX-14-05, TC-MB-SX-14-06, TC-MB-SX-14-07, TC-MB-SX-14-08, TC-MB-SX-14-09, TC-MB-SX-14-10, TC-MB-SX-14-11, TC-MB-SX-14-12, TC-MB-SX-14-13. |
| `TC-MB-XT-01-30` | `UC_NT_01` | Đã duyệt bỏ trên mobile (doi-chieu-srs.md, trạng thái Bỏ, AF05 Trang chủ từ Login: dùng nút quay lại). |
| `TC-MB-XT-05-03` | `UC_NT_01` | Bản cô lập chạy app bằng Expo Go ở chế độ dev nên liên kết luôn hiện; cần bản build phát hành riêng. |
| `TC-TP-BĐ-15` | `UC_SX_01` | Đã duyệt bỏ trên mobile (doi-chieu-srs.md, Bỏ, dùng cử chỉ chụm ngón thay nút "+" / "−"). |

## 7. Điểm mở cần chốt với đội phát triển & Lỗi tài liệu SUT

1. **Mã số thuế 10 vs 13 chữ số (`BUG-06`, [TXNS-32](https://nanhyeager.atlassian.net/browse/TXNS-32)):** Đặc tả mobile và backend chấp nhận 10 hoặc 13 chữ số (mã chi nhánh), trong khi SRS `UC_NT_04 BR02` chỉ cho 10 chữ số. Hiện giữ bug mức Low theo SRS tới khi hai đội chốt; nếu chấp nhận 13 số thì đóng bug.
2. **Định dạng ngày `dd/mm` vs `dd/MM/yyyy`:** Hộp xác nhận "Báo HTX kiểm tra" in `dd/MM/yyyy` (khớp `BR-C13`), trong khi mẫu câu `UC_NK_02 MF02` ghi `dd/mm`. Nhóm chưa tạo issue Bug, chờ đội phát triển xác nhận quy ước ưu tiên.
3. **Lỗi thống kê trong tài liệu `apps/mobile/docs/doi-chieu-srs.md` (commit `0f65843`):** Bảng Tóm tắt ghi khu SX có 3 mục "Chỉ xem" và 7 mục "Bỏ", nhưng bảng chi tiết thực tế có **2 "Chỉ xem"** (dòng 192, 196) và **8 "Bỏ"** (dòng 193 ghi trạng thái "Bỏ" dù ghi chú "Chỉ xem trên mobile"). Phát hiện tự động bởi `automation/trich_yeu_cau.py`.

## 8. Môi trường, Quy trình & Khả năng tái lập (Reproducibility)

- **Môi trường kiểm thử cô lập:** Dựng qua skill `.claude/skills/verify-agritrace/` (PostgreSQL, MinIO S3, backend Spring Boot cục bộ, hộp thư OTP giả lập, đồng hồ máy chủ cấu hình được qua `/dev/clock`), **không** đụng máy chủ demo chung.
- **Thiết bị & công cụ tự động hóa:** Android 11 emulator `Pixel_API_30` (320×640), Expo Go, **Maestro 2.13.0** (chọn sau bước prototype vì hỗ trợ gõ tiếng Việt có dấu qua `inputText`). Mỗi flow tự động mở đầu idempotent bằng `flows/_chung/dang-xuat-sach.yaml` và dọn dữ liệu dùng chung trong `onFlowComplete`.
- **Mọi bước đều có script đối chiếu (chạy lại thoát mã 0 = khớp 100%):**

| Bước | Script kiểm chứng / tái tạo | Kết quả xác nhận |
|---|---|---|
| Trích yêu cầu SRS | `python3 automation/trich_yeu_cau.py` | 25 UC, 78 màn, 65 câu hỏi mở, 0 lỗi |
| Thiết kế & phủ test case | `python3 automation/testcase.py` | 391 ca, 0 lỗi, 0 lỗ hổng coverage |
| Đối chiếu test case trên Zephyr | `python3 automation/zephyr_kiem.py` | 391 ca vòng 1 (+37 Deprecated), 0 chỗ lệch |
| Kiểm flow & kết quả chạy tự động | `python3 automation/chay_ca.py --kiem` | 261 flow, 190 Pass / 71 Fail / 22 Not Executed, 0 lỗi |
| Tạo & đối chiếu 56 Bug Jira + 252 tệp | `python3 automation/jira_bugs.py --kiem` | 56 Bug, 252 tệp đính kèm, 56 link Story, 0 chỗ lệch |
| Tạo & đối chiếu Cycle, Plan & 391 Execution | `python3 automation/zephyr_exec.py --kiem` | `TXNS-P1`, `TXNS-R1`, 391 execution, 71 link Bug, 0 chỗ lệch |
| Dựng & đối chiếu Bộ lọc & Dashboard | `python3 automation/jira_dash.py --kiem` | 4 filter, Dashboard 13 gadget, 0 chỗ lệch |
| Sinh báo cáo Markdown này | `python3 automation/bao_cao.py` | Sinh `BAO_CAO_KIEM_THU.md` trực tiếp từ dữ liệu nguồn |
