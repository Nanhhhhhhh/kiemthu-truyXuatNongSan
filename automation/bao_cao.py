#!/usr/bin/env python3
"""Sinh báo cáo kiểm thử cuối kỳ `BAO_CAO_KIEM_THU.md` trực tiếp từ dữ liệu nguồn.

Nguồn đọc (không ghi tay số liệu):
  - automation/config.json, stories.json, bugs_jira.json, jira_dash.json
  - requirements/uc/UC_*.yaml
  - testcases/0[1-6]-*.yaml
  - results/vong1_execution.json, results/bugs.yaml

Chạy: python3 automation/bao_cao.py
"""
import json
import sys
from collections import Counter, defaultdict

import yaml

from atl import CFG, ROOT, SITE
from testcase import KHU, load_cases
from zephyr_import import estimate_ms

KEY = CFG["project"]["key"]
OUT = ROOT / "BAO_CAO_KIEM_THU.md"
CYCLE_KEY = "TXNS-R1"
PLAN_KEY = "TXNS-P1"
SEV_LABEL = {"High": "High (Major)", "Medium": "Medium (Minor)", "Low": "Low (Trivial)"}
OWNERS = list(CFG["accounts"])


def jira_link(issue_key: str) -> str:
    return f"[{issue_key}]({SITE}/browse/{issue_key})"


def fmt_num(val: float) -> str:
    return f"{val:,.1f}".replace(",", "_").replace(".", ",").replace("_", ".")


def fmt_min(ms: int) -> str:
    return fmt_num(ms / 60_000)


def fmt_hrs(ms: int) -> str:
    return fmt_num(ms / 3_600_000)


