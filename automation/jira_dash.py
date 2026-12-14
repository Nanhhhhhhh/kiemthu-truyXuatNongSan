#!/usr/bin/env python3
"""Dựng bộ lọc Jira và Dashboard riêng cho project TXNS (gồm cả cấu hình gadget Zephyr). Chạy lại an toàn.

- Không đụng dashboard cũ của bài trước (id 10001 của ORAN+UMED).
- Tạo/cập nhật 4 bộ lọc lưu trên Jira, chia sẻ cho project TXNS (id 10003).
- Tạo/cập nhật Dashboard `TXNS – Dashboard Kiểm thử App Mobile truyXuatNongSan` với 14 gadget phân tầng
  và phối màu tiêu đề theo nhóm (dùng 6 Component khu vực, không trùng lặp dữ liệu):
  - Tầng 1 (Tổng quan): Tiến độ thực thi (Progress) + Bảng điểm Cycle (Scorecard).
  - Tầng 2 (Rủi ro): 5 Bug High chặn phát hành + Pie Bug theo Mức độ (Priority = Severity).
  - Tầng 3 (Sức khỏe 6 Module): Kết quả thực thi theo 6 Khu vực (Component) + Ma trận 2D Bug theo Khu vực × Mức độ.
  - Tầng 4 (Truy vết & Vận tốc): Kết quả theo Độ phủ 25 UC + CHUNG + Tiến độ tích lũy theo ngày (08–13/12).
  - Tầng 5 (Ưu tiên & Thành viên): Kết quả theo Độ ưu tiên Test Case + Kết quả thực thi theo Tester.
  - Tầng 6 (Năng suất & Effort): Ma trận 2D Bug theo Thành viên × Mức độ + Effort theo Tester.
  - Tầng 7 (Tra cứu & Effort tổng): Danh sách 56 Bug (phân trang 15 dòng, có cột Component) + Effort tổng quan.
- Ghi kết quả vào `automation/jira_dash.json` (id dashboard, url, filter ids, gadget ids).

Chạy: python3 automation/jira_dash.py          # dựng/cập nhật + đối chiếu
      python3 automation/jira_dash.py --kiem   # chỉ đối chiếu, thoát 1 nếu lệch
"""
import argparse
import json
import sys
import urllib.parse
from dataclasses import dataclass

from atl import CFG, ROOT, SITE, jira

KEY = CFG["project"]["key"]
PROJ_NAME = CFG["project"]["name"]
DASH_NAME = "TXNS – Dashboard Kiểm thử App Mobile truyXuatNongSan"
DASH_DESC = (
    "Thống kê kiểm thử Vòng 1 app mobile truyXuatNongSan (SUT commit 0f65843): "
    "bug theo trạng thái, mức độ (Priority = Severity: High=Major, Medium=Minor, Low=Trivial), "
    "thành viên phụ trách; kết quả và effort thực thi Zephyr Scale (391 ca, Cycle TXNS-R1)."
)
DASH_FILE = ROOT / "automation/jira_dash.json"
G_JIRA = "rest/gadgets/1.0/g/com.atlassian.jira.gadgets:"
G_ZEPHYR = (
    "com.atlassian.forge:ari:cloud:ecosystem::extension/"
    "3feb7ced-1450-4676-aded-099c99bf534b/2baaeb69-15ac-4955-8eb6-e346aa1567aa/static/"
)

FILTERS: list[tuple[str, str, str]] = [
    ("TXNS - BUG Tất cả", f"project = {KEY} AND issuetype = Bug ORDER BY priority DESC, created ASC",
     "Toàn bộ bug Vòng 1 của app mobile truyXuatNongSan"),
    ("TXNS - BUG Mức High (Major)", f"project = {KEY} AND issuetype = Bug AND priority = High ORDER BY created ASC",
     "Các bug mức High (Major) cần ưu tiên xử lý"),
    ("TXNS - BUG Mức High & Medium",
     f"project = {KEY} AND issuetype = Bug AND priority in (High, Medium) ORDER BY priority DESC, created ASC",
     "Các bug mức High (Major) và Medium (Minor)"),
    ("TXNS - Story Yêu cầu (UC)", f"project = {KEY} AND issuetype = Story ORDER BY key ASC",
     "25 Story theo UC của SRS + 1 Story CHUNG"),
]


