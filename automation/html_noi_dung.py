#!/usr/bin/env python3
"""Nội dung giải thích chuyên sâu cho báo cáo HTML (quy trình, quyết định, kỹ thuật, Q&A bảo vệ).

Mọi số liệu động được giữ ở `bao_cao_html.py`; mô-đun này chứa các cấu trúc giải thích
chi tiết về "làm như nào", "tại sao chọn", "bẫy thực tế", và "câu hỏi bảo vệ".
"""
from __future__ import annotations

PIPELINE_STEPS: list[dict[str, object]] = [
    {
        "step": "01",
        "title": "Prototype công cụ tự động hóa",
        "cmd": "prototype/maestro/run.sh",
        "gate": "runs/20261208-090834: 2/2 lần xanh",
        "why": "Chứng minh công cụ chạy ổn định trên app thật trước khi viết hàng trăm flow.",
        "how": [
            "Chạy thử đăng nhập thật, nhập chuỗi tiếng Việt có dấu ('Hợp tác xã Nông nghiệp Đồng Tháp', 'Nguyễn Thị Hằng') trên Android 11 Pixel_API_30.",
            "Kiểm chứng lại nội dung trong ô nhập bằng uiautomator dump để xác nhận không mất dấu.",
            "Loại mobile.mjs cho việc chạy test vì adb input text từ chối ký tự ngoài ASCII; giữ mobile.mjs cho việc dựng/tắt emulator (M up/down).",
        ],
        "artifacts": ["prototype/maestro/dang-nhap.yaml", "prototype/maestro/tieng-viet.yaml", "runs/20261208-090834/evidence/"],
    },
    {
        "step": "02",
        "title": "Trích xuất yêu cầu từ SUT đóng băng",
        "cmd": "python3 automation/trich_yeu_cau.py",
        "gate": "25 UC, 78 màn, 65 câu hỏi mở, 0 lỗi",
        "why": "Tạo nguồn yêu cầu có cấu trúc (YAML) kèm địa chỉ tệp:dòng để đối chiếu tự động và chống bỏ sót.",
        "how": [
            "Đọc trực tiếp commit ghim 0f65843 bằng git show 0f65843:... nên không bị lệch nếu nhánh SUT thay đổi.",
            "Tách 25 tệp UC trong requirements/uc/, bảng 78 màn hình (man-hinh.yaml), 65 câu hỏi mở (cau-hoi-mo.yaml) và 23 mục chung.",
            "Phát hiện tự động 25 mục SRS chưa có dòng đối chiếu trong tài liệu mobile và 1 lỗi cộng sai ngay trong bảng tóm tắt doi-chieu-srs.md (khu SX).",
        ],
        "artifacts": ["requirements/README.md", "requirements/uc/UC_*.yaml", "requirements/man-hinh.yaml", "requirements/cau-hoi-mo.yaml"],
    },
    {
        "step": "03",
        "title": "Thiết kế & Rút gọn Test Case (Set Cover)",
        "cmd": "python3 automation/testcase.py",
        "gate": "391 ca, 0 lỗi, 0 lỗ hổng coverage",
        "why": "Đạt 100% độ phủ mọi mục SRS trong lịch trình 7 ngày mà không tự bịa câu thông báo mong đợi.",
        "how": [
            "6 luồng viết ban đầu tạo ra 1.043 test case phủ chi tiết 6 khu vực chức năng và phi chức năng.",
            "Script rut_gon.py gộp 23 ca chỉ phủ mục 'Bỏ' theo từng UC, sau đó chạy thuật toán Set Cover tham lam ưu tiên High > Normal > Low và tự động > tay.",
            "Giữ 391 ca Vòng 1 (cất 656 ca vào testcases/_du-phong/), ép mỗi khu có đủ Security, Permission, Network. Kiểm chống bịa: mọi chuỗi trong ngoặc kép ở mong_doi phải tồn tại nguyên văn trong SRS hoặc mã app.",
        ],
        "artifacts": ["testcases/01..06-*.yaml", "testcases/_du-phong/", "testcases/README.md"],
    },
    {
        "step": "04",
        "title": "Dựng Jira Project & Đồng bộ Zephyr API",
        "cmd": "python3 automation/jira_setup.py && python3 automation/zephyr_import.py && python3 automation/zephyr_kiem.py",
        "gate": "391 ca vòng 1 (+37 Deprecated), 0 chỗ lệch",
        "why": "Bảo đảm truy vết chặt giữa 26 Story yêu cầu và 391 Test Case, chạy lại idempotent không tạo trùng.",
        "how": [
            "Tạo mới project company-managed TXNS (id 10003), 6 Component (CK-XT, NH, SX, QL, QT-NT, CHUNG) và 26 Story (TXNS-1..26).",
            "Đẩy 391 ca lên Zephyr Scale bằng REST API (8 luồng song song, khởi tạo tuần tự nhãn mới trước để tránh lỗi HTTP 409) kèm thư mục, bước chi tiết, ước lượng thời gian và liên kết Coverage tới Story.",
            "zephyr_kiem.py đối chiếu từng trường của cả 391 ca (tên, owner, priority, trạng thái, estimatedTime, nhãn, thư mục, số bước, link) xác nhận 0 chỗ lệch.",
        ],
        "artifacts": ["automation/jira_setup.py", "automation/zephyr_import.py", "automation/zephyr_kiem.py", "automation/stories.json"],
    },
    {
        "step": "05",
        "title": "Thực thi tự động 261 flow Maestro",
        "cmd": "python3 automation/chay_ca.py --kiem",
        "gate": "261 flow, 190 Pass / 71 Fail / 22 NE, 0 lỗi",
        "why": "Chạy lặp lại tin cậy trên một emulator Android duy nhất, loại trừ lỗi giả do rò rỉ phiên hay dữ liệu.",
        "how": [
            "Mỗi flow mở đầu bằng _chung/dang-xuat-sach.yaml hoặc _chung/mo.yaml, dựng tiền điều kiện qua api.js và trả lại trạng thái trong onFlowComplete.",
            "Lint trước khi chạy: mỗi chuỗi assertVisible phải khớp nguyên văn mong_doi của test case.",
            "Ca đỏ tự động chạy lại 1 lần; toàn bộ 71 ca Fail cuối cùng đều đã xem mắt trực tiếp ảnh chụp màn hình và phân loại vào BUG-01..56.",
        ],
        "artifacts": ["flows/<khu>/*.yaml", "flows/_chung/api.js", "results/vong1_execution.json", "runs/*/evidence/"],
    },
    {
        "step": "06",
        "title": "Đẩy 56 Bug Jira & 391 Execution lên Zephyr",
        "cmd": "python3 automation/jira_bugs.py --kiem && python3 automation/zephyr_exec.py --kiem",
        "gate": "56 Bug, 252 tệp, 391 execution, 71 link Bug, 0 lệch",
        "why": "Hoàn thiện chuỗi truy vết hai chiều Story -> Test Case -> Execution -> Bug kèm đầy đủ bằng chứng.",
        "how": [
            "jira_bugs.py tạo 56 Bug (TXNS-27..82), gắn Priority = Severity, nhãn BUG-nn/severity-*, Component, assignee = owner, liên kết Relates tới 26 Story và đính kèm 252 tệp ảnh/log (8,25 MB).",
            "zephyr_exec.py tạo Test Plan TXNS-P1 và Cycle TXNS-R1 với đủ 391 execution (tạo mới để kế thừa estimatedTime, ghi executionTime theo số giây đo thật) và liên kết đủ 71/71 ca Fail tới Bug Jira.",
        ],
        "artifacts": ["results/bugs.yaml", "automation/bugs_jira.json", "automation/jira_bugs.py", "automation/zephyr_exec.py"],
    },
    {
        "step": "07",
        "title": "Dựng Dashboard 13 gadget & Xuất báo cáo",
        "cmd": "python3 automation/jira_dash.py --kiem && python3 automation/bao_cao.py",
        "gate": "4 filter, 13 gadget bố cục BA, 0 chỗ lệch",
        "why": "Cung cấp góc nhìn trực quan cho giảng viên và quản lý dự án cùng bộ tài liệu giải trình đầy đủ.",
        "how": [
            "Tạo 4 bộ lọc JQL (10039..10042) và Dashboard 10034 bố cục BA (trái 67% rộng, phải 33% gọn) với 13 gadget (5 Jira + 8 Zephyr) theo 3 màu ngữ nghĩa xanh, đỏ, xám.",
            "Sinh đồng bộ báo cáo Markdown (BAO_CAO_KIEM_THU.md), bộ 20 slide PowerPoint (BaoCao_KiemThu_truyXuatNongSan.pptx) và báo cáo tương tác HTML này từ cùng một nguồn dữ liệu.",
        ],
        "artifacts": ["automation/jira_dash.py", "BAO_CAO_KIEM_THU.md", "presentation/BaoCao_KiemThu_truyXuatNongSan.pptx", "BAO_CAO_KIEM_THU.html"],
    },
]

