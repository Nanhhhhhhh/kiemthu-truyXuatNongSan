#!/usr/bin/env python3
"""Dựng bộ lọc Jira và Dashboard riêng cho project TXNS (gồm cả cấu hình gadget Zephyr). Chạy lại an toàn.

- Không đụng dashboard cũ của bài trước (id 10001 của ORAN+UMED).
- Tạo/cập nhật 4 bộ lọc lưu trên Jira, chia sẻ cho project TXNS (id 10003).
- Tạo/cập nhật Dashboard `TXNS – Dashboard Kiểm thử App Mobile truyXuatNongSan` với 11 gadget:
  - 6 gadget Jira: Pie Status, Pie Priority(=Severity), 2D Assignee×Priority, Pie Assignee,
    Filter Results (Bug High), Filter Results (toàn bộ 56 Bug, đặt dưới cùng).
  - 5 gadget Zephyr: Tổng quan kết quả, Kết quả theo Test Cycle, Kết quả theo Tester,
    Effort theo Tester, Effort tổng quan — cấu hình thẳng bằng Dashboard Item Properties cho TXNS.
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
    prefs: dict[str, str] | None = None
    zephyr_tester: bool = False
    zephyr_effort: bool = False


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


def zephyr_props(proj_id: int, tester: bool, effort: bool) -> dict[str, object]:
    cond = zephyr_conditions(proj_id)
    settings = {} if effort else {
        "displayUnit": "COUNT", "traceabilityReportOption": "COVERAGE_TEST_CASES",
        "traceabilityTreeOption": "COVERAGE_TEST_CASES", "traceabilityCustomTreeDisplayOption": "CONDENSED",
        "traceabilityMatrixOption": "COVERAGE_TEST_CASES", "period": "MONTH", "scorecardOption": "EXECUTION_RESULTS",
    }
    extra = {"tester": "ASSIGNED_TO"} if tester else {}
    info = {"description": ""}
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
        GadgetSpec(0, 0, "Bug theo trạng thái (Status)", G_JIRA + "pie-chart-gadget/gadgets/piechart-gadget.xml",
                   False, {"projectOrFilterId": f_all, "statType": "statuses"}),
        GadgetSpec(1, 0, "Bug theo mức độ (Priority = Severity)", G_JIRA + "pie-chart-gadget/gadgets/piechart-gadget.xml",
                   False, {"projectOrFilterId": f_all, "statType": "priorities"}),
        GadgetSpec(0, 1, "Bug theo thành viên × mức độ",
                   G_JIRA + "two-dimensional-stats-gadget/gadgets/two-dimensional-stats-gadget.xml", False,
                   {"filterId": f_all, "xstattype": "priorities", "ystattype": "assignees", "sortBy": "natural",
                    "sortDirection": "asc", "showTotals": "true", "numberToShow": "15"}),
        GadgetSpec(1, 1, "Bug theo thành viên (Assignee)", G_JIRA + "pie-chart-gadget/gadgets/piechart-gadget.xml",
                   False, {"projectOrFilterId": f_all, "statType": "assignees"}),
        GadgetSpec(0, 2, "Zephyr – Kết quả thực thi tổng quan", G_ZEPHYR + "test-execution-results-overall", True),
        GadgetSpec(1, 2, "Zephyr – Kết quả thực thi theo Test Cycle",
                   G_ZEPHYR + "test-execution-results-by-test-cycle", True),
        GadgetSpec(0, 3, "Zephyr – Kết quả thực thi theo Tester", G_ZEPHYR + "test-execution-results-by-tester",
                   True, zephyr_tester=True),
        GadgetSpec(1, 3, "Zephyr – Effort theo Tester (ước lượng vs thực tế)",
                   G_ZEPHYR + "test-execution-effort-by-tester", True, zephyr_tester=True, zephyr_effort=True),
        GadgetSpec(0, 4, "Zephyr – Effort tổng quan (ước lượng vs thực tế)",
                   G_ZEPHYR + "test-execution-effort-overall", True, zephyr_effort=True),
        GadgetSpec(1, 4, "Bug mức High (Major) cần ưu tiên",
                   G_JIRA + "filter-results-gadget/gadgets/filter-results-gadget.xml", False,
                   {"filterId": f_high, "num": "15",
                    "columnNames": "issuekey|summary|priority|status|assignee|labels"}),
        GadgetSpec(0, 5, "Danh sách toàn bộ Bug Vòng 1",
                   G_JIRA + "filter-results-gadget/gadgets/filter-results-gadget.xml", False,
                   {"filterId": f_all, "num": "60",
                    "columnNames": "issuekey|summary|priority|status|assignee|labels"}),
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
        body = {"title": s.title, "color": "blue", "position": {"column": s.col, "row": s.row}}
        body["moduleKey" if s.forge else "uri"] = s.ref
        g = jira("POST", f"/rest/api/3/dashboard/{dash_id}/gadget", body)
        gid = g["id"]
        if s.forge:
            for k, v in zephyr_props(proj_id, s.zephyr_tester, s.zephyr_effort).items():
                jira("PUT", f"/rest/api/3/dashboard/{dash_id}/items/{gid}/properties/{k}", v)
        elif s.prefs:
            up = {f"up_{k}": v for k, v in {**s.prefs, "isConfigured": "true", "refresh": "false"}.items()}
            jira("PUT", f"/rest/dashboards/1.0/{dash_id}/gadget/{gid}/prefs", up)
        out.append({"id": gid, "title": s.title, "col": s.col, "row": s.row, "forge": s.forge})
        print(f"  [{s.col},{s.row}] {gid} {s.title}", flush=True)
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