@dataclass(frozen=True)
class GadgetSpec:
    col: int
    row: int
    title: str
    ref: str
    forge: bool
    color: str = "blue"
    prefs: dict[str, str] | None = None
    zephyr_tester: bool = False
    zephyr_effort: bool = False
    zephyr_period: str = "MONTH"
    zephyr_desc: str = ""


def project_id() -> str:
    return str(jira("GET", f"/rest/api/3/project/{KEY}")["id"])


def zephyr_conditions(proj_id: int) -> dict:
    def last_res(alias: str) -> dict:
        return {"field": "onlyLastTestResult", "comparisonOperator": "IS", "alias": alias, "value": {"id": True}}

    date_cond = {"field": "executionDate", "comparisonOperator": "between", "alias": "testResult"}

    def scoped(alias: str, key: str, field: str, extra: dict | None = None) -> dict:
        cond = {"field": field, "comparisonOperator": "IN", "alias": alias, **(extra or {})}
        return {key: cond, "testResultExecutionDateCondition": date_cond, "lastTestResultCondition": last_res(alias)}

    jql = {"field": "favoriteFilter", "alias": "issue", "queryLanguage": "JQL"}
    return {
        "filterByOption": "FILTER_BY_NONE",
        "projectCondition": {
            "field": "projectId", "comparisonOperator": "IN", "alias": "testResult",
            "value": [{"id": KEY, "name": PROJ_NAME, "projectId": proj_id}],
        },
        "noneCondition": {"testResultExecutionDateCondition": date_cond, "lastTestResultCondition": last_res("testCase")},
        "testRunCondition": scoped("testRun", "testRunKeyCondition", "key"),
        "testPlanCondition": scoped("testPlan", "testPlanKeyCondition", "key"),
        "iterationCondition": scoped("testRun", "testRunIterationCondition", "iterationName"),
        "versionCondition": scoped("testRun", "testRunVersionCondition", "versionId"),
        "folderCondition": scoped("testCase", "testCaseFolderCondition", "folderName", {"options": {}}),
        "issueCondition": {"favoriteFilterCondition": jql, "lastTestResultCondition": last_res("testCase")},
        "epicCondition": {"favoriteFilterCondition": {**jql, "alias": "epic"}, "lastTestResultCondition": last_res("testCase")},
        "customCondition": {
            "testCaseConditions": [], "testRunConditions": [], "testPlanConditions": [], "testResultConditions": [],
            "lastTestResultCondition": last_res("testCase"),
        },
        "traceabilityCustomTreeCondition": {"lastTestResultCondition": last_res("testCase")},
    }


def zephyr_props(proj_id: int, tester: bool, effort: bool, period: str = "MONTH", desc: str = "") -> dict[str, object]:
    cond = zephyr_conditions(proj_id)
    settings = {} if effort else {
        "displayUnit": "COUNT", "traceabilityReportOption": "COVERAGE_TEST_CASES",
        "traceabilityTreeOption": "COVERAGE_TEST_CASES", "traceabilityCustomTreeDisplayOption": "CONDENSED",
        "traceabilityMatrixOption": "COVERAGE_TEST_CASES", "period": period, "scorecardOption": "EXECUTION_RESULTS",
    }
    extra = {"tester": "ASSIGNED_TO"} if tester else {}
    info = {"description": desc}
    enc = lambda obj: urllib.parse.quote(json.dumps(obj, separators=(",", ":")), safe="")  # noqa: E731
    return {
        "conditions": cond, "settings": settings, "extraParams": extra, "gadgetInfo": info,
        "isConfigured": True, "refreshInterval": True,
        "config": {
            "conditions": enc(cond), "settings": enc(settings), "extraParams": enc(extra),
            "refreshInterval": "true", "isConfigured": True, "gadgetInfo": enc(info),
        },
    }


