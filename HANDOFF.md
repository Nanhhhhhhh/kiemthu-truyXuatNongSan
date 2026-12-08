# HANDOFF: kiemthu-truyXuatNongSan

Đọc hết tệp này trước khi làm tiếp. Cập nhật: 2026-12-08.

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
5. **Công cụ tự động hóa:** ứng viên chính **Maestro** (flow YAML, đọc như kịch bản tay, có screenshot/video/JUnit, flow con dùng chung). Chưa cài. Việc đầu tiên: prototype một flow (đăng nhập + một màn có chữ tiếng Việt có dấu) bằng Maestro, so với `mobile.mjs`, rồi chốt. Rủi ro cần đo: Maestro gõ tiếng Việt có dấu trên Android (chưa biết). Appium là phương án dự phòng (nặng hơn). Luật "không thêm thư viện" của SUT không áp dụng cho repo này.
6. **Jira:** site `https://nanhyeager.atlassian.net` (cloudId `6b1a2110-2942-4230-9f77-fb4b86f33caf`). Tạo project **company-managed (classic) software**, key `TXNS`, tên "kiemthu-truyXuatNongSan". Không dùng `SCRUM` (team-managed, script và gadget Zephyr chưa thử trên loại này). Bật Zephyr cho project phải làm **tay trên giao diện** (Space settings → Apps → Zephyr), cần người dùng.
7. **Story:** một Story cho mỗi UC của SRS (25 UC: `UC_CK_01..05`, `UC_LT_01..04`, `UC_NK_01..04`, `UC_NT_01..07`, `UC_SX_01..05`). Mã màn mobile `MB-xx-nn` nằm trong tên test case. Thêm Story cho nhóm ca phi chức năng nếu cần truy vết.
8. **Thành viên và owner** (accountId trong `automation/config.json`): chia theo 5 tệp đặc tả `apps/mobile/docs/dac-ta-man-hinh/`: Bá Bách = công khai + xác thực; Đoàn Huy = nông hộ + quản lý sản xuất; Hoàng Nam = nhật ký, lô, tem; Nam Anh = quản trị + nền tảng. Cân lại theo số test case thực tế. accountId của Nam Anh còn TODO (lấy bằng `atlassianUserInfo`).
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

1. **Prototype công cụ:** cài Maestro, viết flow đăng nhập + một ca nhập tiếng Việt, chạy trên emulator của `M up`. Chốt Maestro hay `mobile.mjs`. Kiểm tra: flow chạy xanh 2 lần liên tiếp, có screenshot.
2. **Trích yêu cầu:** sinh `requirements/` (UC → luồng → màn → thông báo lỗi) từ `doi-chieu-srs.md` + đặc tả màn bằng script (không chép tay). Kiểm tra: 25 UC, mọi dòng của `doi-chieu-srs.md` đều có chỗ.
3. **Thiết kế test case:** nguồn chuẩn là tệp dữ liệu có cấu trúc (YAML/CSV) trong `testcases/`, mỗi khu một tệp; script sinh CSV import Zephyr (Owner = accountId). Kiểm tra: mọi UC có ca, mọi ca có coverage.
4. **Jira + Zephyr:** tạo project `TXNS`, 25 Story; người dùng bật Zephyr; import, approve, đặt estimate.
5. **Chạy:** flow tự động cho mọi ca chạy được trên emulator; đo thời gian; bằng chứng ở `evidence/`; kết quả `*_execution.json`.
6. **Cycle + execution + bug:** theo `references/workflow.md` của skill; mỗi Fail link bug; bug có bằng chứng, Severity = Priority.
7. **Dashboard + báo cáo.**

## Lệnh nhanh

```bash
cd /Users/macos/Projects/kiemthu-truyXuatNongSan
V() { node .claude/skills/verify-agritrace/scripts/verify.mjs "$@"; }
M() { node .claude/skills/verify-agritrace/scripts/mobile.mjs "$@"; }
V up && M up      # dựng backend + app Android
M down && V down  # dọn, giữ bằng chứng ở runs/<runId>/evidence
```