DECISIONS: list[dict[str, str]] = [
    {
        "area": "Công cụ UI",
        "choice": "Maestro 2.13.0",
        "rejected": "adb input text (mobile.mjs) và Appium",
        "why": "Thử nghiệm Bước 1 chứng minh adb input text từ chối ký tự ngoài ASCII (không nhập được tiếng Việt có dấu), còn Appium đòi hỏi cấu hình driver nặng cho lịch 7 ngày. Maestro 2.13 gõ tiếng Việt xanh 2/2 lần (xác nhận qua uiautomator dump), cú pháp YAML gọn và hỗ trợ onFlowComplete.",
        "tradeoff": "Maestro khớp regex toàn chuỗi, không phân biệt hoa thường và gõ qua adb nên không kích hoạt autoCapitalize; nhóm bù bằng soát ảnh và quy ước regex rõ ràng.",
    },
    {
        "area": "Môi trường chạy",
        "choice": "Bản cô lập cục bộ (verify-agritrace)",
        "rejected": "Máy chủ demo dùng chung tsng.hopphu.vn",
        "why": "Bản cô lập (PostgreSQL, MinIO S3, Spring Boot cục bộ) tạo CSDL sạch mỗi run, cung cấp hộp thư OTP giả lập và endpoint PUT /dev/clock để ghim ngày thử biên hết cách ly thuốc BVTV (như ca TC-MB-NH-03-05 ghim ngày 10/12/2026) mà không ảnh hưởng dữ liệu người khác.",
        "tradeoff": "Backend chạy quá nhanh ngay trên máy nên trạng thái tải thoáng qua ('Đang kiểm tra cách ly...') xong trước một nhịp đọc màn của Maestro; nhóm ghi nhận trung thực trong ghi_chu.",
    },
    {
        "area": "Thước đo đúng sai",
        "choice": "SRS docs/srs/srs.md là chuẩn gốc",
        "rejected": "Lấy đặc tả mobile hoặc hành vi app làm chuẩn",
        "why": "Tài liệu đối chiếu của đội phát triển tự ghi nhiều mục 'Một phần' hoặc 'Chưa làm' không có phê duyệt bỏ (ví dụ BUG-14 hiện 'Tem chính hãng' trước khi kiểm chữ ký). Lấy SRS làm oracle giữ tính độc lập của kiểm thử và chỉ miễn trừ các mục đã duyệt trạng thái 'Bỏ'.",
        "tradeoff": "Các chỗ SRS tự mâu thuẫn (MST 10 vs 13 số, ngày dd/mm vs dd/MM/yyyy) được tách riêng thành mục Điểm mở chờ hai đội chốt.",
    },
    {
        "area": "Tối ưu tập Test Case",
        "choice": "Set Cover tham lam rút 1.043 còn 391 ca",
        "rejected": "Chạy toàn bộ 1.043 ca hoặc cắt bỏ cảm tính",
        "why": "1.043 ca vượt xa quỹ thời gian 7 ngày của 4 sinh viên. Thuật toán Set Cover giữ tập nhỏ nhất mà vẫn phủ 100% mọi mục MF/AF/EX (380 mục), 78 màn hình, 65 câu hỏi mở, 23 mục chung và ít nhất 1 ca Security/Permission/Network ở mỗi khu. Dưới 390 ca sẽ bắt đầu hở coverage.",
        "tradeoff": "656 ca bị loại không bị xóa mà lưu tại testcases/_du-phong/ để tái sử dụng cho các đợt kiểm thử sâu hơn.",
    },
    {
        "area": "Cấu trúc Jira & Zephyr",
        "choice": "Project Company-managed TXNS + REST API",
        "rejected": "Project Team-managed SCRUM + Import CSV tay",
        "why": "Project SCRUM team-managed cũ chưa được xác minh đầy đủ với các gadget Zephyr. Tạo mới TXNS dạng classic cho phép gắn 6 Component xuyên suốt 26 Story, 56 Bug, 391 TC. Đẩy qua REST API giữ đủ liên kết Coverage, estimatedTime và cho phép chạy --kiem tự động.",
        "tradeoff": "Cần người dùng bật ứng dụng Zephyr một lần trên giao diện web (API không có endpoint bật) và xử lý tuần tự tạo nhãn để tránh lỗi 409.",
    },
    {
        "area": "Đạo đức báo cáo",
        "choice": "Giữ nguyên 130 ca Not Executed kèm lý do",
        "rejected": "Tự điền Pass/Fail ước đoán để làm đẹp tỷ lệ",
        "why": "22 ca thuộc mục đã duyệt 'Bỏ' hoặc đòi hỏi hạ tầng/camera quét tem in thật; 108 ca 'tay' tạm gác ở Vòng 1 theo quyết định ngày 13/12/2026. Báo cáo trung thực giúp người đánh giá thấy rõ ranh giới đã kiểm và phần rủi ro còn tồn đọng cho Vòng 2.",
        "tradeoff": "Tỷ lệ Pass trên tổng 391 ca là 48,6% (so với 72,8% trên 261 ca đã chạy); nhóm trình bày rõ cả hai con số để tránh hiểu lầm.",
    },
    {
        "area": "Phân tách kho mã",
        "choice": "2 kho độc lập, SUT chỉ đọc tại commit 0f65843",
        "rejected": "Gộp mã kiểm thử vào kho SUT hoặc tự sửa lỗi app",
        "why": "Đội kiểm thử không sửa mã nguồn SUT để kết quả tái hiện luôn gắn với đúng phiên bản bàn giao. Toàn bộ công cụ, test case, flow, ảnh bằng chứng và báo cáo nằm độc lập trong kho kiemthu-truyXuatNongSan.",
        "tradeoff": "Không thể sửa thử để xác nhận 100% nguyên nhân trong mã SUT; mọi phân tích mã nguồn đều ghi nhãn rõ 'Nguyên nhân nghi ngờ (đọc mã SUT)'.",
    },
    {
        "area": "Thiết kế Dashboard",
        "choice": "Bố cục BA (67%/33%), 13 gadget, 3 màu ngữ nghĩa",
        "rejected": "Bố cục 2 cột đều 50/50 và lặp gadget trùng chỉ số",
        "why": "Cột trái 67% cho không gian rộng để đọc các bảng ma trận 26 UC, 6 Component và danh sách Bug mà không bị cắt chữ; cột phải 33% chứa biểu đồ tròn, tiến độ theo ngày (overtime-completed loại nhiễu 130 ca Not Executed) và effort. Ba màu xanh/đỏ/xám tách bạch tiến độ, rủi ro và tra cứu.",
        "tradeoff": "Gadget Zephyr hiển thị phụ thuộc quyền phiên đăng nhập trình duyệt, nên slide và báo cáo HTML bổ sung biểu đồ mô phỏng đồng bộ cùng khung chèn ảnh chụp Jira.",
    },
]

