#!/usr/bin/env python3
"""Đưa kết quả vòng 1 lên Zephyr Scale: một Test Cycle và đúng một execution cho mỗi ca trong 391 ca vòng 1.

Nguồn: testcases/*.yaml (owner, cách thực thi), results/vong1_execution.json (kết quả đã chạy thật),
automation/zephyr_keys.json (mã ca → khóa Zephyr), automation/bugs_jira.json (BUG-nn → issue Jira, do
automation/jira_bugs.py ghi; chưa có thì bỏ qua bước link và --kiem báo thiếu).

Bảng đích (`dich`) là nguồn duy nhất; lượt ghi và lượt kiểm cùng đọc nó:
  - ca `tu-dong`: Pass/Fail như đã chạy, executionTime = số giây đo thật, actualEndDate = lúc chạy lần cuối;
  - ca `khong-chay`: Not Executed kèm lý do đã ghi ở bước 5;
  - ca `tay`: Not Executed, lý do LY_DO_TAY (tạm bỏ qua theo quyết định 2026-12-13).
executedById = assignedToId = owner của ca (máy chạy tự động dùng một tài khoản; báo cáo ghi rõ điều này).
Ca Not Executed chỉ đặt assignedToId.

Chạy lại an toàn: tìm cycle theo tên; ca đã có execution thì chỉ sửa khi lệch trạng thái/người chạy; link bug
còn thiếu thì thêm. Execution được TẠO MỚI (không PUT ca chưa có) để kế thừa estimatedTime của test case.

Chạy: python3 automation/zephyr_exec.py          # ghi
      python3 automation/zephyr_exec.py --kiem   # chỉ đối chiếu, thoát 1 nếu lệch
"""
import argparse
import html
import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import yaml

from atl import CFG, ROOT, HTTPError, jira, zephyr, zephyr_all
from testcase import load_cases
from zephyr_import import estimate_ms

KEY = CFG["project"]["key"]
PLAN_NAME = "Kế hoạch kiểm thử app mobile truyXuatNongSan – Vòng 1"
CYCLE_NAME = "Vòng 1 - Kiểm thử app mobile (2026-12-08..13)"
CYCLE_OWNER = "Nam Anh"
CYCLE_START = "2026-12-08T01:00:00Z"  # 08:00 giờ Việt Nam, ngày bắt đầu chạy
CYCLE_END = "2026-12-15T10:00:00Z"  # 17:00 giờ Việt Nam, kết thúc kế hoạch (quyết định 11)
LY_DO_TAY = "Tạm bỏ qua ca chạy tay trong đợt chạy vòng 1 (chỉ thực thi bộ tự động 261 ca)."
PLAN_MUC_TIEU = """KẾ HOẠCH KIỂM THỬ APP MOBILE truyXuatNongSan – VÒNG 1

1. Mục tiêu: đánh giá app mobile có sẵn sàng phát hành không, lấy SRS (docs/srs/srs.md) làm thước đo; ra danh sách bug có bằng chứng.
2. Phạm vi trong: toàn bộ apps/mobile (78 màn), 25 UC và nhóm chung/phi chức năng; SUT ghim commit 0f65843; 391 test case.
3. Ngoài phạm vi: web quản trị; iOS (chưa có simulator); các mục SRS đã được duyệt "Bỏ" trên mobile.
4. Cách tiếp cận: kiểm thử hộp đen theo SRS với các loại Positive, Negative, Boundary, Permission, Security, Network, Usability, Compatibility, Performance. 261 ca tự động bằng Maestro, 108 ca chạy tay, 22 ca không chạy được (ghi lý do).
5. Môi trường: Android 11 emulator Pixel_API_30, Expo Go; backend và CSDL cô lập, dữ liệu seed + demo-data.mjs; quản lý trên Jira + Zephyr Scale.
6. Phân công: Bá Bách – CK-XT; Đoàn Huy – NH, SX; Hoàng Nam – QL; Nam Anh – QT-NT, CHUNG.
7. Lịch: thiết kế test case, dựng Jira/Zephyr 08/12/2026; Vòng 1 (Cycle TXNS-R1) chạy 08–13/12/2026; tổng hợp báo cáo 14–15/12/2026.
8. Tiêu chí bắt đầu / dừng: bắt đầu khi test case đã Approved và môi trường kiểm đạt. Dừng vòng 1 khi mọi ca tự động có kết quả, mọi ca Fail đã phân loại và gắn bug, mọi ca Not Executed có lý do. Phát hành khi không còn bug High mở.
9. Rủi ro và cách đỡ: giới hạn tần suất của backend (OTP, sai mật khẩu, báo tem giả) gây Fail giả – xếp thứ tự ca; bản đồ cần Google Maps API key; dữ liệu mẫu phải nạp sau 08:30.
10. Sản phẩm bàn giao: 391 test case, Cycle TXNS-R1 (391 execution), bug trên Jira, Dashboard 10034, báo cáo kiểm thử và slide trình bày."""
GIO_VN = timezone(timedelta(hours=7))  # `luc` trong vong1_execution.json là giờ máy chạy (UTC+7)
LUONG = 8
BUGS_JIRA = ROOT / "automation/bugs_jira.json"


