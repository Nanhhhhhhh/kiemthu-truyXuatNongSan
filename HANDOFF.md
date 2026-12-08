# HANDOFF: kiemthu-truyXuatNongSan

Đọc hết tệp này trước khi làm tiếp. Cập nhật: 2026-12-09 (cuối phiên 2).

## Bắt đầu phiên mới: làm tiếp bước 5 (mở rộng sau lát dọc)

**Trạng thái (2026-12-08, phiên 2):** lát dọc bước 5 **xong và ổn định**, đã commit trên nhánh `buoc-1-4`.
- Runner `automation/chay_ca.py`: kiểm flow (mỗi `assertVisible` phải lấy nguyên văn từ `mong_doi`/`du_lieu`), chạy Maestro tuần tự, đo giây, ghi `results/vong1_execution.json`. `--kiem` kiểm cả kết quả: Fail phải được phân loại và trỏ tới một bug nháp trong `results/bugs.yaml`.
- 5 flow ở `flows/ck-xt/`, flow con `flows/_chung/dang-xuat-sach.yaml`. Run `20261208-133745`: 4 Pass (CK-01-05, CK-01-06, CK-03-06, XT-01-04) xanh 3/3 lần; CK-01-01 **Fail** 4/4 lần → **BUG-01** (High): mở app khi chưa đăng nhập vào màn Đăng nhập, khách không có lối về Trang chủ.
- Kiểm nhanh: `python3 automation/chay_ca.py --kiem` phải ra 0 flow sai, 0 lỗi kết quả.
- Emulator và backend đã tắt. Bằng chứng ở `runs/20261208-133745/evidence/ca/<mã>/lan<N>/` (gitignored; bước 6 tải lên Jira).

**Việc tiếp theo:** viết flow cho các ca `tu-dong` còn lại theo khu (subagent viết song song, mỗi agent một thư mục `flows/<khu>/`), rồi **chạy tuần tự** bằng `chay_ca.py --khu <KHU> --lap 2`, phân loại từng Fail theo ảnh lúc hỏng. Sau đó các ca `tay` (adb khi được) và Not Executed kèm lý do.

**CK-XT XONG (2026-12-09 01:02):** 66/66 ca `tu-dong` có kết quả: **49 Pass, 17 Fail**, `--kiem` 0 lỗi. 16 bug nháp BUG-01..16 trong `results/bugs.yaml` (BUG-01 High, BUG-14 High "Tem chính hãng" hiện khi chưa kiểm chữ ký, BUG-07 Medium, còn lại Low). Môi trường run `20261208-135311` vẫn chạy (demo-data đã nạp lúc 23:39; thiếu 1 báo cáo tem giả kèm ảnh vì chạm giới hạn, khu QL có thể bị ảnh hưởng).
- Đã kiểm lại theo ảnh và bảng đối chiếu: BUG-01..06, BUG-09..16. BUG-07, BUG-08 (đặt lại mật khẩu khi đang đăng nhập; liên kết mời sai) chưa được người thứ hai xem ảnh.
- Cần nhóm chốt: BUG-06 (MST 13 số, đội phát triển ghi "nhận 10 hoặc 13 số").

**Việc tiếp theo:** khu khác theo cùng cách (một subagent một khu, chạy tuần tự trên emulator): NH 14 ca tự động, SX 42, QL 77, QT-NT 48, CHUNG 14. Sau đó ca `tay` (adb khi được) và Not Executed kèm lý do; rồi bước 6.

**Runner (`automation/chay_ca.py`) hiện có:** gộp đợt một lần gọi Maestro; tự chạy lại ca đỏ một lần, trừ flow có dòng `# chay-lai: khong` (ca tiêu hạn mức, đánh dấu rộng tay); `--ghi` để phân loại/Blocked; đọc lại tệp kết quả trước khi ghi; truyền `-e API=`. Flow con chung: `mo.yaml`, `dang-xuat-sach.yaml`, `khoi-dong.yaml`, `dang-nhap-nhanh.yaml`, `dien-dang-ky.yaml`, `nhan-otp.yaml`, `api.js` (dựng tiền điều kiện qua API: URL tem, liên kết đặt lại/kích hoạt, OTP, tạm ngừng HTX B).