API_JS_HELPERS: list[tuple[str, str, str]] = [
    ("tem", "Lấy URL tem QR có chữ ký hợp lệ của đợt tem demo, đổi thành deep link mở app", "Chỉ đọc"),
    ("otp", "Đọc mã OTP mới nhất trong hộp thư giả lập của môi trường cô lập", "Chỉ đọc"),
    ("dat-lai / dat-mat-khau", "Yêu cầu và tiêu thụ liên kết đặt lại mật khẩu để thử nhánh đã dùng/hết hạn", "Tạo dữ liệu mới"),
    ("moi", "Gửi lời mời tài khoản mới và trích liên kết kích hoạt", "Tạo dữ liệu mới"),
    ("tam-ngung-htx-b", "Tạm ngừng trạng thái hoạt động của HTX B để kiểm chặn truy cập", "mo-lai-htx-b"),
    ("dong-ho + NGAY", "Ghim đồng hồ máy chủ qua PUT /dev/clock để kiểm ngày biên hết cách ly", "dong-ho (NGAY='')"),
    ("cam-het-thuoc", "Chuyển toàn bộ 5 thuốc BVTV của đơn vị sang trạng thái Cấm", "mo-lai-thuoc"),
    ("chuyen-thua", "Chuyển thửa A-03, A-04 sang nông hộ NH-002 để kiểm trạng thái rỗng", "tra-thua"),
    ("bat-nhac + VU", "Bật lịch nhắc hết cách ly của một vụ canh tác", "Kết thúc ở trạng thái bật"),
    ("dong-bao-htx + PHUN", "Đóng yêu cầu kiểm tra ngày phun còn mở trước khi chạy lại ca gửi báo cáo", "Dọn ở đầu ca"),
]