@dataclass(frozen=True)
class Dich:
    """Execution mong muốn cho một ca."""
    ma: str
    tc_key: str
    status: str
    owner_id: str
    est_ms: int
    ms: int | None
    end: str | None
    comment: str
    bug: str | None
    thuc_te: str | None = None  # "Actual result" của bước cuối khi Fail


def anh_bug() -> dict[str, list[dict]]:
    """Ảnh bằng chứng trên từng bug Jira (Zephyr API không cho tải tệp lên execution, nên execution trỏ link tới đây)."""
    keys = json.loads(BUGS_JIRA.read_text())

    def mot(bug: str) -> tuple[str, list[dict]]:
        a = jira("GET", f"/rest/api/3/issue/{keys[bug]['key']}?fields=attachment")["fields"]["attachment"]
        return bug, sorted((x for x in a if x["mimeType"].startswith("image/")), key=lambda x: x["filename"])

    with ThreadPoolExecutor(max_workers=LUONG) as pool:
        return dict(pool.map(mot, keys))


def h(text: str) -> str:
    return html.escape(text, quote=False).replace("\n", "<br>")


def utc(luc: str) -> str:
    return datetime.fromisoformat(luc).replace(tzinfo=GIO_VN).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def dich() -> dict[str, Dich]:
    anh = anh_bug()
    bugs = yaml.safe_load((ROOT / "results/bugs.yaml").read_text())
    jira_key = {b: v["key"] for b, v in json.loads(BUGS_JIRA.read_text()).items()}
    keys: dict[str, str] = json.loads((ROOT / "automation/zephyr_keys.json").read_text())
    kq: dict[str, dict] = json.loads((ROOT / "results/vong1_execution.json").read_text())
    out: dict[str, Dich] = {}
    for _, _, c in load_cases():
        ma, owner, est = c["ma"], CFG["accounts"][c["owner"]], estimate_ms(c)
        r = kq.get(ma)
        if c["thuc_thi"] == "tay":
            if r is not None:
                sys.exit(f"{ma}: ca tay đã có kết quả, cần cập nhật quy tắc trong zephyr_exec.py")
            out[ma] = Dich(ma, keys[ma], "Not Executed", owner, est, None, None, h(f"Chưa thực thi: {LY_DO_TAY}"), None)
            continue
        if r is None:
            sys.exit(f"{ma}: ca {c['thuc_thi']} chưa có kết quả trong results/vong1_execution.json")
        if r["status"] == "Not Executed":
            out[ma] = Dich(ma, keys[ma], "Not Executed", owner, est, None, None, h(f"Chưa thực thi: {r['comment']}"),
                           None)
            continue
        text = f"{r['status']}. {r['comment']}\nBằng chứng (máy chạy, ngoài git): {r['evidence']}"
        thuc_te = None
        if r["bug"]:
            text += f"\nBug: {r['bug']} = {jira_key[r['bug']]}"
            thuc_te = " ".join(bugs[r["bug"]]["thuc_te"].split()) + f" ({r['bug']} = {jira_key[r['bug']]})"
        cmt = h(text)
        cua_ca = [x for x in anh.get(r["bug"] or "", []) if f"_{ma}_" in "_" + x["filename"]]
        if cua_ca:
            cmt += "<br>Ảnh bằng chứng (đính trên " + jira_key[r["bug"]] + "): " + ", ".join(
                f'<a href="{x["content"]}">{html.escape(x["filename"])}</a>' for x in cua_ca)
        out[ma] = Dich(ma, keys[ma], r["status"], owner, est, int(r["sec"]) * 1000, utc(r["lan"][-1]["luc"]), cmt,
                       r["bug"], thuc_te)
    return out