def gadget_plan(fids: dict[str, str]) -> list[GadgetSpec]:
    f_all = f"filter-{fids['TXNS - BUG Tất cả']}"
    f_high = f"filter-{fids['TXNS - BUG Mức High (Major)']}"
    return [
        # Tầng 1: Tiến độ & bảng điểm tổng quan
        GadgetSpec(0, 0, "Zephyr – Tiến độ thực thi Vòng 1 (391 ca)",
                   G_ZEPHYR + "test-execution-results-progress", True, color="purple",
                   zephyr_desc="190 Pass · 71 Fail · 130 Not Executed (22 không chạy + 108 ca tay tạm bỏ qua)"),
        GadgetSpec(1, 0, "Zephyr – Bảng điểm chất lượng Cycle TXNS-R1",
                   G_ZEPHYR + "test-execution-scorecard-by-test-cycle", True, color="green",
                   zephyr_desc="Tổng hợp KPI vòng 1 app mobile truyXuatNongSan (SUT 0f65843)"),
        # Tầng 2: Rủi ro & quyết định phát hành
        GadgetSpec(0, 1, "5 Bug mức High (Major) chặn phát hành",
                   G_JIRA + "filter-results-gadget/gadgets/filter-results-gadget.xml", False, color="red",
                   prefs={"filterId": f_high, "num": "10", "columnNames": "issuekey|summary|components|assignee"}),
        GadgetSpec(1, 1, "Phân bổ 56 Bug theo Mức độ (Priority = Severity)",
                   G_JIRA + "pie-chart-gadget/gadgets/piechart-gadget.xml", False, color="red",
                   prefs={"projectOrFilterId": f_all, "statType": "priorities"}),
        # Tầng 3: Sức khỏe & mật độ lỗi theo 6 Module (Component)
        GadgetSpec(0, 2, "Zephyr – Kết quả thực thi theo 6 Khu vực (Component)",
                   G_ZEPHYR + "test-execution-results-by-component", True, color="cyan",
                   zephyr_desc="So sánh Pass / Fail / Not Executed tách bạch trên đúng 6 khu chức năng"),
        GadgetSpec(1, 2, "Ma trận Bug theo Khu vực (Component) × Mức độ",
                   G_JIRA + "two-dimensional-stats-gadget/gadgets/two-dimensional-stats-gadget.xml", False,
                   color="yellow", prefs={"filterId": f_all, "xstattype": "priorities", "ystattype": "components",
                                          "sortBy": "total", "sortDirection": "desc", "showTotals": "true",
                                          "numberToShow": "10"}),
        # Tầng 4: Truy vết 25 UC + CHUNG & vận tốc chạy theo ngày
        GadgetSpec(0, 3, "Zephyr – Kết quả theo Độ phủ 25 UC + CHUNG",
                   G_ZEPHYR + "test-execution-results-by-coverage", True, color="cyan",
                   zephyr_desc="Truy vết trực tiếp 391 test case tới 26 Story yêu cầu SRS (TXNS-1..26)"),
        GadgetSpec(1, 3, "Zephyr – Tiến độ thực thi tích lũy theo ngày (08–13/12)",
                   G_ZEPHYR + "test-execution-results-overtime-accumulated", True, color="blue",
                   zephyr_period="DAY", zephyr_desc="Tốc độ thực thi 261 ca tự động Maestro trong 6 ngày"),
        # Tầng 5: Độ ưu tiên Test Case & Kết quả theo Thành viên
        GadgetSpec(0, 4, "Zephyr – Kết quả theo Độ ưu tiên Test Case",
                   G_ZEPHYR + "test-execution-results-by-priority", True, color="purple",
                   zephyr_desc="So sánh tỷ lệ Pass/Fail ở nhóm test case High, Normal, Low"),
        GadgetSpec(1, 4, "Zephyr – Kết quả thực thi theo Thành viên",
                   G_ZEPHYR + "test-execution-results-by-tester", True, color="green", zephyr_tester=True,
                   zephyr_desc="Phân bổ theo owner khu vực (máy chạy tự động Maestro ghi executedById = owner)"),
        # Tầng 6: Năng suất Bug & Effort theo Thành viên
        GadgetSpec(0, 5, "Ma trận Bug theo Thành viên × Mức độ",
                   G_JIRA + "two-dimensional-stats-gadget/gadgets/two-dimensional-stats-gadget.xml", False,
                   color="yellow", prefs={"filterId": f_all, "xstattype": "priorities", "ystattype": "assignees",
                                          "sortBy": "total", "sortDirection": "desc", "showTotals": "true",
                                          "numberToShow": "10"}),
        GadgetSpec(1, 5, "Zephyr – Effort theo Thành viên (Ước lượng vs Thực tế)",
                   G_ZEPHYR + "test-execution-effort-by-tester", True, color="blue",
                   zephyr_tester=True, zephyr_effort=True),
        # Tầng 7: Danh mục 56 Bug (phân trang) & Effort tổng quan
        GadgetSpec(0, 6, "Danh sách 56 Bug Vòng 1 (phân trang 15 dòng)",
                   G_JIRA + "filter-results-gadget/gadgets/filter-results-gadget.xml", False, color="gray",
                   prefs={"filterId": f_all, "num": "15",
                          "columnNames": "issuekey|summary|priority|components|assignee"}),
        GadgetSpec(1, 6, "Zephyr – Effort tổng quan (Ước lượng vs Thực tế)",
                   G_ZEPHYR + "test-execution-effort-overall", True, color="blue", zephyr_effort=True),
    ]


