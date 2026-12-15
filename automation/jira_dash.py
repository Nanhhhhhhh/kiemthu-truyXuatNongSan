#!/usr/bin/env python3
"""Dựng bộ lọc Jira và Dashboard TXNS (layout BA, 13 gadget Jira + Zephyr). Chạy: jira_dash.py [--kiem]."""
import argparse
import json
import sys
import urllib.parse
from collections import Counter, defaultdict
from dataclasses import dataclass

import yaml

from atl import CFG, ROOT, SITE, HTTPError, jira
from testcase import load_cases
from zephyr_import import estimate_ms

KEY, PROJ_NAME = CFG["project"]["key"], CFG["project"]["name"]
DASH_NAME = "TXNS – Dashboard Kiểm thử App Mobile truyXuatNongSan"
DASH_LAYOUT, CYCLE_KEY, DASH_DESC_MAX = "BA", "TXNS-R1", 255
DASH_FILE = ROOT / "automation/jira_dash.json"
G_JIRA = "rest/gadgets/1.0/g/com.atlassian.jira.gadgets:"
G_ZEPHYR = "com.atlassian.forge:ari:cloud:ecosystem::extension/3feb7ced-1450-4676-aded-099c99bf534b/2baaeb69-15ac-4955-8eb6-e346aa1567aa/static/"
JIRA_FILTER = "filter-results-gadget/gadgets/filter-results-gadget.xml"
JIRA_2D = "two-dimensional-stats-gadget/gadgets/two-dimensional-stats-gadget.xml"


@dataclass(frozen=True)
class FilterSpec:
    name: str
    jql: str
    description: str

@dataclass(frozen=True)
class DashSummary:
    n_tc: int
    pass_n: int
    fail_n: int
    ne_n: int
    auto_n: int
    tay_n: int
    khong_chay_n: int
    bugs_total: int
    bugs_high: int
    bugs_medium: int
    bugs_low: int
    est_ms: int
    act_ms: int
    @property
    def executed_n(self) -> int: return self.pass_n + self.fail_n
    @property
    def pass_rate_run(self) -> float: return self.pass_n * 100 / self.executed_n if self.executed_n else 0.0
    @property
    def pass_rate_all(self) -> float: return self.pass_n * 100 / self.n_tc if self.n_tc else 0.0
    @property
    def est_hrs(self) -> float: return self.est_ms / 3_600_000
    @property
    def act_hrs(self) -> float: return self.act_ms / 3_600_000
    @property
    def verdict(self) -> str: return "CHƯA ĐẠT (No-Go)" if self.bugs_high > 0 else "ĐẠT (Go)"

@dataclass(frozen=True)
class _Gadget:
    col: int
    row: int
    title: str
    color: str

@dataclass(frozen=True)
class JiraGadget(_Gadget):
    uri_path: str
    prefs: dict[str, str]
    @property
    def ref(self) -> str: return G_JIRA + self.uri_path

@dataclass(frozen=True)
class ZephyrGadget(_Gadget):
    key: str
    desc: str
    tester: bool = False
    effort: bool = False
    period: str = "MONTH"
    @property
    def ref(self) -> str: return G_ZEPHYR + self.key

GadgetSpec = JiraGadget | ZephyrGadget

FILTERS: list[FilterSpec] = [
    FilterSpec("TXNS - BUG Tất cả", f"project = {KEY} AND issuetype = Bug ORDER BY priority DESC, key ASC", "Toàn bộ bug Vòng 1 của app mobile truyXuatNongSan"),
    FilterSpec("TXNS - BUG Mức High (Major)", f"project = {KEY} AND issuetype = Bug AND priority = High ORDER BY key ASC", "Các bug mức High (Major) cần ưu tiên xử lý"),
    FilterSpec("TXNS - BUG Mức High & Medium", f"project = {KEY} AND issuetype = Bug AND priority in (High, Medium) ORDER BY priority DESC, key ASC", "Các bug mức High (Major) và Medium (Minor)"),
    FilterSpec("TXNS - Story Yêu cầu (UC)", f"project = {KEY} AND issuetype = Story ORDER BY key ASC", "25 Story theo UC của SRS + 1 Story CHUNG"),
]


def fmt_vi(val: float) -> str:
    return f"{val:,.1f}".replace(",", "_").replace(".", ",").replace("_", ".")