def ensure_plan(cycle_key: str, cycle_id: int, write: bool) -> tuple[str | None, list[str]]:
    found = [p for p in zephyr_all(f"/testplans?projectKey={KEY}") if p["name"] == PLAN_NAME]
    if len(found) > 1:
        sys.exit(f"Có {len(found)} Test Plan trùng tên '{PLAN_NAME}': {[p['key'] for p in found]}")
    if not found:
        if not write:
            return None, [f"Chưa có Test Plan '{PLAN_NAME}'"]
        r = zephyr("POST", "/testplans", {
            "projectKey": KEY, "name": PLAN_NAME, "ownerId": CFG["accounts"][CYCLE_OWNER], "statusName": "Approved",
            "labels": ["vong-1", "mobile"],
            "objective": h(PLAN_MUC_TIEU)})
        zephyr("POST", f"/testplans/{r['key']}/links/testcycles", {"testCycleIdOrKey": cycle_key})
        return r["key"], []
    p = found[0]
    muc = [d.split(":", 1)[0] for d in PLAN_MUC_TIEU.splitlines() if d[:1].isdigit()]
    thieu = [m for m in muc if m not in html.unescape(p.get("objective") or "")]
    errs = [f"Objective của {p['key']} thiếu mục kế hoạch {thieu} (API không sửa được Plan: dán `zephyr_exec.py --muc-tieu` trên giao diện)"] if thieu else []
    linked = {c["testCycleId"] for c in p.get("links", {}).get("testCycles", [])}
    if cycle_id not in linked:
        if not write:
            return p["key"], errs + [f"Test Plan {p['key']} chưa liên kết cycle {cycle_key}"]
        zephyr("POST", f"/testplans/{p['key']}/links/testcycles", {"testCycleIdOrKey": cycle_key})
    return p["key"], errs


def ensure_links(loai: str, key: str, write: bool) -> list[str]:
    """Traceability của Cycle/Plan: liên kết tới 26 Story (25 UC + CHUNG) và Dashboard 10034. Chạy lại không tạo trùng."""
    story_ids = json.loads((ROOT / "automation/stories_ids.json").read_text())
    dash = json.loads((ROOT / "automation/jira_dash.json").read_text())
    dash_url = f"{CFG['site']}/jira/dashboards/{dash['id']}"
    links = zephyr("GET", f"/{loai}/{key}/links") if loai == "testcycles" else zephyr("GET", f"/{loai}/{key}").get("links", {})
    co_issue = {l["issueId"] for l in links.get("issues", [])}
    co_web = {l["url"] for l in links.get("webLinks", [])}
    thieu_issue = [int(v) for v in story_ids.values() if int(v) not in co_issue]
    thieu_web = [] if dash_url in co_web else [dash_url]
    if not write:
        return ([f"{key}: thiếu liên kết tới {len(thieu_issue)} Story"] if thieu_issue else []) + \
               ([f"{key}: thiếu web link Dashboard"] if thieu_web else [])
    for iid in thieu_issue:
        zephyr("POST", f"/{loai}/{key}/links/issues", {"issueId": iid})
    for url in thieu_web:
        zephyr("POST", f"/{loai}/{key}/links/weblinks", {"url": url, "description": "Dashboard thống kê TXNS (kết quả Vòng 1)"})
    return []


def ensure_cycle(write: bool) -> tuple[str | None, int | None]:
    found = [c for c in zephyr_all(f"/testcycles?projectKey={KEY}") if c["name"] == CYCLE_NAME]
    if len(found) > 1:
        sys.exit(f"Có {len(found)} cycle trùng tên '{CYCLE_NAME}': {[c['key'] for c in found]}")
    if found:
        return found[0]["key"], found[0]["id"]
    if not write:
        return None, None
    r = zephyr("POST", "/testcycles", {
        "projectKey": KEY, "name": CYCLE_NAME, "ownerId": CFG["accounts"][CYCLE_OWNER],
        "plannedStartDate": CYCLE_START, "plannedEndDate": CYCLE_END,
        "description": h("Vòng 1 kiểm thử app mobile truyXuatNongSan (SUT commit 0f65843) trên Android 11 emulator "
                         "Pixel_API_30, Expo Go. 261 ca tự động chạy bằng Maestro (2026-12-08..13); 22 ca không chạy "
                         "được và 108 ca tay ghi Not Executed kèm lý do. Kết quả nguồn: results/vong1_execution.json; "
                         "bằng chứng: runs/<runId>/evidence/. Máy chạy tự động dùng một tài khoản; executedById "
                         "ghi theo owner của ca.")})
    return r["key"], r["id"]