def existing_filters() -> dict[str, dict]:
    found: dict[str, dict] = {}
    start = 0
    while True:
        r = jira("GET", f"/rest/api/3/filter/search?expand=jql,sharePermissions&maxResults=100&startAt={start}")
        for f in r.get("values", []):
            found[f["name"]] = f
        if r.get("isLast", True) or not r.get("values"):
            return found
        start += len(r["values"])


def ensure_filters(proj_id: str, write: bool) -> dict[str, str]:
    have = existing_filters()
    share = [{"type": "project", "project": {"id": proj_id}}]
    ids: dict[str, str] = {}
    for name, jql, desc in FILTERS:
        if name in have:
            fid = str(have[name]["id"])
            if write:
                jira("PUT", f"/rest/api/3/filter/{fid}", {"name": name, "jql": jql, "description": desc,
                                                          "sharePermissions": share})
            ids[name] = fid
        elif write:
            r = jira("POST", "/rest/api/3/filter", {"name": name, "jql": jql, "description": desc,
                                                    "sharePermissions": share})
            ids[name] = str(r["id"])
    return ids


def find_dashboard() -> dict | None:
    q = urllib.parse.quote(DASH_NAME)
    r = jira("GET", f"/rest/api/3/dashboard/search?dashboardName={q}&maxResults=50")
    exact = [d for d in r.get("values", []) if d["name"] == DASH_NAME]
    if len(exact) > 1:
        sys.exit(f"Có {len(exact)} dashboard trùng tên '{DASH_NAME}': {[d['id'] for d in exact]}")
    return exact[0] if exact else None


def ensure_dashboard(proj_id: str, write: bool) -> str | None:
    d = find_dashboard()
    if d:
        return str(d["id"])
    if not write:
        return None
    share = [{"type": "project", "project": {"id": proj_id}}]
    r = jira("POST", "/rest/api/3/dashboard", {
        "name": DASH_NAME, "description": DASH_DESC, "sharePermissions": share, "editPermissions": [],
    })
    return str(r["id"])


def configure_gadgets(dash_id: str, proj_id: int, plan: list[GadgetSpec]) -> list[dict]:
    cur = jira("GET", f"/rest/api/3/dashboard/{dash_id}/gadget").get("gadgets", [])
    for g in cur:
        jira("DELETE", f"/rest/api/3/dashboard/{dash_id}/gadget/{g['id']}")
    out = []
    for s in plan:
        body = {"title": s.title, "color": s.color, "position": {"column": s.col, "row": s.row}}
        body["moduleKey" if s.forge else "uri"] = s.ref
        g = jira("POST", f"/rest/api/3/dashboard/{dash_id}/gadget", body)
        gid = g["id"]
        if s.forge:
            for k, v in zephyr_props(proj_id, s.zephyr_tester, s.zephyr_effort, s.zephyr_period, s.zephyr_desc).items():
                jira("PUT", f"/rest/api/3/dashboard/{dash_id}/items/{gid}/properties/{k}", v)
        elif s.prefs:
            up = {f"up_{k}": v for k, v in {**s.prefs, "isConfigured": "true", "refresh": "false"}.items()}
            jira("PUT", f"/rest/dashboards/1.0/{dash_id}/gadget/{gid}/prefs", up)
        out.append({"id": gid, "title": s.title, "col": s.col, "row": s.row, "color": s.color, "forge": s.forge})
        print(f"  [{s.col},{s.row}] {s.color:6s} {gid} {s.title}", flush=True)
    return out


