# Bản đồ kiểm chứng AgriTrace

Nguồn duy trì để kiểm chứng hành vi người dùng thấy được của AgriTrace. Đọc mục này trước khi lái app, rồi dùng tệp tính năng tương ứng làm công thức. Nghiệp vụ chuẩn: `docs/srs/srs.md` (mã `UC_*` ghi trong từng tệp).

## Tiền điều kiện nền

- Bản cô lập dựng bằng `V up` và `V doctor` trả exit 0 (xem `../SKILL.md`). Không lái bản nào không do lần kiểm chứng này dựng (kể cả `npm run dev` ở :3000).
- Khai `V()`, `B()` và `M()` như trong `../SKILL.md`. Tính năng mobile cần thêm `M up`.
- Dữ liệu nền là seed. Tính năng cần lô/tem/lượt quét thì chạy `demo-data.mjs` trước, ghi rõ ở `Preconditions`.
- Bắt đầu mỗi công thức bằng `B logout-all` rồi vào khu cần thiết, để không mang phiên của công thức trước.

## Quy ước lái

- Nhãn và tên nút chép nguyên văn tiếng Việt có dấu, giữ nguyên ngoặc kép.
- Ưu tiên `--label` (nhãn ô) và `--role` + `--name`; không dùng tọa độ hay class CSS.
- `B dev-login` chỉ để vào sẵn một khu; tính năng đăng nhập thì phải đi form thật.
- Dữ liệu tạo trong lúc kiểm chứng đặt tên có chữ "Kiểm chứng" để dễ nhận; `V down` xóa cả CSDL nên không cần dọn từng dòng.

## Bằng chứng và báo bỏ qua

- Ghi hành động và trạng thái sau đó: `B text --path <tinh-nang>/<buoc>.txt` và/hoặc `B screenshot --path <tinh-nang>/<buoc>.png`.
- Thao tác ghi phải có góc nhìn thứ hai chỉ đọc: dòng CSDL qua `V psql` (lưu vào `$EVIDENCE/<tinh-nang>/db.txt`) hoặc mở lại màn danh sách.
- Ghi kèm mã tính năng con và lối vào đã dùng.
- Lối vào không đi được: báo lệnh đã thử và tiền điều kiện thiếu. Không báo một lối vào là đã kiểm chứng qua lối khác.

## Hợp đồng mỗi tệp tính năng

Mỗi tệp mở đầu bằng H1 và một đoạn mô tả hành vi. Sau đó đúng bốn H2 theo thứ tự:

1. `Sub-features`: mã ngắn, mỗi dòng một hành vi.
2. `How to get to it (user POV)`: mọi lối vào của người dùng.
3. `Driving it with verify-agritrace`: bắt đầu bằng `Preconditions:`, rồi các gạch đầu dòng có nhãn, mỗi dòng ghép hành động người dùng với lệnh chính xác và kết quả quan sát được.
4. `Gotchas`: bẫy làm hỏng hoặc phí một lần kiểm chứng.

Giữ chi tiết cài đặt ra ngoài; chỉ ghi đường người dùng, handle ổn định, trạng thái cần có, lệnh và bằng chứng.

## Tính năng

Trạng thái "đã chạy" là lần chạy thật gần nhất của công thức (run `20261208-064642`, commit `0f65843`).

- [Đăng nhập cán bộ HTX](./dang-nhap.md): form mật khẩu, sai mật khẩu, đăng xuất. Đã chạy đủ.
- [Danh mục vật tư](./vat-tu.md): thêm thuốc BVTV riêng của HTX. Đã chạy `vat-tu-them`.
- [Nông hộ](./nong-ho.md): thêm nông hộ kèm CCCD và phiếu đồng ý. Đã chạy `nong-ho-them`.
- [Tra cứu nguồn gốc](./tra-cuu.md): mở tem qua URL QR, nhập mã tay, mã sai định dạng. Đã chạy cả ba.
- [Báo tem nghi giả](./bao-tem-gia.md): gửi báo cáo công khai. Đã chạy `bao-tem-gui`.

Mobile (app Android native, lái bằng `M`, run `20261208-070307`):

- [Mobile: đăng nhập cán bộ HTX](./mobile-dang-nhap.md): sai mật khẩu, đăng nhập, đăng xuất. Đã chạy đủ.
- [Mobile: tra cứu nguồn gốc](./mobile-tra-cuu.md): nhập mã đúng và sai định dạng. Đã chạy cả hai.

Chưa có trong bản đồ (thêm khi cần): nhật ký canh tác và duyệt, lô thu hoạch và **chặn cách ly** (`/quan-ly/lo-thu-hoach`, dùng đồng hồ demo), đóng gói, tem QR, khu nền tảng `/nen-tang`, khu nông hộ `/nong-dan` (đăng nhập OTP qua `/api/dev/inbox`); trên mobile: khu nông hộ, tab Quét, quét QR bằng camera, iOS.