def load_summary() -> DashSummary:
    cases = load_cases()
    kq = json.loads((ROOT / "results/vong1_execution.json").read_text())
    bugs = yaml.safe_load((ROOT / "results/bugs.yaml").read_text())
    st = Counter("Not Executed" if c["thuc_thi"] == "tay" else kq[c["ma"]]["status"] for _, _, c in cases)
    modes, prio = Counter(c["thuc_thi"] for _, _, c in cases), Counter(b["priority"] for b in bugs.values())
    est_ms = sum(estimate_ms(c) for _, _, c in cases)
    act_ms = sum(int(kq[c["ma"]]["sec"]) * 1000 for _, _, c in cases if c["thuc_thi"] != "tay" and kq[c["ma"]]["status"] in ("Pass", "Fail"))
    return DashSummary(len(cases), st["Pass"], st["Fail"], st["Not Executed"], modes["tu-dong"], modes["tay"], modes["khong-chay"], len(bugs), prio["High"], prio["Medium"], prio["Low"], est_ms, act_ms)

def dash_description(s: DashSummary) -> str:
    desc = (f"Vòng 1 (Cycle {CYCLE_KEY}, SUT {CFG['sut']['commit']}): {s.verdict}, còn {s.bugs_high} Bug High chặn phát hành. "
            f"{s.n_tc} test case: {s.pass_n} Pass ({fmt_vi(s.pass_rate_run)}% trên {s.executed_n} ca chạy), {s.fail_n} Fail, {s.ne_n} Not Executed. "
            f"{s.bugs_total} Bug (Priority = Severity: {s.bugs_high} High, {s.bugs_medium} Medium, {s.bugs_low} Low).")
    if len(desc) > DASH_DESC_MAX:
        raise ValueError(f"Mô tả dashboard dài {len(desc)} ký tự, vượt giới hạn {DASH_DESC_MAX} của Jira.")
    return desc


def zephyr_conditions(proj_id: int) -> dict:
    def lr(a: str) -> dict: return {"field": "onlyLastTestResult", "comparisonOperator": "IS", "alias": a, "value": {"id": True}}
    dc = {"field": "executionDate", "comparisonOperator": "between", "alias": "testResult"}
    jql = {"field": "favoriteFilter", "alias": "issue", "queryLanguage": "JQL"}
    scoped = [("testRunCondition", "testRun", "testRunKeyCondition", "key", {}), ("testPlanCondition", "testPlan", "testPlanKeyCondition", "key", {}),
              ("iterationCondition", "testRun", "testRunIterationCondition", "iterationName", {}), ("versionCondition", "testRun", "testRunVersionCondition", "versionId", {}),
              ("folderCondition", "testCase", "testCaseFolderCondition", "folderName", {"options": {}})]
    return {
        "filterByOption": "FILTER_BY_NONE",
        "projectCondition": {"field": "projectId", "comparisonOperator": "IN", "alias": "testResult", "value": [{"id": KEY, "name": PROJ_NAME, "projectId": proj_id}]},
        "noneCondition": {"testResultExecutionDateCondition": dc, "lastTestResultCondition": lr("testCase")},
        **{n: {k: {"field": f, "comparisonOperator": "IN", "alias": a, **ex}, "testResultExecutionDateCondition": dc, "lastTestResultCondition": lr(a)} for n, a, k, f, ex in scoped},
        "issueCondition": {"favoriteFilterCondition": jql, "lastTestResultCondition": lr("testCase")},
        "epicCondition": {"favoriteFilterCondition": {**jql, "alias": "epic"}, "lastTestResultCondition": lr("testCase")},
        "customCondition": {f"{k}Conditions": [] for k in ("testCase", "testRun", "testPlan", "testResult")} | {"lastTestResultCondition": lr("testCase")},
        "traceabilityCustomTreeCondition": {"lastTestResultCondition": lr("testCase")},
    }

def zephyr_props(proj_id: int, spec: ZephyrGadget) -> dict[str, object]:
    cond = zephyr_conditions(proj_id)
    settings = {} if spec.effort else {"displayUnit": "COUNT", "traceabilityReportOption": "COVERAGE_TEST_CASES", "traceabilityTreeOption": "COVERAGE_TEST_CASES",
                                       "traceabilityCustomTreeDisplayOption": "CONDENSED", "traceabilityMatrixOption": "COVERAGE_TEST_CASES", "period": spec.period, "scorecardOption": "EXECUTION_RESULTS"}
    extra, info = ({"tester": "ASSIGNED_TO"} if spec.tester else {}), {"description": spec.desc}
    def enc(obj: object) -> str: return urllib.parse.quote(json.dumps(obj, separators=(",", ":")), safe="")
    return {"conditions": cond, "settings": settings, "extraParams": extra, "gadgetInfo": info, "isConfigured": True, "refreshInterval": True,
            "config": {"conditions": enc(cond), "settings": enc(settings), "extraParams": enc(extra), "refreshInterval": "true", "isConfigured": True, "gadgetInfo": enc(info)}}