def tc_key_of(e: dict) -> str:
    return e["testCase"]["self"].split("/testcases/")[1].split("/")[0]


def jira_ids() -> dict[str, int]:
    if not BUGS_JIRA.exists():
        return {}
    return {b: int(v["id"]) for b, v in json.loads(BUGS_JIRA.read_text()).items()}


def buoc_dich(d: Dich, n: int) -> list[tuple[str, str]]:
    """Kết quả từng bước: Pass thì mọi bước Pass; Fail thì các bước trước Pass, bước cuối (mang kết quả mong đợi) Fail."""
    if d.status == "Pass":
        return [("Pass", "")] * n
    if d.status == "Fail":
        return [("Pass", "")] * (n - 1) + [("Fail", d.thuc_te or "")]
    return []


def buoc_lech(e: dict, d: Dich, st_name: dict[int, str]) -> list[tuple[str, str]] | None:
    """Trả về các bước cần ghi nếu trên Zephyr khác mong muốn, None nếu đã khớp."""
    if d.status not in ("Pass", "Fail"):
        return None
    vals = zephyr("GET", f"/testexecutions/{e['key']}/teststeps?maxResults=100")["values"]
    muon = buoc_dich(d, len(vals))
    co = [(st_name.get(v["inline"]["status"]["id"]), html.unescape(v["inline"].get("actualResult") or "")) for v in vals]
    return None if co == muon else muon


def kiem(cycle: str | None, want: dict[str, Dich], st_name: dict[int, str], ids: dict[str, int]) -> list[str]:
    if cycle is None:
        return [f"Chưa có cycle '{CYCLE_NAME}'"]
    by_tc: dict[str, list[dict]] = {}
    for e in zephyr_all(f"/testexecutions?projectKey={KEY}&testCycle={cycle}"):
        by_tc.setdefault(tc_key_of(e), []).append(e)
    errs: list[str] = []
    cap: list[tuple[dict, Dich]] = []
    for d in want.values():
        es = by_tc.pop(d.tc_key, [])
        if len(es) != 1:
            errs.append(f"{d.ma} ({d.tc_key}): {len(es)} execution, cần 1")
            continue
        e = es[0]
        got = {"trạng thái": st_name[e["testExecutionStatus"]["id"]], "assignedTo": e["assignedToId"],
               "executedBy": e["executedById"], "estimate": e.get("estimatedTime"),
               "thời gian chạy": e.get("executionTime")}
        exp = {"trạng thái": d.status, "assignedTo": d.owner_id,
               "executedBy": d.owner_id if d.status != "Not Executed" else None, "estimate": d.est_ms,
               "thời gian chạy": d.ms}
        errs += [f"{d.ma} ({e['key']}): {k} = {got[k]!r}, cần {exp[k]!r}" for k in exp if got[k] != exp[k]]
        if (e.get("comment") or "") != d.comment:
            errs.append(f"{d.ma} ({e['key']}): comment khác nguồn")
        cap.append((e, d))
        links = sorted(i["issueId"] for i in e["links"]["issues"])
        need = [ids[d.bug]] if d.bug and d.bug in ids else []
        if d.bug and d.bug not in ids:
            errs.append(f"{d.ma} ({e['key']}): {d.bug} chưa có issue Jira (automation/bugs_jira.json)")
        elif links != need:
            errs.append(f"{d.ma} ({e['key']}): link issue {links}, cần {need}")
    errs += [f"{k}: execution thừa trong cycle" for k in by_tc]
    with ThreadPoolExecutor(max_workers=LUONG) as pool:
        errs += [f"{d.ma} ({e['key']}): kết quả từng bước chưa khớp" for (e, d), lech in
                 zip(cap, pool.map(lambda x: buoc_lech(x[0], x[1], st_name), cap)) if lech is not None]
    return errs