**Bài học từ CK-XT:**
- Maestro gõ từng ký tự, kể cả `pasteText`: màn kích hoạt/đặt lại mật khẩu đọc token ngay khi ô có "?token=" + 1 ký tự nên token cụt. Dán thật qua Android: hộp thư giả lập → chạm giữ thân thư → Select all → Copy; ô đích → chạm giữ → Paste.
- Chạm lại vào ô đặt con trỏ giữa chuỗi; chạm mép phải trong ô để con trỏ về cuối. Bàn phím số che nút ở 320×640: `hideKeyboard` trước khi kiểm nút.
- `assertVisible` khớp cả chuỗi (regex): câu có đuôi động dùng `"tiền tố.*"`.
- Khóa OTP: 15 phút tính từ lượt gửi thứ 3 (không trượt); sai 5 lần khóa cả xác nhận lẫn gửi. Hộp thư giả lập còn OTP cũ của số khác: chọn đúng tin theo mã mới.
- Đặt lại mật khẩu trong 60 giây cooldown bị bỏ im lặng. Báo tem giả: giới hạn 5/giờ theo `ip_hash`, demo-data dùng chung IP với emulator.
- Quyền camera Expo Go cấp theo dự án: sau mỗi `M up` bấm "Cho phép dùng camera" → ALLOW một lần.
- Hồ sơ hành trình có khi mở ra đã cuộn giữa trang (chưa rõ vì sao): cuộn lên "Số lô" trước khi kiểm. Nhật ký dài cần timeout 60–120 giây.
- Đợt tem theo lô sau kích hoạt ở trạng thái ACTIVATED.
- Thời gian máy CK-XT: khoảng 21 phút (phiên đầu) + 64 phút (phiên nối, gồm chờ cooldown OTP). Ca 5–105 giây; OTP chậm nhất.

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
   - **Rút gọn** (người dùng yêu cầu khoảng 1/3): 6 subagent viết ban đầu 1043 ca. `automation/rut_gon.py` (chạy một lần) rút về 391:
     - gộp 23 ca chỉ phủ mục "Bỏ" thành một ca mỗi UC;
     - set cover tham lam: giữ ít ca nhất mà vẫn phủ mọi đích, cộng mỗi nhóm ca chung và ở mỗi khu ít nhất một ca Security/Permission/Network;
     - 656 ca bị loại nằm ở `testcases/_du-phong/`, dùng lại được, không đẩy Zephyr. Dưới khoảng 390 ca thì phải bỏ phủ mục SRS, nên không rút thêm.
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
     - ca không còn trong vòng 1 **không xóa** mà chuyển vào thư mục "Dự phòng (ngoài vòng 1)", trạng thái Deprecated (hiện 37 ca, do đẩy trước khi rút gọn). Muốn xóa hẳn thì người dùng xóa trên giao diện.
   - **Kiểm:** `python3 automation/zephyr_kiem.py` → `428 ca (37 dự phòng Deprecated), YAML vòng 1 391 ca, 0 chỗ lệch`, đối chiếu từng ca: tên, owner, priority, trạng thái, ước lượng, nhãn, thư mục, số bước, link.
   - **estimatedTime là quy ước của nhóm, không phải số đo:** tay High 10 phút, Normal 6, Low 4; tu-dong 3; khong-chay 0 (`UOC_LUONG_PHUT` trong `zephyr_import.py`).
   - **Bài học:**
     - Nhãn Zephyr là giá trị dùng chung của project: hai luồng cùng tạo một nhãn mới thì luồng sau nhận 409 "Option Value with the given name already exists". Script tạo tuần tự trước một ca cho mỗi nhãn mới.
     - Dùng `html.escape(quote=False)`, không thì dấu ngoặc kép lưu thành `&quot;`.
   - Client chung `automation/atl.py` (Jira Basic bằng `email` trong config + `~/jira_token.txt`; Zephyr Bearer `~/zephyr_token.txt`).
5. **Chạy** (đang làm): CK-XT xong 66/66 (xem đầu tệp). Còn: NH, SX, QL, QT-NT, CHUNG; ca tay; Not Executed.
6. **Cycle + execution + bug:** theo `references/workflow.md` của skill; mỗi Fail link bug; bug có bằng chứng, Severity = Priority.
7. **Dashboard + báo cáo.**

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