def gadget_plan(fids: dict[str, str], s: DashSummary) -> list[GadgetSpec]:
    f_all, f_high = f"filter-{fids['TXNS - BUG Tất cả']}", f"filter-{fids['TXNS - BUG Mức High (Major)']}"
    def two_dim(ystat: str) -> dict[str, str]:
        return {"filterId": f_all, "xstattype": "priorities", "ystattype": ystat, "sortBy": "total", "sortDirection": "desc", "showTotals": "true", "numberToShow": "10"}
    return [
        ZephyrGadget(0, 0, f"Tổng quan · Bảng điểm chất lượng Cycle {CYCLE_KEY}", "blue", "test-execution-scorecard-by-test-cycle",
                     f"Đánh giá: {s.verdict} · {s.bugs_high} Bug High chặn phát hành · {s.pass_n}/{s.executed_n} ca đạt ({fmt_vi(s.pass_rate_run)}%) · SUT {CFG['sut']['commit']}"),
        JiraGadget(0, 1, "Rủi ro · Bug mức High (Major) chặn phát hành", "red", JIRA_FILTER, {"filterId": f_high, "num": "10", "columnNames": "issuekey|summary|components|assignee|status"}),
        ZephyrGadget(0, 2, "Khu vực · Kết quả thực thi theo 6 Component", "blue", "test-execution-results-by-component", f"Tách bạch Pass / Fail / Not Executed trên 6 module chức năng ({s.n_tc} test case Vòng 1)"),
        JiraGadget(0, 3, "Rủi ro · Ma trận Bug theo Khu vực × Mức độ", "red", JIRA_2D, two_dim("components")),
        ZephyrGadget(0, 4, "Độ phủ · Truy vết kết quả 25 UC + CHUNG", "blue", "test-execution-results-by-coverage", f"Ánh xạ {s.n_tc} test case tới 26 Story yêu cầu SRS (TXNS-1..26)"),
        JiraGadget(0, 5, "Tra cứu · Toàn bộ Bug Vòng 1 (ưu tiên High → Low)", "gray", JIRA_FILTER, {"filterId": f_all, "num": "10", "columnNames": "priority|issuekey|summary|components|assignee|status"}),
        ZephyrGadget(1, 0, "Tổng quan · Tiến độ thực thi Vòng 1", "blue", "test-execution-results-progress", f"{s.pass_n} Pass ({fmt_vi(s.pass_rate_all)}%) · {s.fail_n} Fail · {s.ne_n} Not Executed ({s.khong_chay_n} không chạy + {s.tay_n} ca tay)"),
        JiraGadget(1, 1, "Rủi ro · Phân bổ Bug theo Mức độ (Priority = Severity)", "red", "pie-chart-gadget/gadgets/piechart-gadget.xml", {"projectOrFilterId": f_all, "statType": "priorities"}),
        ZephyrGadget(1, 2, "Tiến độ · Hoàn thành thực thi theo ngày (08–13/12)", "blue", "test-execution-results-overtime-completed", f"Tiến độ hoàn thành {s.executed_n} ca tự động Maestro trên tổng {s.n_tc} ca (không tính {s.ne_n} ca Not Executed)", period="DAY"),
        ZephyrGadget(1, 3, "Chất lượng · Kết quả theo Độ ưu tiên Test Case", "blue", "test-execution-results-by-priority", "So sánh tỷ lệ Pass / Fail theo độ ưu tiên test case (High, Normal, Low)"),
        ZephyrGadget(1, 4, "Thành viên · Kết quả thực thi theo Owner", "blue", "test-execution-results-by-tester", f"Phân bổ {s.n_tc} ca theo 4 thành viên phụ trách khu vực (Maestro ghi executedById = owner)", tester=True),
        JiraGadget(1, 5, "Thành viên · Ma trận Bug theo Thành viên × Mức độ", "gray", JIRA_2D, two_dim("assignees")),
        ZephyrGadget(1, 6, "Thành viên · Effort Ước lượng vs Thực tế", "gray", "test-execution-effort-by-tester", f"Ước lượng thủ công {fmt_vi(s.est_hrs)} giờ ({s.n_tc} ca) vs thời gian máy Maestro {fmt_vi(s.act_hrs)} giờ ({s.executed_n} ca tự động)", tester=True, effort=True),
    ]