def ghi(cycle: str, want: dict[str, Dich], st_name: dict[int, str], ids: dict[str, int]) -> Counter:
    have = {tc_key_of(e): e for e in zephyr_all(f"/testexecutions?projectKey={KEY}&testCycle={cycle}")}

    def body(d: Dich) -> dict:
        b = {"statusName": d.status, "assignedToId": d.owner_id, "comment": d.comment,
             "executedById": d.owner_id if d.status != "Not Executed" else None}
        if d.ms is not None:
            b["executionTime"] = d.ms
        if d.end is not None:
            b["actualEndDate"] = d.end
        return b

    def one(d: Dich) -> str:
        e = have.get(d.tc_key)
        did = []
        if e is None:
            b = {k: v for k, v in body(d).items() if v is not None}
            e = zephyr("POST", "/testexecutions", {"projectKey": KEY, "testCaseKey": d.tc_key,
                                                    "testCycleKey": cycle, **b})
            e["links"] = {"issues": []}
            did.append("mới")
        else:
            # Ghi bước làm Zephyr đặt executedBy = tài khoản gọi API, nên ghi bước trước rồi ghi lại execution.
            muon = buoc_lech(e, d, st_name)
            if muon is not None:
                zephyr("PUT", f"/testexecutions/{e['key']}/teststeps",
                       {"steps": [{"statusName": st, "actualResult": h(ac)} for st, ac in muon]})
                did.append("bước")
            if muon is not None or (st_name[e["testExecutionStatus"]["id"]], e["executedById"], e["assignedToId"],
                                    e.get("comment") or "") != (d.status, body(d)["executedById"], d.owner_id, d.comment):
                zephyr("PUT", f"/testexecutions/{e['key']}", body(d))
                did.append("sửa")
        linked = {i["issueId"] for i in e["links"]["issues"]}
        if d.bug in ids and ids[d.bug] not in linked:
            zephyr("POST", f"/testexecutions/{e['id']}/links/issues", {"issueId": ids[d.bug]})
            did.append("link")
        return "+".join(did) or "đủ"

    failed: list[str] = []

    def safe(d: Dich) -> str:
        try:
            return one(d)
        except HTTPError as err:  # một ca lỗi không dừng cả lượt; báo cuối lượt và thoát 1
            failed.append(f"{d.ma}: {err}")
            return "lỗi"

    tally: Counter = Counter()
    with ThreadPoolExecutor(max_workers=LUONG) as pool:
        for i, r in enumerate(pool.map(safe, want.values()), 1):
            tally[r] += 1
            if i % 100 == 0:
                print(f"  {i}/{len(want)} {dict(tally)}", flush=True)
    for f in failed:
        print("LỖI", f)
    if failed:
        sys.exit(1)
    return tally


def main() -> None:
    if "--muc-tieu" in sys.argv:  # in nội dung Objective của Test Plan (API không cho sửa Plan đã có)
        sys.exit(print(PLAN_MUC_TIEU))
    ap = argparse.ArgumentParser()
    ap.add_argument("--kiem", action="store_true", help="chỉ đối chiếu, không ghi")
    a = ap.parse_args()
    want = dich()
    st_name = {s["id"]: s["name"] for s in zephyr_all(f"/statuses?projectKey={KEY}&statusType=TEST_EXECUTION")}
    ids = jira_ids()
    cycle, cycle_id = ensure_cycle(write=not a.kiem)
    plan, plan_errs = ensure_plan(cycle, cycle_id, write=not a.kiem) if cycle and cycle_id else (None, [])
    for loai, khoa in (("testcycles", cycle), ("testplans", plan)):
        if khoa:
            plan_errs += ensure_links(loai, khoa, write=not a.kiem)
    if not a.kiem:
        print(f"Cycle {cycle} (Plan {plan}): {dict(ghi(cycle, want, st_name, ids))}")
    errs = plan_errs + kiem(cycle, want, st_name, ids)
    for e in errs[:60]:
        print("LỆCH", e)
    n = Counter(d.status for d in want.values())
    fails = sum(1 for d in want.values() if d.bug)
    print(f"Cycle {cycle} (Plan {plan}): {len(want)} ca đích {dict(n)}, {fails} ca Fail cần link bug, "
          f"{len(ids)} bug có issue Jira, {len(errs)} chỗ lệch.")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