REAL_TRAPS: list[dict[str, str]] = [
    {
        "title": "Hai tiến trình Maestro cùng chạy làm sập device server",
        "symptom": "DeviceServerDiedException khiến toàn bộ ca chạy sau đỏ ngay ở 0 giây; tiến trình java Maestro vẫn sống sót sau khi dừng shell.",
        "fix": "Ép chạy tuần tự từng khu trên một emulator duy nhất; kiểm tra sạch tiến trình maestro.cli.AppKt trước mỗi đợt chạy.",
    },
    {
        "title": "Bất biến phiên đăng nhập với Stack.Protected của Expo Router",
        "symptom": "Màn 'Đăng nhập nhanh' chỉ mở khi chưa có phiên (!area). Nếu ca trước chết giữa chừng để lại phiên trong SecureStore, deep link rơi về Trang chủ công khai làm ca sau đỏ oan.",
        "fix": "Mọi flow bắt buộc mở đầu bằng _chung/dang-xuat-sach.yaml và khai onFlowComplete chạy lại đăng xuất sạch dù ca Fail.",
    },
    {
        "title": "Maestro khớp regex toàn chuỗi và bỏ qua chữ hoa thường",
        "symptom": "assertVisible 'A-03' không khớp nhãn 'A-03 · Bưởi · Vụ Đông Xuân 2026'; ngược lại chữ in hoa và thường khớp lẫn nhau; ký tự '?' trong câu bị hiểu thành toán tử regex.",
        "fix": "Dùng mẫu chuỗi đầy đủ với '.*' cho phần động, viết quy tắc lint kiểm từng khúc cố định khớp nguyên văn mong_doi, và kiểm chữ hoa/thường bằng mắt trên ảnh.",
    },
    {
        "title": "Khổ màn nhỏ 320x640 và hộp lỗi BUG-17 che mất nút bấm",
        "symptom": "Bàn phím ảo che nút Lưu; hộp lỗi đỏ React Native ở [10,568]-[310,615] nuốt cú chạm vào nút 'Đã hiểu' cuối màn hình.",
        "fix": "Luôn gọi hideKeyboard trước khi kiểm nút, dùng scrollUntilVisible cho biểu mẫu dài, và đóng hộp lỗi dev bằng dấu ✕ ở tọa độ 92%,92% khi cần đi tiếp.",
    },
    {
        "title": "Tranh chấp tạo nhãn mới (HTTP 409) khi đẩy Zephyr 8 luồng song song",
        "symptom": "Hai luồng đồng thời tạo một nhãn chưa có trên project làm luồng sau nhận 409 'Option Value with the given name already exists'.",
        "fix": "zephyr_import.py tạo tuần tự trước một ca đại diện cho mỗi nhãn mới, sau đó mới chạy song song 8 luồng cho phần còn lại.",
    },
    {
        "title": "Script demo-data.mjs phụ thuộc mốc 08:30 giờ địa phương",
        "symptom": "Script gửi occurredAt = daysAgo(n) + 'T08:30' cho bước Nhập hộ; nạp dữ liệu trước 08:30 sáng gặp lỗi 400 do vượt thời điểm hiện tại.",
        "fix": "Ghi rõ điều kiện môi trường trong HANDOFF.md: luôn nạp demo-data.mjs sau 08:30 giờ địa phương (0 lỗi).",
    },
]