def existing_filters() -> dict[str, dict]:
    found, start = {}, 0
    while True:
        r = jira("GET", f"/rest/api/3/filter/search?expand=jql,sharePermissions&maxResults=100&startAt={start}")
        vals = r.get("values", [])
        found.update({f["name"]: f for f in vals})
        if r.get("isLast", True) or not vals:
            return found
        start += len(vals)

def ensure_filters(proj_id: str, write: bool) -> dict[str, str]:
    have, share, ids = existing_filters(), [{"type": "project", "project": {"id": proj_id}}], {}
    for f in FILTERS:
        body = {"name": f.name, "jql": f.jql, "description": f.description, "sharePermissions": share}
        if f.name in have:
            ids[f.name] = str(have[f.name]["id"])
            if write:
                jira("PUT", f"/rest/api/3/filter/{ids[f.name]}", body)
        elif write:
            ids[f.name] = str(jira("POST", "/rest/api/3/filter", body)["id"])
    return ids

def find_dashboard() -> dict | None:
    r = jira("GET", f"/rest/api/3/dashboard/search?dashboardName={urllib.parse.quote(DASH_NAME)}&maxResults=50")
    exact = [d for d in r.get("values", []) if d["name"] == DASH_NAME]
    if len(exact) > 1:
        sys.exit(f"Có {len(exact)} dashboard trùng tên '{DASH_NAME}': {[d['id'] for d in exact]}")
    return exact[0] if exact else None

def ensure_dashboard(proj_id: str, desc: str, write: bool) -> str | None:
    d = find_dashboard()
    payload = {"name": DASH_NAME, "description": desc, "sharePermissions": [{"type": "project", "project": {"id": proj_id}}], "editPermissions": []}
    if d:
        if write:
            jira("PUT", f"/rest/api/3/dashboard/{d['id']}", payload)
        return str(d["id"])
    return str(jira("POST", "/rest/api/3/dashboard", payload)["id"]) if write else None

def configure_gadgets(dash_id: str, proj_id: int, plan: list[GadgetSpec]) -> list[dict]:
    for g in jira("GET", f"/rest/api/3/dashboard/{dash_id}/gadget").get("gadgets", []):
        jira("DELETE", f"/rest/api/3/dashboard/{dash_id}/gadget/{g['id']}")
    out: list[dict] = []
    for s in sorted(plan, key=lambda x: (x.col, x.row)):
        ref_key = "moduleKey" if isinstance(s, ZephyrGadget) else "uri"
        gid = jira("POST", f"/rest/api/3/dashboard/{dash_id}/gadget", {"title": s.title, "color": s.color, "position": {"column": s.col, "row": s.row}, ref_key: s.ref})["id"]
        if isinstance(s, ZephyrGadget):
            for k, v in zephyr_props(proj_id, s).items():
                jira("PUT", f"/rest/api/3/dashboard/{dash_id}/items/{gid}/properties/{k}", v)
        else:
            jira("PUT", f"/rest/dashboards/1.0/{dash_id}/gadget/{gid}/prefs", {f"up_{k}": v for k, v in {**s.prefs, "isConfigured": "true", "refresh": "false"}.items()})
        out.append({"id": gid, "title": s.title, "col": s.col, "row": s.row, "color": s.color, "forge": isinstance(s, ZephyrGadget)})
        print(f"  [{s.col},{s.row}] {s.color:4s} {gid} {s.title}", flush=True)
    jira("PUT", f"/rest/dashboards/1.0/{dash_id}/layout", {"layout": DASH_LAYOUT, "0": [str(g["id"]) for g in out if g["col"] == 0], "1": [str(g["id"]) for g in out if g["col"] == 1]})
    return out


def item_prop(dash_id: str, gid: int, key: str) -> object:
    try:
        return jira("GET", f"/rest/api/3/dashboard/{dash_id}/items/{gid}/properties/{key}")["value"]
    except HTTPError as e:
        if e.status == 404:
            return None
        raise

