# Hướng dẫn chèn ảnh chụp Jira và Zephyr Scale

Đặt 3 ảnh chụp màn hình vào thư mục này đúng theo tên tệp dưới đây, sau đó chạy lại:

```bash
python3 automation/sinh_slide.py
python3 automation/bao_cao_html.py
```

Hai script sẽ tự động phát hiện ảnh (`.png` hoặc `.jpg`) và thay thế các khung trống trên slide 16, 17, 18 cùng mục ảnh Jira trong `BAO_CAO_KIEM_THU.html`.

| Tên tệp | Trang cần chụp | Tỷ lệ gợi ý | Chi tiết nên lấy trong khung hình |
|---|---|---|---|
| `01_dashboard.png` | `https://nanhyeager.atlassian.net/jira/dashboards/10034` | Ngang 16:9 hoặc 16:10 | Cột trái 67% (Bảng điểm `TXNS-R1`, Bug High, Kết quả 6 Component) và cột phải 33% (Tiến độ, Pie Bug). |
| `02_zephyr_cycle.png` | `https://nanhyeager.atlassian.net/projects/TXNS?selectedItem=com.atlassian.plugins.atlassian-connect-plugin:com.kanoah.test-manager__main-project-page#!/testCycle/TXNS-R1` | Ngang 16:9 hoặc 16:10 | Tổng quan Cycle `TXNS-R1` (190 Pass, 71 Fail, 130 Not Executed) và danh sách execution có cột liên kết Bug. |
| `03_jira_bug.png` | `https://nanhyeager.atlassian.net/browse/TXNS-27` (hoặc `TXNS-43`) | Ngang 16:9 hoặc 16:10 | Tiêu đề `[BUG-01]`, Priority `High`, Component, Labels, mục `Relates` tới Story `TXNS-1` và ảnh đính kèm. |