AUTOMATION_SCRIPTS: list[tuple[str, str, str]] = [
    ("automation/trich_yeu_cau.py", "Trích 25 UC, 78 màn, 65 câu hỏi mở từ commit ghim 0f65843 và tự kiểm khớp bảng đối chiếu.", "0 lỗi (phát hiện 1 lệch tài liệu SUT)"),
    ("automation/rut_gon.py", "Gộp 23 ca 'Bỏ' theo UC và chạy Set Cover tham lam rút 1.043 ca còn 391 ca Vòng 1.", "Giữ 391 ca, lưu 656 dự phòng"),
    ("automation/testcase.py", "Kiểm cấu trúc YAML, mã ca, độ phủ 100% đích SRS và chống bịa câu mong_doi.", "391 ca, 0 lỗi, 0 lỗ hổng coverage"),
    ("automation/jira_setup.py", "Tạo idempotent project TXNS, 6 Component và 26 Story (TXNS-1..26).", "26 Story, 6 Component"),
    ("automation/zephyr_import.py", "Đẩy 391 test case kèm thư mục, bước, nhãn, estimatedTime và Coverage qua REST API.", "391 ca Approved + 37 Deprecated"),
    ("automation/zephyr_kiem.py", "Đối chiếu từng trường giữa YAML cục bộ và Zephyr Scale Cloud.", "0 chỗ lệch"),
    ("automation/chay_ca.py", "Lint assertVisible, chạy Maestro tuần tự, tự chạy lại ca đỏ, ghi results/vong1_execution.json.", "261 flow, 190 Pass, 71 Fail, 0 lỗi"),
    ("automation/jira_bugs.py", "Tạo 56 Bug (TXNS-27..82), gắn Priority/Component/Relates Story và đính kèm 252 tệp (8,25 MB).", "jira_bugs.py --kiem: 0 chỗ lệch"),
    ("automation/zephyr_exec.py", "Tạo Plan TXNS-P1, Cycle TXNS-R1, 391 execution và liên kết 71/71 ca Fail tới Bug Jira.", "zephyr_exec.py --kiem: 0 chỗ lệch"),
    ("automation/jira_dash.py", "Tạo 4 bộ lọc JQL (10039..10042) và Dashboard 10034 (layout BA, 13 gadget, 3 màu ngữ nghĩa).", "jira_dash.py --kiem: 0 chỗ lệch"),
    ("automation/bao_cao.py", "Sinh báo cáo Markdown BAO_CAO_KIEM_THU.md hoàn toàn từ dữ liệu nguồn.", "296 dòng, 0 nhập tay"),
    ("automation/sinh_slide.py & bao_cao_html.py", "Sinh bộ 20 slide PPTX từ template MIT và báo cáo tương tác HTML độc lập này.", "kiem_slide.py: 0 lỗi OOXML/nội dung"),
]

