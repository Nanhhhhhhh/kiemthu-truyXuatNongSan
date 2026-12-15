#!/usr/bin/env python3
"""Tổng hợp dữ liệu kiểm thử dùng chung cho bộ slide (.pptx) và báo cáo HTML.

Đọc trực tiếp từ nguồn chuẩn của dự án thông qua `bao_cao.load_all()` để đảm bảo
mọi con số trên slide và báo cáo HTML khớp 100% với `BAO_CAO_KIEM_THU.md`.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

from atl import CFG, ROOT, SITE
from bao_cao import KEY, OWNERS, bug_owner, case_status, fmt_hrs, fmt_min, fmt_num, load_all
from testcase import KHU
from zephyr_import import estimate_ms

CYCLE_KEY = "TXNS-R1"
PLAN_KEY = "TXNS-P1"
JIRA_SHOT_DIR = ROOT / "presentation/jira_screenshots"

KHU_ORDER = ("CK-XT", "NH", "SX", "QL", "QT-NT", "CHUNG")
KHU_SHORT = {
    "CK-XT": "Công khai & Xác thực",
    "NH": "Nông hộ",
    "SX": "Quản lý sản xuất",
    "QL": "Nhật ký, Lô & Tem",
    "QT-NT": "Quản trị & Nền tảng",
    "CHUNG": "Chung & Phi chức năng",
}

# Đường dẫn ảnh chụp bằng chứng thật (đã xem mắt trực tiếp ở bước khảo sát)
CURATED_BUG_IMAGES: dict[str, tuple[str, str]] = {
    "BUG-01": (
        "runs/20261208-133745/evidence/ca/TC-MB-CK-01-01/lan1/2026-12-08_203919/TC-MB-CK-01-01/takeScreenshot/01-dau-trang.png",
        "Mở app chưa đăng nhập vào thẳng màn Đăng nhập, không có lối về Trang chủ",
    ),
    "BUG-14": (
        "runs/20261208-135311/evidence/ca/dot-000756/2026-12-09_000811/TC-MB-CK-04-06/takeScreenshot/01-truoc-khi-kiem.png",
        "Khối 'Tem chính hãng' hiện ngay trước khi bấm 'Tự kiểm chứng'",
    ),
    "BUG-17": (
        "runs/20261208-135311/evidence/ca/dot-030508/2026-12-09_030520/TC-MB-NH-01-16/takeScreenshot/04-trang-chinh.png",
        "Hộp lỗi React Native '<Text>' che đáy màn và làm mất cảnh báo cách ly",
    ),
    "BUG-30": (
        "runs/20261213-011751/evidence/ca/dot-084452/2026-12-13_084506/TC-MB-NT-02-07/screenshots/step-037-assertCondition-Ly\u0301_do_tu\u031b\u0300_cho\u0302\u0301i.png",
        "Hồ sơ đơn vị báo lỗi khi mở bản ghi đã xử lý (backend HTTP 500)",
    ),
    "BUG-48": (
        "runs/20261213-015915/evidence/ca/dot-102708/2026-12-13_102721/TC-MB-QL-LT09-03/takeScreenshot/01-ket-qua-kich-hoat-lo-canh-bao.png",
        "Đợt #T-0010 gắn lô P-2026-0002 vẫn báo 'Đã kích hoạt tem.' dù thửa đang cảnh báo cách ly",
    ),
    "BUG-20": (
        "runs/20261208-135311/evidence/ca/dot-030834/2026-12-09_030846/TC-MB-NH-02-11/takeScreenshot/02-sau-khi-luu.png",
        "Ô Liều lượng nhận giá trị 0, không hiện lỗi xác thực EX07",
    ),
    "BUG-50": (
        "runs/20261213-015915/evidence/ca/dot-104021/2026-12-13_104036/TC-MB-QL-LT10-03/takeScreenshot/01-ket-qua-tra-ma-sscc.png",
        "Quét tem nội bộ từ chối URL tem thùng SSCC (AI 00) hợp lệ của chính đơn vị",
    ),
}

JIRA_PLACEHOLDERS: dict[str, dict[str, str]] = {
    "dashboard": {
        "stem": "01_dashboard",
        "title": "Dashboard thống kê TXNS (id 10034, layout BA)",
        "url": "https://nanhyeager.atlassian.net/jira/dashboards/10034",
        "hint": "Chụp toàn màn hình Dashboard 10034 hiển thị đủ cột trái 67% và cột phải 33%, lưu tại presentation/jira_screenshots/01_dashboard.png",
    },
    "zephyr_cycle": {
        "stem": "02_zephyr_cycle",
        "title": "Zephyr Scale Test Cycle TXNS-R1 (391 execution)",
        "url": f"{SITE}/projects/{KEY}?selectedItem=com.atlassian.plugins.atlassian-connect-plugin:com.kanoah.test-manager__main-project-page#!/testCycle/{CYCLE_KEY}",
        "hint": "Chụp trang Test Cycle TXNS-R1 thấy thanh Pass/Fail/Not Executed và cột liên kết Bug, lưu tại presentation/jira_screenshots/02_zephyr_cycle.png",
    },
    "jira_bug": {
        "stem": "03_jira_bug",
        "title": "Chi tiết Bug Jira (TXNS-27 hoặc TXNS-43)",
        "url": f"{SITE}/browse/TXNS-27",
        "hint": "Chụp trang chi tiết TXNS-27 hoặc TXNS-43 thấy Priority High, Component, Relates Story và tệp ảnh đính kèm, lưu tại presentation/jira_screenshots/03_jira_bug.png",
    },
}


@dataclass(frozen=True)
class ProjectSummary:
    n_tc: int
    n_auto: int
    n_tay: int
    n_khong_chay: int
    n_pass: int
    n_fail: int
    n_ne: int
    pass_rate_run: float
    pass_rate_all: float
    n_bugs: int
    bugs_high: int
    bugs_medium: int
    bugs_low: int
    est_all_ms: int
    est_run_ms: int
    act_ms: int
    by_khu: dict[str, dict[str, int]]
    by_owner: dict[str, dict[str, int]]
    by_type: list[tuple[str, int]]
    by_tc_prio: dict[str, dict[str, int]]
    by_date: list[tuple[str, int, int]]
    bugs_by_khu: dict[str, dict[str, int]]
    bugs_by_owner: dict[str, dict[str, int]]
    uc_rows: list[dict[str, object]]
    bug_rows: list[dict[str, object]]
    khong_chay_rows: list[dict[str, str]]
    dash: dict[str, object]
    stories: dict[str, str]
    site: str
    project_key: str
    sut_commit: str


def find_jira_screenshot(slot: str) -> Path | None:
    stem = JIRA_PLACEHOLDERS[slot]["stem"]
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        cand = JIRA_SHOT_DIR / f"{stem}{ext}"
        if cand.exists():
            return cand
    return None


def resolve_bug_image(bug_id: str) -> tuple[Path, str]:
    rel, caption = CURATED_BUG_IMAGES[bug_id]
    path = ROOT / rel
    if not path.exists():
        # Phòng trường hợp tên tệp trên hệ điều hành khác chuẩn hóa Unicode (NFC vs NFD)
        parent = path.parent
        matches = [p for p in parent.iterdir() if p.suffix.lower() == ".png"] if parent.exists() else []
        if not matches:
            raise FileNotFoundError(f"Không tìm thấy ảnh bằng chứng cho {bug_id}: {path}")
        path = sorted(matches)[0]
    return path, caption


def collect_data() -> ProjectSummary:
    raw = load_all()
    cases = raw["cases"]
    kq = raw["kq"]
    bugs = raw["bugs"]
    bj = raw["bugs_jira"]
    stories = raw["stories"]
    dash = raw["dash"]
    ucs = raw["ucs"]

    cases_by_id: dict[str, dict] = {c["ma"]: c for _, _, c in cases}
    khu_by_case: dict[str, str] = {c["ma"]: k for k, _, c in cases}

    st_all: Counter[str] = Counter()
    mode_all: Counter[str] = Counter()
    by_khu: dict[str, dict[str, int]] = {
        k: {"total": 0, "tu-dong": 0, "tay": 0, "khong-chay": 0, "Pass": 0, "Fail": 0, "Not Executed": 0}
        for k in KHU_ORDER
    }
    by_owner: dict[str, dict[str, int]] = {
        ow: {"total": 0, "Pass": 0, "Fail": 0, "Not Executed": 0, "est_all_ms": 0, "est_run_ms": 0, "act_ms": 0, "run_n": 0}
        for ow in OWNERS
    }
    by_uc: dict[str, Counter[str]] = defaultdict(Counter)
    by_type_cnt: Counter[str] = Counter()
    by_tc_prio: dict[str, dict[str, int]] = {
        p: {"Pass": 0, "Fail": 0, "Not Executed": 0, "total": 0} for p in ("High", "Normal", "Low")
    }
    by_date_cnt: dict[str, Counter[str]] = defaultdict(Counter)
    khong_chay_rows: list[dict[str, str]] = []

    est_all_ms = 0
    est_run_ms = 0
    act_ms = 0

    for khu, _, c in cases:
        st = case_status(c, kq)
        mode = c["thuc_thi"]
        ow = c["owner"]
        e_ms = estimate_ms(c)

        st_all[st] += 1
        mode_all[mode] += 1
        by_type_cnt[c["loai"]] += 1

        by_khu[khu]["total"] += 1
        by_khu[khu][mode] += 1
        by_khu[khu][st] += 1

        by_owner[ow]["total"] += 1
        by_owner[ow][st] += 1
        by_owner[ow]["est_all_ms"] += e_ms

        by_uc[c["uc"]]["total"] += 1
        by_uc[c["uc"]][st] += 1

        pr = c["uu_tien"]
        by_tc_prio[pr]["total"] += 1
        by_tc_prio[pr][st] += 1

        est_all_ms += e_ms
        if st in ("Pass", "Fail"):
            est_run_ms += e_ms
            by_owner[ow]["est_run_ms"] += e_ms
            ms = int(kq[c["ma"]]["sec"]) * 1000
            act_ms += ms
            by_owner[ow]["act_ms"] += ms
            by_owner[ow]["run_n"] += 1
            lan = kq[c["ma"]].get("lan") or []
            day = str(lan[-1].get("luc", ""))[:10] if lan else "unknown"
            by_date_cnt[day][st] += 1
        elif mode == "khong-chay":
            khong_chay_rows.append({"ma": c["ma"], "uc": c["uc"], "khu": khu, "reason": kq[c["ma"]]["comment"]})

    bugs_by_khu: dict[str, dict[str, int]] = {k: {"High": 0, "Medium": 0, "Low": 0, "total": 0} for k in KHU_ORDER}
    bugs_by_owner: dict[str, dict[str, int]] = {ow: {"High": 0, "Medium": 0, "Low": 0, "total": 0} for ow in OWNERS}
    bugs_by_uc: dict[str, list[str]] = defaultdict(list)
    bug_rows: list[dict[str, object]] = []

    for ma, b in bugs.items():
        ow = bug_owner(b, cases_by_id)
        if b["ca"]:
            bkhu = khu_by_case[b["ca"][0]]
        else:
            matches = [khu_by_case[cid] for cid, c in cases_by_id.items() if b["man"][0] in c.get("man", [])]
            bkhu = Counter(matches).most_common(1)[0][0] if matches else "NH"
        prio = b["priority"]
        bugs_by_khu[bkhu][prio] += 1
        bugs_by_khu[bkhu]["total"] += 1
        bugs_by_owner[ow][prio] += 1
        bugs_by_owner[ow]["total"] += 1

        rel_ucs = {b["uc"]} | {cases_by_id[cid]["uc"] for cid in b["ca"]}
        for uc in sorted(rel_ucs):
            bugs_by_uc[uc].append(ma)

        jkey = bj[ma]["key"]
        bug_rows.append({
            "ma": ma,
            "jira": jkey,
            "jira_url": f"{SITE}/browse/{jkey}",
            "priority": prio,
            "khu": bkhu,
            "uc": b["uc"],
            "story": stories[b["uc"]],
            "man": list(b["man"]),
            "owner": ow,
            "ca": list(b["ca"]),
            "tom_tat": b["tom_tat"],
            "thuc_te": b["thuc_te"],
            "mong_doi": b["mong_doi"],
            "anh_huong": b["anh_huong"],
            "nguyen_nhan": b.get("nguyen_nhan_nghi_ngo") or "",
            "ghi_chu": b.get("ghi_chu") or "",
            "buoc_tai_hien": list(b.get("buoc_tai_hien") or []),
            "has_curated_img": ma in CURATED_BUG_IMAGES,
        })

    uc_rows: list[dict[str, object]] = []
    for uc in [*sorted(ucs), "CHUNG"]:
        name = ucs[uc]["ten"] if uc in ucs else "Quy tắc chung (BR-C01..14), phi chức năng (NFR01..08), phân quyền"
        st_row = by_uc[uc]
        uc_khu = next((k for k, _, c in cases if c["uc"] == uc), "CHUNG")
        uc_rows.append({
            "uc": uc,
            "story": stories[uc],
            "story_url": f"{SITE}/browse/{stories[uc]}",
            "name": name,
            "khu": uc_khu,
            "total": st_row["total"],
            "Pass": st_row["Pass"],
            "Fail": st_row["Fail"],
            "Not Executed": st_row["Not Executed"],
            "bugs": bugs_by_uc.get(uc, []),
        })

    by_date = [(day, cnt["Pass"], cnt["Fail"]) for day, cnt in sorted(by_date_cnt.items())]
    n_run = st_all["Pass"] + st_all["Fail"]
    prio_bugs = Counter(b["priority"] for b in bugs.values())

    return ProjectSummary(
        n_tc=len(cases),
        n_auto=mode_all["tu-dong"],
        n_tay=mode_all["tay"],
        n_khong_chay=mode_all["khong-chay"],
        n_pass=st_all["Pass"],
        n_fail=st_all["Fail"],
        n_ne=st_all["Not Executed"],
        pass_rate_run=st_all["Pass"] * 100.0 / n_run,
        pass_rate_all=st_all["Pass"] * 100.0 / len(cases),
        n_bugs=len(bugs),
        bugs_high=prio_bugs["High"],
        bugs_medium=prio_bugs["Medium"],
        bugs_low=prio_bugs["Low"],
        est_all_ms=est_all_ms,
        est_run_ms=est_run_ms,
        act_ms=act_ms,
        by_khu=by_khu,
        by_owner=by_owner,
        by_type=by_type_cnt.most_common(),
        by_tc_prio=by_tc_prio,
        by_date=by_date,
        bugs_by_khu=bugs_by_khu,
        bugs_by_owner=bugs_by_owner,
        uc_rows=uc_rows,
        bug_rows=bug_rows,
        khong_chay_rows=sorted(khong_chay_rows, key=lambda r: r["ma"]),
        dash=dash,
        stories=stories,
        site=SITE,
        project_key=KEY,
        sut_commit=CFG["sut"]["commit"],
    )


__all__ = [
    "CYCLE_KEY",
    "JIRA_PLACEHOLDERS",
    "JIRA_SHOT_DIR",
    "KHU",
    "KHU_ORDER",
    "KHU_SHORT",
    "OWNERS",
    "PLAN_KEY",
    "ProjectSummary",
    "collect_data",
    "find_jira_screenshot",
    "fmt_hrs",
    "fmt_min",
    "fmt_num",
    "resolve_bug_image",
]