def kiem(proj_id: int, summary: DashSummary) -> list[str]:
    errs, have_f, fids = [], existing_filters(), {}
    for f in FILTERS:
        if f.name not in have_f:
            errs.append(f"Thiếu filter '{f.name}'")
        else:
            fids[f.name] = str(have_f[f.name]["id"])
            if have_f[f.name].get("jql") != f.jql:
                errs.append(f"Filter '{f.name}' sai JQL")
    d = find_dashboard()
    if d is None:
        return errs + [f"Chưa có dashboard '{DASH_NAME}'"]
    dash_id = str(d["id"])
    if jira("GET", f"/rest/api/3/dashboard/{dash_id}").get("description") != dash_description(summary):
        errs.append("Mô tả dashboard chưa khớp số liệu Vòng 1 hiện tại")
    if (layout := jira("GET", f"/rest/dashboards/1.0/{dash_id}").get("layout")) != DASH_LAYOUT:
        errs.append(f"Layout dashboard là {layout!r}, cần {DASH_LAYOUT!r}")
    if len(fids) < len(FILTERS):
        return errs
    by_title: dict[str, list[dict]] = defaultdict(list)
    for g in jira("GET", f"/rest/api/3/dashboard/{dash_id}/gadget").get("gadgets", []):
        by_title[g.get("title", "")].append(g)
    for s in gadget_plan(fids, summary):
        if not by_title.get(s.title):
            errs.append(f"Thiếu gadget '{s.title}'")
            continue
        g = by_title[s.title].pop(0)
        gid, pos, ref_key = g["id"], g.get("position") or {}, ("moduleKey" if isinstance(s, ZephyrGadget) else "uri")
        errs += [f"Gadget '{s.title}' ({gid}) {lbl}={got!r}, cần {exp!r}" for lbl, got, exp in [
            ("màu", g.get("color"), s.color), ("vị trí", (pos.get("column"), pos.get("row")), (s.col, s.row)), (ref_key, g.get(ref_key), s.ref)
        ] if got != exp]
        if isinstance(s, ZephyrGadget):
            want = zephyr_props(proj_id, s)
            cfg, cond = item_prop(dash_id, gid, "isConfigured"), item_prop(dash_id, gid, "conditions")
            pids = [v.get("projectId") for v in (cond if isinstance(cond, dict) else {}).get("projectCondition", {}).get("value", [])]
            if cfg is not True or pids != [proj_id]:
                errs.append(f"Gadget Zephyr '{s.title}' ({gid}) cấu hình sai: configured={cfg}, projects={pids}")
            errs += [f"Gadget Zephyr '{s.title}' ({gid}) {p}={got!r}, cần {want[p]!r}"
                     for p in ("settings", "extraParams", "gadgetInfo") if (got := item_prop(dash_id, gid, p)) != want[p]]
        else:
            cfg = raw if isinstance(raw := item_prop(dash_id, gid, "config"), dict) else {}
            if str(cfg.get("isConfigured")).lower() != "true":
                errs.append(f"Gadget Jira '{s.title}' ({gid}) chưa isConfigured")
            errs += [f"Gadget Jira '{s.title}' ({gid}) {k}={cfg.get(k)!r}, cần {v!r}" for k, v in s.prefs.items() if cfg.get(k) != v]
    return errs + [f"Gadget thừa: {g.get('title')} ({g['id']})" for gs in by_title.values() for g in gs]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kiem", action="store_true", help="chỉ đối chiếu, không ghi")
    pid, summary = str(jira("GET", f"/rest/api/3/project/{KEY}")["id"]), load_summary()
    if not ap.parse_args().kiem:
        fids, jql_by_name = ensure_filters(pid, write=True), {f.name: f.jql for f in FILTERS}
        for name, fid in fids.items():
            cnt = jira("POST", "/rest/api/3/search/approximate-count", {"jql": jql_by_name[name].split(" ORDER BY")[0]})["count"]
            print(f"Filter {fid}: {name} ({cnt} issue)", flush=True)
        dash_id = ensure_dashboard(pid, dash_description(summary), write=True) or sys.exit(f"Không tạo được dashboard '{DASH_NAME}'")
        print(f"Dashboard {dash_id}: {SITE}/jira/dashboards/{dash_id}", flush=True)
        gadgets = configure_gadgets(dash_id, int(pid), gadget_plan(fids, summary))
        DASH_FILE.write_text(json.dumps({"id": dash_id, "name": DASH_NAME, "url": f"{SITE}/jira/dashboards/{dash_id}", "layout": DASH_LAYOUT, "project_id": pid, "filters": fids, "gadgets": gadgets}, ensure_ascii=False, indent=2) + "\n")
    errs = kiem(int(pid), summary)
    for e in errs:
        print("LỆCH", e)
    d = find_dashboard()
    print(f"Dashboard TXNS: {SITE}/jira/dashboards/{d['id']}, {len(errs)} chỗ lệch." if d else f"Dashboard TXNS: None, {len(errs)} chỗ lệch.")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