DEFENSE_QA: list[dict[str, str]] = [
    {
        "cat": "Phương pháp",
        "q": "Tại sao nhóm chỉ giữ 391 test case thay vì chạy đủ 1.043 ca thiết kế ban đầu?",
        "a": "1.043 ca vượt quá quỹ thời gian 7 ngày của nhóm 4 người. Thay vì cắt cảm tính dễ bỏ sót yêu cầu, nhóm dùng thuật toán Set Cover tham lam (automation/rut_gon.py): gộp các ca chỉ phủ mục 'Bỏ' theo UC, ưu tiên giữ ca High và ca tự động trước. Tập 391 ca vẫn phủ 100% mọi mục MF/AF/EX (380 mục), 78 màn hình, 65 câu hỏi mở và đảm bảo mỗi khu đều có ca Security, Permission, Network. Dưới ngưỡng 390 ca sẽ bắt đầu hở coverage. 656 ca còn lại được bảo lưu nguyên vẹn trong testcases/_du-phong/.",
    },
    {
        "cat": "Công cụ",
        "q": "Tại sao không dùng Appium (hay adb) mà lại chọn Maestro 2.13?",
        "a": "Nhóm đã chạy prototype đo thật ở Bước 1 (run 20261208-090834): adb input text (mobile.mjs) từ chối toàn bộ ký tự tiếng Việt có dấu, trong khi hầu hết dữ liệu nông sản đều có dấu ('Hợp tác xã Nông nghiệp Đồng Tháp'). Maestro 2.13 nhập tiếng Việt nguyên văn xanh 2/2 lần (xác nhận lại bằng uiautomator dump), file flow YAML ngắn gọn dễ đọc hơn Appium nhiều lần và phù hợp với kiến trúc Expo Go của ứng dụng.",
    },
    {
        "cat": "Công cụ",
        "q": "Tại sao nhóm không test thẳng trên máy chủ demo tsng.hopphu.vn cho sát thực tế?",
        "a": "Máy chủ demo dùng chung không cho phép đặt lại CSDL trống, không có hộp thư OTP giả lập và đặc biệt không thể chỉnh đồng hồ máy chủ. Với môi trường cô lập verify-agritrace, nhóm dùng được PUT /dev/clock để nhảy đúng ngày biên hết cách ly thuốc BVTV (như TC-MB-NH-03-05), tắt mở thuốc hay chuyển thửa rồi tự dọn sạch sau mỗi ca mà không làm hỏng dữ liệu của bất kỳ ai.",
    },
    {
        "cat": "Quản trị",
        "q": "Tại sao có tới 130 ca Not Executed (33,2%)? Như vậy độ phủ thực thi có thấp không?",
        "a": "130 ca gồm hai nhóm hoàn toàn minh bạch: 22 ca 'khong-chay' do đã được duyệt bỏ trên mobile hoặc yêu cầu hạ tầng máy chủ/camera quét tem in thật; và 108 ca 'tay' (camera thật, Google Maps API key, GPS, mạng chập chờn, iOS) mà nhóm thống nhất tạm gác sau khi hoàn tất 100% bộ tự động 261/261 ca trong Vòng 1. Thay vì điền bừa Pass để đẹp bảng điểm, giữ nguyên Not Executed thể hiện trung thực ranh giới đã kiểm và lập sẵn danh sách 108 ca để chạy tay ở Vòng 2.",
    },
    {
        "cat": "Kết quả & Bug",
        "q": "Làm sao nhóm chứng minh 71 ca Fail đều là lỗi thật của app chứ không phải lỗi do script tự động viết sai?",
        "a": "Có ba lớp bảo chứng: (1) chay_ca.py lint từng chuỗi assertVisible khớp nguyên văn với mong_doi trong SRS/mã app trước khi chạy; (2) mọi ca đỏ được tự động chạy lại 1 lần để loại nhiễu; (3) toàn bộ 71/71 ca Fail đều được xem mắt trực tiếp ảnh chụp màn hình lúc hỏng (và đọc thêm api.log với lỗi backend như BUG-30) trước khi gán mã BUG-01..56. Thực tế trong quá trình chạy, hơn 22 lỗi flow (cuộn màn, chạm nhầm tiêu đề, bàn phím che) đã được sửa sạch cho tới khi chạy lại ra Pass.",
    },
    {
        "cat": "Kết quả & Bug",
        "q": "Trong 56 Bug, tại sao có tới 42 Bug mức Low? Nhóm có đang bắt lỗi quá khắt khe vào câu chữ không?",
        "a": "Nhóm tuân thủ chuẩn SRS: khi SRS quy định cụ thể câu thông báo, nút 'Huỷ', hoặc nhãn trạng thái mà app làm thiếu hoặc khác thì vẫn ghi nhận để đảm bảo độ phủ đối chiếu, nhưng phân loại rất rạch ròi vào mức Low (Trivial) để không làm loãng trọng tâm. Quyết định No-Go hoàn toàn dựa trên 5 Bug mức High (chặn khách vào Trang chủ, khẳng định giả 'Tem chính hãng', mất cảnh báo cách ly, HTTP 500 hồ sơ đơn vị, lọt kích hoạt tem thửa cách ly) và 9 Bug Medium ảnh hưởng nghiệp vụ.",
    },
    {
        "cat": "Kết quả & Bug",
        "q": "BUG-17 và BUG-18 có cột 'Ca Fail = 0', vậy nhóm tìm ra bằng cách nào?",
        "a": "Đó là giá trị của việc không chỉ nhìn xanh/đỏ mà kiểm tra trực tiếp ảnh chụp và cây giao diện (uiautomator dump). Khi chạy các ca khu Nông hộ, dải cảnh báo cách ly bị biến mất và hiện hộp lỗi đỏ React Native 'Text strings must be rendered within a <Text> component.' ở chân màn (BUG-17), đồng thời nhãn tab 'Thửa' đổi thành 'Thửa của tôi' rồi không quay lại (BUG-18). Nhóm đọc thêm mã SUT xác định lỗi gốc ở src/ui/index.tsx:193 và log Bug kèm đầy đủ ảnh và XML bằng chứng.",
    },
    {
        "cat": "Quản trị",
        "q": "Thời gian thực tế 179,8 phút so với ước lượng 783 phút (nhanh gấp 4,4 lần) có công bằng không?",
        "a": "Nhóm ghi chú rất rõ trong cả slide lẫn báo cáo: 179,8 phút chỉ đo thời gian máy Maestro chạy 261 flow trên emulator, chưa cộng công sức viết flow ban đầu, dựng môi trường và xem ảnh phân loại Bug. So sánh này cho thấy hiệu quả thực sự ở chi phí chạy hồi quy (regression): từ Vòng 2 trở đi, sau khi đội phát triển sửa lỗi, nhóm chạy lại toàn bộ 261 ca chỉ tốn khoảng 3 giờ máy thay vì gần 13 giờ bấm tay thủ công.",
    },
    {
        "cat": "Quản trị",
        "q": "Nhóm làm thế nào để đảm bảo số liệu giữa file cục bộ, Jira, Zephyr, Dashboard và Báo cáo không bị lệch nhau?",
        "a": "Toàn bộ hệ thống lấy thư mục testcases/ và results/ làm nguồn sự thật duy nhất (single source of truth). Mọi bước đẩy lên Jira/Zephyr và xuất báo cáo đều có lệnh kiểm chứng đối chiếu tự động (--kiem): testcase.py, zephyr_kiem.py, chay_ca.py --kiem, jira_bugs.py --kiem, zephyr_exec.py --kiem và jira_dash.py --kiem. Tất cả đều trả mã thoát 0 (0 chỗ lệch) trước khi xuất báo cáo Markdown, Slide và HTML.",
    },
    {
        "cat": "Kết quả & Bug",
        "q": "Nếu có thêm 1 tuần cho Vòng 2, nhóm sẽ làm gì theo thứ tự ưu tiên?",
        "a": "Ba bước theo thứ tự rủi ro giảm dần: (1) Bàn giao 5 Bug High cùng 2 điểm mở (MST 10/13 số và định dạng ngày) để đội phát triển sửa và chốt yêu cầu; (2) Thực thi 108 ca chạy tay trên máy thật Android/iOS có camera quét tem QR in thật và Google Maps API key; (3) Chạy lại toàn bộ 261 flow Maestro trên bản sửa để tạo Cycle TXNS-R2, xác minh đóng Bug và đánh giá lại điều kiện Go/No-Go.",
    },
]
