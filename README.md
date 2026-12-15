# Kiểm thử app mobile truyXuatNongSan (Vòng 1)

Bài tập nhóm môn Kiểm thử. Nhóm 4 người kiểm toàn bộ app mobile (`apps/mobile`, 78 màn) của hệ thống truy xuất nguồn gốc nông sản truyXuatNongSan. Mã nguồn app ghim ở commit `0f65843`, nhóm chỉ đọc chứ không sửa. SRS của đội phát triển là chuẩn để xét đúng sai.

## Kết quả

| Chỉ số | Giá trị |
|---|---|
| Test case vòng 1 | **391**, phủ 25/25 UC và 78/78 màn |
| Đã thực thi (tự động bằng Maestro) | **261/391**: 190 Pass, 71 Fail (đạt 72,8% số ca đã chạy) |
| Not Executed | **130**, gồm 22 ca không chạy được và 108 ca chạy tay tạm bỏ qua, ca nào cũng ghi lý do |
| Bug trên Jira | **56**: 5 High, 9 Medium, 42 Low |
| Đánh giá phát hành | **Chưa đạt (No-Go)** vì còn 5 bug High |

## Xem gì trước

- **Báo cáo đầy đủ:** [BAO_CAO_KIEM_THU.md](BAO_CAO_KIEM_THU.md). Bản tương tác là `BAO_CAO_KIEM_THU.html`: tải về rồi mở bằng trình duyệt.
- **Slide thuyết trình:** [presentation/BaoCao_KiemThu_truyXuatNongSan.pptx](presentation/BaoCao_KiemThu_truyXuatNongSan.pptx), 20 slide có Speaker Notes.
- **Jira và Zephyr Scale** (site `nanhyeager.atlassian.net`, project `TXNS`):
  - Dashboard thống kê: https://nanhyeager.atlassian.net/jira/dashboards/10034
  - Test Cycle `TXNS-R1` (391 execution) thuộc Test Plan `TXNS-P1`
  - Bug `TXNS-27..82` (tương ứng `BUG-01..56`), bộ lọc `10039..10042`

## Cấu trúc repo

| Thư mục | Nội dung |
|---|---|
| `requirements/` | Yêu cầu trích từ SRS: UC, màn hình, câu hỏi mở, yêu cầu chung |
| `testcases/` | Nguồn chuẩn của 391 test case (YAML theo 6 khu), `zephyr_import.csv` sinh ra từ đây |
| `flows/` | 261 flow Maestro cho các ca tự động, chia theo khu |
| `results/` | `vong1_execution.json` (kết quả từng ca) và `bugs.yaml` (56 bug kèm bước tái hiện và bằng chứng) |
| `automation/` | Script sinh và đẩy dữ liệu lên Jira/Zephyr, chạy ca, dựng dashboard, sinh báo cáo và slide |
| `presentation/` | Bộ slide, template (giấy phép MIT) và ảnh minh họa |

Ảnh chụp và log bằng chứng (`runs/`) nặng nên không đưa lên repo. Bug nào cũng đã đính kèm bằng chứng trên Jira (252 tệp).

## Kiểm lại toàn bộ bằng một lệnh

Đã chạy trên Python 3.13, cần các gói `pyyaml python-pptx lxml defusedxml pillow`.

```bash
python3 automation/kiem_tat_ca.py --offline   # khoảng 10 giây, không cần mạng
python3 automation/kiem_tat_ca.py             # đủ 10 mục, có gọi API Jira/Zephyr, mất vài phút
```

Lệnh này đối chiếu theo hai chiều, cùng lấy `testcases/` và `results/` làm nguồn chuẩn:

1. **Nguồn với Jira/Zephyr:** test case, 391 execution, 56 bug kèm tệp đính kèm, bộ lọc và dashboard trên site phải khớp nguồn.
2. **Nguồn với báo cáo:** sinh lại báo cáo Markdown, báo cáo HTML và chữ của 20 slide rồi so với tệp trong repo. Lệnh cũng đếm độc lập số Pass/Fail/Not Executed/Bug để so với con số các bộ sinh dùng.

Nếu có chỗ lệch, lệnh in dòng `LỆCH` và trả mã thoát 1. Các lệnh gọi API đọc token từ `~/jira_token.txt` và `~/zephyr_token.txt`. Không token nào nằm trong repo.

Sinh lại sản phẩm sau khi đổi nguồn:

```bash
python3 automation/bao_cao.py        # BAO_CAO_KIEM_THU.md
python3 automation/bao_cao_html.py   # BAO_CAO_KIEM_THU.html
python3 automation/sinh_slide.py     # bộ slide .pptx
```

## Thành viên

| Thành viên | Khu phụ trách |
|---|---|
| Bá Bách | Công khai & Xác thực (CK-XT) |
| Đoàn Huy | Nông hộ (NH), Quản lý sản xuất (SX) |
| Hoàng Nam | Nhật ký, Lô & Tem (QL) |
| Nam Anh | Quản trị & Nền tảng (QT-NT), Chung (CHUNG) |