def kiem(proj_id: int) -> list[str]:
    errs: list[str] = []
    have_f = existing_filters()
    fids: dict[str, str] = {}
    for name, jql, _ in FILTERS:
        if name not in have_f:
            errs.append(f"Thiếu filter '{name}'")
        else:
            fids[name] = str(have_f[name]["id"])
            if have_f[name].get("jql") != jql:
                errs.append(f"Filter '{name}' sai JQL")
    d = find_dashboard()
    if d is None:
        return errs + [f"Chưa có dashboard '{DASH_NAME}'"]
    dash_id = str(d["id"])
    cur = {g["title"]: g for g in jira("GET", f"/rest/api/3/dashboard/{dash_id}/gadget").get("gadgets", [])}
    if len(fids) < len(FILTERS):
        return errs
    plan = gadget_plan(fids)
    for s in plan:
        g = cur.pop(s.title, None)
        if g is None:
            errs.append(f"Thiếu gadget '{s.title}'")
            continue
        gid = g["id"]
        if s.forge:
            cfg = jira("GET", f"/rest/api/3/dashboard/{dash_id}/items/{gid}/properties/isConfigured")["value"]
            cond = jira("GET", f"/rest/api/3/dashboard/{dash_id}/items/{gid}/properties/conditions")["value"]
            pids = [v.get("projectId") for v in cond.get("projectCondition", {}).get("value", [])]
            if cfg is not True or pids != [proj_id]:
                errs.append(f"Gadget Zephyr '{s.title}' ({gid}) cấu hình sai: configured={cfg}, projects={pids}")
        else:
            cfg = jira("GET", f"/rest/api/3/dashboard/{dash_id}/items/{gid}/properties/config")["value"]
            if str(cfg.get("isConfigured")).lower() != "true":
                errs.append(f"Gadget Jira '{s.title}' ({gid}) chưa isConfigured")
            for k, v in (s.prefs or {}).items():
                if cfg.get(k) != v:
                    errs.append(f"Gadget Jira '{s.title}' ({gid}) {k}={cfg.get(k)!r}, cần {v!r}")
    errs += [f"Gadget thừa: {t}" for t in cur]
    return errs


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kiem", action="store_true", help="chỉ đối chiếu, không ghi")
    a = ap.parse_args()
    pid = project_id()
    if not a.kiem:
        fids = ensure_filters(pid, write=True)
        for name, fid in fids.items():
            cnt = jira("POST", "/rest/api/3/search/approximate-count",
                       {"jql": dict((n, j) for n, j, _ in FILTERS)[name].split(" ORDER BY")[0]})["count"]
            print(f"Filter {fid}: {name} ({cnt} issue)", flush=True)
        dash_id = ensure_dashboard(pid, write=True)
        print(f"Dashboard {dash_id}: {SITE}/jira/dashboards/{dash_id}", flush=True)
        gadgets = configure_gadgets(dash_id, int(pid), gadget_plan(fids))
        DASH_FILE.write_text(json.dumps({
            "id": dash_id, "name": DASH_NAME, "url": f"{SITE}/jira/dashboards/{dash_id}",
            "project_id": pid, "filters": fids, "gadgets": gadgets,
        }, ensure_ascii=False, indent=2) + "\n")
    errs = kiem(int(pid))
    for e in errs:
        print("LỆCH", e)
    d = find_dashboard()
    url = f"{SITE}/jira/dashboards/{d['id']}" if d else None
    print(f"Dashboard TXNS: {url}, {len(errs)} chỗ lệch.")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