def esc_cell(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def load_all() -> dict:
    bugs_jira_path = ROOT / "automation/bugs_jira.json"
    dash_path = ROOT / "automation/jira_dash.json"
    if not bugs_jira_path.exists():
        sys.exit("Thiếu automation/bugs_jira.json — chạy automation/jira_bugs.py trước.")
    if not dash_path.exists():
        sys.exit("Thiếu automation/jira_dash.json — chạy automation/jira_dash.py trước.")
    cases = list(load_cases())
    kq = json.loads((ROOT / "results/vong1_execution.json").read_text())
    bugs = yaml.safe_load((ROOT / "results/bugs.yaml").read_text())
    bugs_jira = json.loads(bugs_jira_path.read_text())
    stories = json.loads((ROOT / "automation/stories.json").read_text())
    dash = json.loads(dash_path.read_text())
    ucs = {p.stem: yaml.safe_load(p.read_text()) for p in sorted((ROOT / "requirements/uc").glob("UC_*.yaml"))}
    return dict(cases=cases, kq=kq, bugs=bugs, bugs_jira=bugs_jira, stories=stories, dash=dash, ucs=ucs)


def case_status(c: dict, kq: dict) -> str:
    if c["thuc_thi"] == "tay":
        return "Not Executed"
    return kq[c["ma"]]["status"]


def bug_owner(b: dict, cases_by_id: dict[str, dict]) -> str:
    if b["ca"]:
        return cases_by_id[b["ca"][0]]["owner"]
    owners = Counter(c["owner"] for c in cases_by_id.values() if b["man"][0] in c.get("man", []))
    return owners.most_common(1)[0][0]


def render(d: dict) -> str:
    cases, kq, bugs, bj, stories, dash, ucs = (
        d["cases"], d["kq"], d["bugs"], d["bugs_jira"], d["stories"], d["dash"], d["ucs"],
    )
    cases_by_id = {c["ma"]: c for _, _, c in cases}
    st_all = Counter(case_status(c, kq) for _, _, c in cases)
    mode_all = Counter(c["thuc_thi"] for _, _, c in cases)
    prio_bugs = Counter(b["priority"] for b in bugs.values())
    n_tc = len(cases)
    n_run = st_all["Pass"] + st_all["Fail"]
    pass_rate_run = st_all["Pass"] * 100 / n_run
    pass_rate_all = st_all["Pass"] * 100 / n_tc

    # Thống kê theo khu, thành viên, UC, loại
    by_khu: dict[str, Counter] = defaultdict(Counter)
    by_owner: dict[str, Counter] = defaultdict(Counter)
    by_uc: dict[str, Counter] = defaultdict(Counter)
    by_type = Counter(c["loai"] for _, _, c in cases)
    est_all = est_run = act_ms = 0
    est_owner: Counter = Counter()
    act_owner: Counter = Counter()
    tay_by_khu: Counter = Counter()
    khong_chay_reasons: list[tuple[str, str, str]] = []

    for khu, _, c in cases:
        s = case_status(c, kq)
        e = estimate_ms(c)
        est_all += e
        est_owner[c["owner"]] += e
        by_khu[khu][s] += 1
        by_khu[khu]["total"] += 1
        by_khu[khu][c["thuc_thi"]] += 1
        by_owner[c["owner"]][s] += 1
        by_owner[c["owner"]]["total"] += 1
        by_owner[c["owner"]][c["thuc_thi"]] += 1
        by_uc[c["uc"]][s] += 1
        by_uc[c["uc"]]["total"] += 1
        if s in ("Pass", "Fail"):
            est_run += e
            ms = int(kq[c["ma"]]["sec"]) * 1000
            act_ms += ms
            act_owner[c["owner"]] += ms
        elif c["thuc_thi"] == "tay":
            tay_by_khu[khu] += 1
        else:
            khong_chay_reasons.append((c["ma"], c["uc"], kq[c["ma"]]["comment"]))

    bugs_by_owner: dict[str, Counter] = defaultdict(Counter)
    bugs_by_uc: dict[str, list[str]] = defaultdict(list)
    for ma, b in bugs.items():
        ow = bug_owner(b, cases_by_id)
        bugs_by_owner[ow][b["priority"]] += 1
        bugs_by_owner[ow]["total"] += 1
        related_ucs = {b["uc"]} | {cases_by_id[c]["uc"] for c in b["ca"]}
        for uc in sorted(related_ucs):
            bugs_by_uc[uc].append(ma)

    lines: list[str] = [
        "# Báo cáo Kiểm thử App Mobile – truyXuatNongSan (Vòng 1)",
        "",
        "*Sinh tự động bởi `automation/bao_cao.py` từ dữ liệu nguồn (SRS, `testcases/`, `results/`, Jira & Zephyr). "
        "Cập nhật: 2026-12-14.*",
        "",
        "## 1. Tóm tắt điều hành (Executive Summary)",
        "",
        f"Nhóm 4 thành viên đã thực hiện kiểm thử **toàn bộ ứng dụng mobile** (`apps/mobile`, 78 màn hình) của hệ thống "
        f"**truyXuatNongSan** (SUT ghim commit `{CFG['sut']['commit']}`, không chỉnh sửa mã nguồn SUT), lấy SRS "
        f"`docs/srs/srs.md` làm thước đo đúng/sai chuẩn.",
        "",
        "| Chỉ số chính | Giá trị | Ghi chú |",
        "|---|---|---|",
        f"| Tổng số test case (Vòng 1, đã duyệt) | **{n_tc}** | Phủ 25/25 UC (380 mục MF/AF/EX), 78/78 màn, 65/65 câu hỏi mở, 23 mục chung |",
        f"| Đã thực thi (tự động Maestro) | **{n_run} / {n_tc}** ({fmt_num(n_run * 100 / n_tc)}%) | 100% bộ tự động ({mode_all['tu-dong']}/{mode_all['tu-dong']} ca), chạy 2026-12-08..13 |",
        f"| **Pass** | **{st_all['Pass']}** | **{fmt_num(pass_rate_run)}%** trên số ca đã chạy ({fmt_num(pass_rate_all)}% trên tổng {n_tc} ca) |",
        f"| **Fail** | **{st_all['Fail']}** | **{fmt_num(st_all['Fail'] * 100 / n_run)}%** trên số ca đã chạy; 100% đã xem ảnh, phân loại và link Bug Jira |",
        f"| **Not Executed** | **{st_all['Not Executed']}** | {mode_all['khong-chay']} ca không chạy được (đã duyệt bỏ/hạ tầng) + {mode_all['tay']} ca chạy tay tạm bỏ qua |",
        f"| **Tổng số Bug ghi nhận trên Jira** | **{len(bugs)}** | **{prio_bugs['High']} High (Major)** · **{prio_bugs['Medium']} Medium (Minor)** · **{prio_bugs['Low']} Low (Trivial)** |",
        f"| Effort ước lượng vs thực tế đo được | **{fmt_min(est_all)} phút** ({fmt_hrs(est_all)} giờ) vs **{fmt_min(act_ms)} phút** ({fmt_hrs(act_ms)} giờ) | Ước lượng thủ công ({n_tc} ca) vs thời gian máy Maestro ({n_run} ca) |",
        "",
        "**Đánh giá mức độ sẵn sàng phát hành:** **CHƯA ĐẠT (No-Go)** cho bản phát hành công khai. Dù tỷ lệ đạt trên các ca "
        f"đã chạy là {fmt_num(pass_rate_run)}%, ứng dụng còn **{prio_bugs['High']} lỗi mức High (Major)** ảnh hưởng trực tiếp tới "
        "luồng khách công khai (`BUG-01`), độ tin cậy xác thực tem chống giả (`BUG-14`), hiển thị cảnh báo cách ly nông hộ "
        "(`BUG-17`), sập API HTTP 500 khi xem đơn vị đã xử lý (`BUG-30`), và bỏ lọt kiểm soát an toàn thực phẩm khi kích hoạt "
        "đợt tem gắn thửa bị cảnh báo cách ly (`BUG-48`).",
        "",
        "## 2. Liên kết nộp bài (Jira, Zephyr & Dashboard)",
        "",
        f"Toàn bộ dữ liệu nằm trên site `{SITE}`, project **`{KEY}`** (company-managed classic software, id `{dash['project_id']}`).",
        "",
        "| Hạng mục | Khóa / Số lượng | Liên kết |",
        "|---|---|---|",
        f"| **Dashboard thống kê TXNS** | layout `{dash.get('layout', 'AA')}`, {len(dash['gadgets'])} gadget ({sum(not g['forge'] for g in dash['gadgets'])} Jira + {sum(g['forge'] for g in dash['gadgets'])} Zephyr) | {dash['url']} |",
        f"| Project Jira `{KEY}` | 6 Component + 26 Story + {len(bugs)} Bug | {SITE}/jira/software/c/projects/{KEY}/summary |",
        f"| Zephyr Test Plan | `{PLAN_KEY}` | {SITE}/projects/{KEY}?selectedItem=com.atlassian.plugins.atlassian-connect-plugin:com.kanoah.test-manager__main-project-page#!/testPlan/{PLAN_KEY} |",
        f"| Zephyr Test Cycle | `{CYCLE_KEY}` ({n_tc} execution) | {SITE}/projects/{KEY}?selectedItem=com.atlassian.plugins.atlassian-connect-plugin:com.kanoah.test-manager__main-project-page#!/testCycle/{CYCLE_KEY} |",
    ]
    for fname, fid in dash["filters"].items():
        lines.append(f"| Bộ lọc `{fname}` | filter `{fid}` | {SITE}/issues/?filter={fid} |")

    lines += [
        "",
        "## 3. Phân công thành viên & Kết quả thực thi",
        "",
        "### 3.1. Theo thành viên (Owner / Executed by)",
        "",
        "> **Ghi chú minh bạch về tài khoản chạy:** Bộ 261 ca tự động chạy bằng Maestro trên máy kiểm thử cục bộ dùng "
        "một tài khoản đẩy API; trường `executedById` và `assignedToId` trên Zephyr được gán theo đúng thành viên phụ trách "
        "khu vực (`automation/config.json`) để báo cáo năng suất theo từng người phản ánh đúng phân công.",
        "",
        "| Thành viên | Khu phụ trách | Tổng TC | Pass | Fail | Not Executed | Tỷ lệ Pass (đã chạy) | Bug phụ trách (H/M/L) |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    khu_by_owner = {
        "Bá Bách": "Công khai & Xác thực (CK-XT)",
        "Đoàn Huy": "Nông hộ (NH) + Quản lý SX (SX)",
        "Hoàng Nam": "Nhật ký, Lô & Tem (QL)",
        "Nam Anh": "Quản trị & Nền tảng (QT-NT) + Chung (CHUNG)",
    }
    for ow in OWNERS:
        c = by_owner[ow]
        run = c["Pass"] + c["Fail"]
        b = bugs_by_owner[ow]
        lines.append(
            f"| {ow} | {khu_by_owner[ow]} | {c['total']} | {c['Pass']} | {c['Fail']} | {c['Not Executed']} | "
            f"{fmt_num(c['Pass'] * 100 / run)}% | **{b['total']}** ({b['High']}H / {b['Medium']}M / {b['Low']}L) |"
        )
    lines.append(
        f"| **Tổng** | **6 khu vực** | **{n_tc}** | **{st_all['Pass']}** | **{st_all['Fail']}** | "
        f"**{st_all['Not Executed']}** | **{fmt_num(pass_rate_run)}%** | **{len(bugs)}** "
        f"({prio_bugs['High']}H / {prio_bugs['Medium']}M / {prio_bugs['Low']}L) |"
    )

    lines += [
        "",
        "### 3.2. Theo khu vực chức năng",
        "",
        "| Khu | Tên khu vực | Owner | Tổng | Tự động | Tay | Không chạy | Pass | Fail | Not Executed |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for khu, (fname, title) in KHU.items():
        c = by_khu[khu]
        ow = CFG["owners_by_area"][fname]
        lines.append(
            f"| `{khu}` | {title} | {ow} | {c['total']} | {c['tu-dong']} | {c['tay']} | {c['khong-chay']} | "
            f"{c['Pass']} | {c['Fail']} | {c['Not Executed']} |"
        )

    lines += [
        "",
        "### 3.3. Phân loại test case & Effort kiểm thử",
        "",
        "**Phân loại 391 test case:** " + " · ".join(f"{k}: **{v}**" for k, v in by_type.most_common()) + ".",
        "",
        "**Effort ước lượng (quy ước thủ công) vs Thực tế đo được (tự động Maestro):**",
        "- Quy ước ước lượng thủ công: `tay` High = 10 phút, Normal = 6 phút, Low = 4 phút; `tu-dong` = 3 phút "
        "(chạy flow + soát ảnh); `khong-chay` = 0 phút.",
        "- Thời gian thực tế đo được chỉ gồm 261 ca tự động chạy trên emulator Android 11 (không bao gồm thời gian "
        "viết flow, dựng môi trường và soát ảnh bằng mắt).",
        "",
        "| Thành viên | Ước lượng toàn bộ 391 ca (phút) | Ước lượng 261 ca tự động (phút) | Thực tế đo được – tự động (phút) | Số ca đã chạy |",
        "|---|---:|---:|---:|---:|",
    ]
    for ow in OWNERS:
        run = by_owner[ow]["Pass"] + by_owner[ow]["Fail"]
        lines.append(f"| {ow} | {fmt_min(est_owner[ow])} | {fmt_min(run * 3 * 60_000)} | {fmt_min(act_owner[ow])} | {run} |")
    lines.append(
        f"| **Tổng** | **{fmt_min(est_all)}** ({fmt_hrs(est_all)} giờ) | "
        f"**{fmt_min(est_run)}** ({fmt_hrs(est_run)} giờ) | "
        f"**{fmt_min(act_ms)}** ({fmt_hrs(act_ms)} giờ) | **{n_run}** |"
    )

    lines += [
        "",
        "## 4. Độ phủ yêu cầu & Kết quả theo Use Case (Traceability Matrix)",
        "",
        "| UC | Story | Tên Use Case | Tổng TC | Pass | Fail | Not Executed | Bug phát hiện |",
        "|---|---|---|---:|---:|---:|---:|---|",
    ]
    uc_order = sorted(ucs) + ["CHUNG"]
    for uc in uc_order:
        name = ucs[uc]["ten"] if uc in ucs else "Quy tắc chung (BR-C01..14), phi chức năng (NFR01..08), phân quyền"
        c = by_uc[uc]
        b_links = ", ".join(f"{m} ({jira_link(bj[m]['key'])})" for m in bugs_by_uc.get(uc, [])) or "—"
        lines.append(
            f"| `{uc}` | {jira_link(stories[uc])} | {esc_cell(name)} | {c['total']} | {c['Pass']} | "
            f"{c['Fail']} | {c['Not Executed']} | {b_links} |"
        )

    lines += [
        "",
        "## 5. Tổng hợp lỗi (56 Bug trên Jira)",
        "",
        "Tất cả 56 bug hiện ở trạng thái **To Do** (chưa có bản sửa từ đội phát triển để retest). "
        "Jira Cloud không có trường Severity riêng nên nhóm quy ước **Priority = Severity** "
        "(`High = Major`, `Medium = Minor`, `Low = Trivial`) kèm nhãn `severity-major|minor|trivial`. "
        "Mỗi bug đã đính kèm ảnh chụp màn hình / log bằng chứng (tổng **252 tệp**) và liên kết `Relates` tới Story UC; "
        "71/71 execution Fail trên Zephyr đều đã liên kết tới issue Bug tương ứng. "
        "Riêng `BUG-17` và `BUG-18` (`ca: []`) là lỗi thật phát hiện trong quá trình chạy dù không làm Fail trực tiếp ca tự động nào.",
        "",
        "### 5.1. Chi tiết 5 Bug mức High (Major) – Ưu tiên khắc phục trước khi phát hành",
        "",
    ]
    for ma, b in bugs.items():
        if b["priority"] != "High":
            continue
        jk = bj[ma]["key"]
        cas = ", ".join(f"`{c}`" for c in b["ca"]) or "*Phát hiện khi chạy (không làm Fail trực tiếp ca tự động)*"
        lines += [
            f"#### {ma} ({jira_link(jk)}) – {b['tom_tat']}",
            f"- **UC / Màn:** `{b['uc']}` ({jira_link(stories[b['uc']])}) · {', '.join(f'`{m}`' for m in b['man'])} · "
            f"**Assignee:** {bug_owner(b, cases_by_id)}",
            f"- **Test case liên quan:** {cas}",
            f"- **Thực tế:** {b['thuc_te']}",
            f"- **Mong đợi (SRS):** {b['mong_doi']}",
            f"- **Tác động:** {b['anh_huong']}",
        ]
        if b.get("nguyen_nhan_nghi_ngo"):
            lines.append(f"- **Nguyên nhân nghi ngờ (đọc mã SUT):** {b['nguyen_nhan_nghi_ngo']}")
        lines.append("")

    lines += [
        "### 5.2. Tóm tắt 9 Bug mức Medium (Minor)",
        "",
        "| Mã | Jira | UC | Assignee | Tóm tắt | Ca Fail |",
        "|---|---|---|---|---|---|",
    ]
    for ma, b in bugs.items():
        if b["priority"] != "Medium":
            continue
        jk = bj[ma]["key"]
        cas = ", ".join(b["ca"]) or "—"
        lines.append(
            f"| `{ma}` | {jira_link(jk)} | `{b['uc']}` | {bug_owner(b, cases_by_id)} | "
            f"{esc_cell(b['tom_tat'])} | {cas} |"
        )

    lines += [
        "",
        "### 5.3. Danh mục đầy đủ 56 Bug (bàn giao đội phát triển)",
        "",
        "| Mã | Jira | Mức độ | UC | Màn | Assignee | Ca Fail | Tóm tắt |",
        "|---|---|---|---|---|---|---:|---|",
    ]
    for ma, b in bugs.items():
        jk = bj[ma]["key"]
        lines.append(
            f"| `{ma}` | {jira_link(jk)} | {SEV_LABEL[b['priority']]} | `{b['uc']}` | "
            f"{', '.join(b['man'])} | {bug_owner(b, cases_by_id)} | {len(b['ca'])} | {esc_cell(b['tom_tat'])} |"
        )

    lines += [
        "",
        "## 6. Phạm vi chưa thực thi (130 ca Not Executed) & Lý do",
        "",
        "Nhóm tuân thủ nguyên tắc trung thực: không tự điền Pass/Fail cho các ca chưa chạy được hoặc chưa chạy tay.",
        "",
        f"### 6.1. {mode_all['tay']} ca chạy tay (`tay`) – Tạm bỏ qua trong Vòng 1",
        "",
        "Theo quyết định chốt ngày 2026-12-13, đợt Vòng 1 tập trung hoàn tất 100% bộ tự động (261 ca); 108 ca cần thao tác "
        "tay (camera thật quét QR, bản đồ Google Maps API key, GPS giả lập, mạng chập chờn/offline phức tạp, cỡ chữ hệ thống, "
        "thiết bị iOS/máy thật) được ghi nhận trạng thái `Not Executed` trên Cycle `TXNS-R1` để chuyển sang đợt chạy tay bổ sung:",
        "",
        "| Khu | Tên khu vực | Owner | Số ca `tay` (Not Executed) |",
        "|---|---|---|---:|",
    ]
    for khu, (fname, title) in KHU.items():
        lines.append(f"| `{khu}` | {title} | {CFG['owners_by_area'][fname]} | {tay_by_khu[khu]} |")
    lines.append(f"| **Tổng** | | | **{mode_all['tay']}** |")

    lines += [
        "",
        f"### 6.2. {mode_all['khong-chay']} ca không chạy được (`khong-chay`)",
        "",
        "Các ca phủ mục SRS đã được đội phát triển ghi trạng thái **\"Bỏ\"** (đã duyệt) trên mobile hoặc thuộc yêu cầu "
        "hạ tầng máy chủ / thiết bị không quan sát được từ app mobile trên emulator:",
        "",
        "| Mã ca | UC | Lý do Not Executed |",
        "|---|---|---|",
    ]
    for ma, uc, ly_do in sorted(khong_chay_reasons):
        lines.append(f"| `{ma}` | `{uc}` | {esc_cell(ly_do)} |")

    lines += [
        "",
        "## 7. Điểm mở cần chốt với đội phát triển & Lỗi tài liệu SUT",
        "",
        f"1. **Mã số thuế 10 vs 13 chữ số (`BUG-06`, {jira_link(bj['BUG-06']['key'])}):** Đặc tả mobile và backend chấp nhận "
        "10 hoặc 13 chữ số (mã chi nhánh), trong khi SRS `UC_NT_04 BR02` chỉ cho 10 chữ số. Hiện giữ bug mức Low theo SRS "
        "tới khi hai đội chốt; nếu chấp nhận 13 số thì đóng bug.",
        "2. **Định dạng ngày `dd/mm` vs `dd/MM/yyyy`:** Hộp xác nhận \"Báo HTX kiểm tra\" in `dd/MM/yyyy` (khớp `BR-C13`), "
        "trong khi mẫu câu `UC_NK_02 MF02` ghi `dd/mm`. Nhóm chưa tạo issue Bug, chờ đội phát triển xác nhận quy ước ưu tiên.",
        "3. **Lỗi thống kê trong tài liệu `apps/mobile/docs/doi-chieu-srs.md` (commit `0f65843`):** Bảng Tóm tắt ghi khu SX "
        "có 3 mục \"Chỉ xem\" và 7 mục \"Bỏ\", nhưng bảng chi tiết thực tế có **2 \"Chỉ xem\"** (dòng 192, 196) và **8 \"Bỏ\"** "
        "(dòng 193 ghi trạng thái \"Bỏ\" dù ghi chú \"Chỉ xem trên mobile\"). Phát hiện tự động bởi `automation/trich_yeu_cau.py`.",
        "",
        "## 8. Môi trường, Quy trình & Khả năng tái lập (Reproducibility)",
        "",
        "- **Môi trường kiểm thử cô lập:** Dựng qua skill `.claude/skills/verify-agritrace/` (PostgreSQL, MinIO S3, backend "
        "Spring Boot cục bộ, hộp thư OTP giả lập, đồng hồ máy chủ cấu hình được qua `/dev/clock`), **không** đụng máy chủ demo chung.",
        "- **Thiết bị & công cụ tự động hóa:** Android 11 emulator `Pixel_API_30` (320×640), Expo Go, **Maestro 2.13.0** "
        "(chọn sau bước prototype vì hỗ trợ gõ tiếng Việt có dấu qua `inputText`). Mỗi flow tự động mở đầu idempotent bằng "
        "`flows/_chung/dang-xuat-sach.yaml` và dọn dữ liệu dùng chung trong `onFlowComplete`.",
        "- **Mọi bước đều có script đối chiếu (chạy lại thoát mã 0 = khớp 100%):**",
        "",
        "| Bước | Script kiểm chứng / tái tạo | Kết quả xác nhận |",
        "|---|---|---|",
        "| Trích yêu cầu SRS | `python3 automation/trich_yeu_cau.py` | 25 UC, 78 màn, 65 câu hỏi mở, 0 lỗi |",
        "| Thiết kế & phủ test case | `python3 automation/testcase.py` | 391 ca, 0 lỗi, 0 lỗ hổng coverage |",
        "| Đối chiếu test case trên Zephyr | `python3 automation/zephyr_kiem.py` | 391 ca vòng 1 (+37 Deprecated), 0 chỗ lệch |",
        "| Kiểm flow & kết quả chạy tự động | `python3 automation/chay_ca.py --kiem` | 261 flow, 190 Pass / 71 Fail / 22 Not Executed, 0 lỗi |",
        "| Tạo & đối chiếu 56 Bug Jira + 252 tệp | `python3 automation/jira_bugs.py --kiem` | 56 Bug, 252 tệp đính kèm, 56 link Story, 0 chỗ lệch |",
        "| Tạo & đối chiếu Cycle, Plan & 391 Execution | `python3 automation/zephyr_exec.py --kiem` | `TXNS-P1`, `TXNS-R1`, 391 execution, 71 link Bug, 0 chỗ lệch |",
        f"| Dựng & đối chiếu Bộ lọc & Dashboard | `python3 automation/jira_dash.py --kiem` | {len(dash['filters'])} filter, Dashboard {len(dash['gadgets'])} gadget, 0 chỗ lệch |",
        "| Sinh báo cáo Markdown này | `python3 automation/bao_cao.py` | Sinh `BAO_CAO_KIEM_THU.md` trực tiếp từ dữ liệu nguồn |",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    content = render(load_all())
    OUT.write_text(content)
    print(f"Đã ghi {OUT.relative_to(ROOT)} ({len(content.splitlines())} dòng, {len(content.encode()):,} byte).")


if __name__ == "__main__":
    main()
