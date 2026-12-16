---
name: verify-agritrace
description: Dựng và lái bản AgriTrace (truy xuất nguồn gốc nông sản) thật, cô lập — Postgres/S3 riêng, backend jar, Vite, Chrome headless qua CDP — để chứng minh một tính năng web chạy đúng (khu công khai /, quản trị /quan-ly, nền tảng /nen-tang, nông hộ /nong-dan) kèm bằng chứng ảnh, chữ trang và dòng CSDL. Dùng khi cần kiểm chứng thay đổi trên app thật, không chỉ test.
---

# Kiểm chứng AgriTrace trên app thật

Hai bề mặt: **web** (Vite + React ở frontend, API Spring Boot sau proxy `/api`) và **app mobile** `apps/mobile` (Expo, chạy native trong Android emulator qua Expo Go, gọi cùng backend; xem mục [Mobile](#mobile)). Bề mặt phụ: REST API (`curl` vào `$API`, Swagger `$API/docs`).

Skill nằm trong repo kiểm thử `kiemthu-truyXuatNongSan` (WORK), còn mã nguồn được kiểm (SUT) là repo phát triển, chỉ đọc, mặc định `/Users/macos/Downloads/truyXuatNongsan`, đổi bằng `SUT_DIR`. Trạng thái run và bằng chứng ghi vào `runs/` của repo kiểm thử. `V up` dùng `infra/`, `scripts/dev-api.mjs`, `apps/frontend`, `apps/mobile` của SUT, và tạo `.env`, `.secrets/` trong SUT (đều gitignored ở đó) nếu chưa có. `V env` in `$SUT`.

Ba helper, chạy từ gốc repo kiểm thử, không cần thư viện thêm:

- `scripts/verify.mjs`: `up` | `doctor` | `env` | `psql "<sql>"` | `down` (backend + web, nền cho cả mobile)
- `scripts/browser.mjs`: lái tab Chrome của bản đang chạy (danh sách lệnh ở đầu tệp, hoặc chạy không đối số).
- `scripts/mobile.mjs`: `up` | `doctor` | lái app Android | `down`.

zsh không tách chữ trong biến, nên khai hàm thay vì `B="node ..."`:

```bash
V() { node .claude/skills/verify-agritrace/scripts/verify.mjs "$@"; }
B() { node .claude/skills/verify-agritrace/scripts/browser.mjs "$@"; }
M() { node .claude/skills/verify-agritrace/scripts/mobile.mjs "$@"; }
```

## Launch

Điều kiện máy: Docker đang chạy (macOS: `open -a Docker`), JDK ≥ 21 (helper tự tìm `JAVA_HOME`, `/opt/homebrew/opt/openjdk@{25,21,...}`, `/Library/Java/JavaVirtualMachines`; JDK 11 trên PATH là không đủ), Chrome hoặc Edge (`BROWSER_PATH` để chỉ định), `npm install` đã chạy.

```bash
V up
```

`up` làm, theo thứ tự:

1. Tạo `.env` từ `.env.example` nếu chưa có, chạy `scripts/gen-jwt-keys.mjs` (bỏ qua nếu đã có khóa). Đây là bước lần đầu chuẩn của repo.
2. Chọn cổng trống từ: Postgres 55432, S3 58333, API 54000, web 53000, CDP 59222 (không đụng 3000/4000/5432/8333 của `npm run dev`).
3. `docker compose -p agri-verify-<runId> -f infra/docker-compose.yml up -d --wait postgres s3` + `s3-init`: project riêng ⇒ volume riêng ⇒ CSDL trống, Flyway và seed `R__seed_dev*.sql` chạy từ đầu.
4. Backend qua `scripts/dev-api.mjs` (build jar nếu nguồn mới hơn jar, `java -jar`, profile `dev,api,worker`), biến shell đè `.env` cho cổng/URL CSDL/S3 và `DEVTOOLS_ENABLED=true`.
5. Vite `--port <web> --strictPort` trong `apps/frontend`, proxy `/api` tới cổng API của bản này.
6. Chrome headless `--remote-debugging-port=<cdp>`, hồ sơ trong thư mục run.

**Sẵn sàng** khi in `[verify] SẴN SÀNG. Web http://localhost:<web> ...`, tức là: `/api/actuator/health` 200, `/api/dev/accounts` có `admin@htx-demo.local` (seed đã nạp), Vite trả `/dang-nhap` và proxy `/api` được, CDP trả `/json/version`. Lần đầu build jar mất 1–2 phút; lần sau khoảng 30 giây. Lỗi thì `up` in đường dẫn log (`runs/<runId>/logs/{api,web,chrome}.log`).

Dữ liệu sau `up` chỉ có seed: hai đơn vị, các tài khoản (bảng dưới), vùng trồng, danh mục, nhật ký và sản phẩm mẫu; **không có lô, tem, lượt quét**. Tính năng cần những thứ đó thì chạy thêm (khoảng 30 giây, dùng API thật, ghim rồi trả đồng hồ demo):

```bash
node "$SUT/scripts/demo-data.mjs" "$(V env | sed -n 's/^export API=//p')"
```

Tài khoản seed (mật khẩu = `SEED_ADMIN_PASSWORD` trong `.env`, mặc định `Admin@123`):

| Email | Vai trò | Khu |
|---|---|---|
| `admin@htx-demo.local` | TENANT_ADMIN, HTX Thí điểm | `/quan-ly` |
| `kythuat@htx-demo.local` / `donggoi@htx-demo.local` / `chixem@htx-demo.local` | TECHNICIAN / PACKER / VIEWER | `/quan-ly` |
| `platform@agri.local` | PLATFORM_ADMIN | `/nen-tang` |
| `nongho@htx-demo.local` | FARMER (không mật khẩu, OTP qua SĐT `0912345678`) | `/nong-dan` |
| `admin@htx-b.local` | TENANT_ADMIN, HTX B (kiểm cách ly đơn vị) | `/quan-ly` |

Chỉ chạy **một** bản mỗi checkout: `current.json` trỏ một run, `up` từ chối khi bản cũ chưa `down`. Bản này không đụng `npm run dev` của người dùng (cổng, project compose, volume đều khác), nhưng dùng chung `.env`, `.secrets/` và jar ở `apps/backend/app/target`.

## Doctor

```bash
V doctor     # exit 0 = đáng lái
```

Chỉ đọc. Kiểm: nhóm tiến trình api/web/chrome còn sống; cổng api/web/cdp do **đúng tiến trình bản này** nghe (lsof + pgid, không phải tiến trình lạ chiếm cổng); container postgres/s3 của project đang chạy; health UP; seed có; Vite phục vụ trang và proxy; CDP trả lời; `HEAD` trùng commit lúc dựng. Có thay đổi chưa commit trong `apps/`/`packages/` thì in `NOTE`: frontend tự nạp lại, còn backend phải `down` rồi `up` (jar dựng lúc `up`). Chạy doctor trước tiên mỗi khi có gì lạ.

## Drive

Lái bằng `B` như người dùng: gõ vào ô theo **nhãn**, bấm theo **vai trò + tên hiển thị**. Mỗi lệnh gắn vào cùng tab nên cookie/trang giữ giữa các lệnh.

| Lệnh | Việc |
|---|---|
| `B goto /dang-nhap` | mở đường dẫn (tương đối với web của bản này) hoặc URL đầy đủ, đợi mạng yên |
| `B click --role button --name "Vào bảng điều khiển"` | bấm chuột thật vào giữa phần tử; `--prefix` khi tên có phần động; role: `button`, `link`, `tab`, `menuitem`, `checkbox`, `option`... |
| `B fill --label "Tài khoản" --value admin@htx-demo.local` | bấm vào ô, chọn hết, gõ chữ (React nhận sự kiện thật); tìm theo `<label>` bọc ô, rồi `aria-label`, rồi `placeholder` |
| `B select --label "Trạng thái" --option "Được phép sử dụng"` | ô `<select>` gốc |
| `B upload --file "$SUT/scripts/demo-assets/gieo-trong.jpg" [--index 0]` | chọn tệp cho `input[type=file]` ẩn |
| `B wait-text "..."` / `B wait-url /quan-ly` | đợi kết quả (mặc định 15s, `--timeout ms`) |
| `B text [--path x.txt]` / `B screenshot --path x.png [--full]` | đọc chữ trang / chụp ảnh |
| `B eval "fetch('/api/session').then(r=>r.json())"` | đọc trạng thái phiên từ trong trang (chỉ đọc) |
| `B viewport --width 390 --height 844` | đổi khổ (điện thoại < 640, máy tính bảng 640–1023) |
| `B dev-login --email <email>` | **lối tắt tiền điều kiện** (`/api/dev/login`): dùng để vào sẵn một khu, không bao giờ làm bằng chứng cho đăng nhập |
| `B logout-all` | xóa mọi cookie |

Không chắc tên nút/nhãn thì `B text` trước rồi chép nguyên văn. Mọi tên trong app là tiếng Việt có dấu; gõ đúng dấu.

Tác dụng phụ đọc bằng `V psql "<sql>"` (tài khoản chủ `agri`, **bỏ qua RLS**, chỉ để quan sát, không ghi). API trực tiếp: `eval "$(V env)"` rồi `curl -s $API/...` (cần cookie thì lái qua trình duyệt).

Công thức từng tính năng: [features/README.md](features/README.md). Bản đồ liệt kê nhiều lối vào thì chứng minh đủ các lối, không chỉ lối tiện nhất.

## Evidence

Mọi thứ nằm ở `runs/<runId>/evidence/` (gitignored trong repo kiểm thử, `V env` in `$EVIDENCE`). `--path` tương đối của `B` tự ghi vào đây; đặt theo tính năng: `dang-nhap/03-sau-dang-nhap.png`. `actions.log` tự ghi từng lệnh `B` (mật khẩu bị che), là bản ghi hành động.

Chuẩn chứng minh:

- Đi đúng đường người dùng: form, nút, URL tem. `dev-login` và `psql` chỉ để dựng tiền điều kiện và quan sát, không thay cho bước cần chứng minh.
- Ghi cả hành động và trạng thái sau đó (chữ trang hoặc ảnh **sau** mỗi bước quan trọng), không chỉ màn cuối.
- Kiểm tác dụng phụ cạnh phần nhìn thấy: dòng CSDL (`material`, `farmer`, `fake_report`, `scan_log`, `refresh_token`...) và `audit_log` (`action` dạng `vat_tu.tao`). Lưu kết quả `psql` vào evidence: `V psql "..." > "$EVIDENCE/<tinh-nang>/db.txt"`.
- Lỗi phải hiện đúng thông điệp SRS (ví dụ "Tài khoản hoặc mật khẩu không đúng."), ghi lại nguyên văn.
- Không giả lập gì: app dùng Postgres/S3 thật trong container; thư (OTP, đặt lại mật khẩu) đi vào hộp thư dev `/api/dev/inbox` vì đó là ranh giới sản phẩm đã có sẵn cho môi trường dev.
- Báo cáo nêu runId, commit (`doctor` in), lối vào đã dùng, và lối nào chưa chứng minh được kèm lý do.

## Cleanup

```bash
V down
```

Gửi SIGTERM (rồi SIGKILL) cho đúng **nhóm tiến trình** mà `up` đã ghi trong `state.json` (backend + JVM con, Vite, Chrome), `docker compose -p agri-verify-<runId> down -v` (xóa container và volume của bản này), xóa hồ sơ Chrome. **Giữ** `evidence/`, `logs/`, `state.json`. Không bao giờ giết theo tên tiến trình, không đụng project compose `agri` của `npm run dev`. Chạy `down` cả sau một lần `up` hỏng giữa chừng: nó dọn phần đã kịp dựng.

Dọn bằng chứng cũ là việc tay của người dùng: `rm -rf runs/<runId>`.

## Mobile

App `apps/mobile` chạy **native** trong Android emulator qua Expo Go (Metro phục vụ bundle), gọi API của bản `V up`. Không dùng bản web của Expo: backend không bật CORS nên chạy khác origin sẽ hỏng, và bản web đi nhánh `Platform.OS === 'web'` khác app thật. iOS chưa có công thức (máy hiện tại không có runtime simulator).

Điều kiện máy: Android SDK có `emulator` (helper tìm `ANDROID_HOME`, `ANDROID_SDK_ROOT`, `/opt/homebrew/share/android-commandlinetools`, `~/Library/Android/sdk`), ít nhất một AVD (`emulator -list-avds`; chọn bằng `VERIFY_AVD=<tên>`, mặc định cái đầu), `adb`, mạng để tải Expo Go lần đầu, và `(cd apps/mobile && npm ci)` (app mobile không nằm trong workspaces nên `npm install` ở gốc không cài nó). Cần khoảng 1.5GB trống: cache Expo Go ở `~/.expo`, `apps/mobile/node_modules` khoảng 600MB.

**Launch** (sau `V up`):

```bash
M up
```

Boot AVD bằng `-read-only -no-snapshot-save -no-window` (đặt `CUA_SO=1` trước `M up` để hiện cửa sổ khi trình diễn) trên cổng console trống từ 5584 (serial `emulator-<cổng>`), nên AVD không bị ghi và mỗi run là máy sạch. Sau đó `adb reverse` cổng API và Metro (app gọi `http://localhost:<api>` như ở máy chủ), rồi `expo start --android --localhost --port <metro>` với `CI=1`, `EXPO_PUBLIC_API_URL`, `EXPO_PUBLIC_DEVTOOLS=true`. Expo CLI tự cài Expo Go (máy read-only nên mỗi run cài lại, từ cache) và mở dự án. **Sẵn sàng** khi in `[mobile] SẴN SÀNG`, tức là app đã vẽ màn đầu ("Đăng nhập" hoặc "Truy xuất nông sản"), không chỉ là Metro trả lời. Lần đầu khoảng 3–5 phút, lần sau khoảng 1–2 phút. Log ở `logs/emulator.log`, `logs/metro.log`.

**Doctor**: `M doctor` kiểm emulator và Metro của bản này còn sống, `adb` thấy serial, `adb reverse` có cả hai cổng, Metro `/status` chạy, backend UP, Expo Go ở tiền cảnh.

**Drive** (lái bằng adb, đọc cây giao diện bằng `uiautomator dump`):

| Lệnh | Việc |
|---|---|
| `M text [--path x.txt]` | liệt kê phần tử đang hiện: `[lớp] chữ \| desc="nhãn trợ năng"`. Chạy trước để lấy tên. |
| `M tap --desc "Vào bảng điều khiển"` / `M tap --text "Đăng xuất"` | chạm vào giữa phần tử; chưa thấy thì ẩn bàn phím, cuộn xuống rồi lên để dò. `--desc` cũng khớp chữ hiển thị. `--prefix` khi tên có phần động. |
| `M fill --desc "Tài khoản" --value admin@htx-demo.local` | chạm ô `EditText` có nhãn đó, xóa chữ cũ, gõ, ẩn bàn phím. **Chỉ ASCII.** |
| `M wait-text "Tổng quan" [--timeout ms]` | đợi chữ xuất hiện (mặc định 20s) |
| `M screenshot --path x.png` | chụp màn |
| `M back` / `M scroll [--up]` / `M reload` | nút Back, vuốt, mở lại dự án trong Expo Go |

Bằng chứng mobile nằm ở `evidence/mobile/` (lệnh `M` tự ghi `evidence/mobile/actions.log`). Kiểm tác dụng phụ vẫn bằng `V psql`: request từ app native có `user_agent` là `okhttp/...`, dùng nó để chứng minh dòng CSDL do app mobile tạo, không phải do web.

**Cleanup**: `M down` (dừng nhóm tiến trình Metro, `adb -s <serial> emu kill` đúng emulator của bản này), rồi `V down`. Thứ tự này để Metro không còn gọi backend đã tắt. Bằng chứng giữ nguyên.

## Gotchas chung

- `./mvnw spring-boot:run` hỏng khi đường dẫn có chữ Unicode; helper luôn đi `dev-api.mjs` → `java -jar`.
- Đổi code backend sau `up` không có hiệu lực tới khi `down` + `up` (jar build lại khi nguồn mới hơn).
- Ô nhập dưới 640px tự lên 16px; tên nút có thể đổi theo khổ (menu thu gọn "Mở menu").
- Lệnh `B click --name X` không có `--prefix` vẫn rơi về khớp "chứa X" nếu không có tên trùng khít: `--name "Lưu"` có thể bấm "Lưu nông hộ". Dùng tên đầy đủ.
- Đồng hồ demo: `demo-data.mjs` ghim rồi trả về giờ thật; tự ghim thì `PUT $API/dev/clock {"today":"YYYY-MM-DD"}` và trả bằng `{"today":null}` trước khi kết thúc.
- Truy vấn qua `agri_app` không có ngữ cảnh đơn vị trả 0 dòng; `V psql` dùng `agri` nên thấy mọi đơn vị, nhớ lọc `tenant_id`.
