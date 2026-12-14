#!/usr/bin/env python3
"""Tạo issue Bug trên Jira (project TXNS) từ results/bugs.yaml, kèm ảnh bằng chứng. Chạy lại an toàn.

Mỗi BUG-nn thành một issue Bug:
  - tìm lại bằng nhãn mã bug (vd `BUG-07`); có rồi thì ghi đè trường (summary, mô tả, priority, nhãn, assignee);
  - Severity = Priority (High/Medium/Low), thêm nhãn severity-major|minor|trivial (Jira Cloud không có trường Severity);
  - assignee = owner của ca Fail đầu tiên; bug không có ca Fail (`ca: []`) thì lấy owner của khu chứa màn đầu tiên;
  - liên kết "Relates" tới Story của UC (automation/stories.json);
  - đính kèm ảnh PNG trong từng thư mục `bang_chung` (thư mục không có ảnh thì đính kèm tệp ngay trong nó;
    `bang_chung` là tệp thì đính kèm tệp đó); tệp đã có (cùng tên) thì bỏ qua.
Ghi khóa ngược về `jira:` trong results/bugs.yaml (giữ nguyên chú thích) và id số vào automation/bugs_jira.json
(Zephyr cần id số để link execution → bug).

Chạy: python3 automation/jira_bugs.py          # ghi
      python3 automation/jira_bugs.py --kiem   # chỉ đối chiếu, thoát 1 nếu lệch
"""
import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import yaml

from atl import CFG, ROOT, HTTPError, jira, jira_attach
from testcase import load_cases

KEY = CFG["project"]["key"]
BUGS_YAML = ROOT / "results/bugs.yaml"
BUGS_JIRA = ROOT / "automation/bugs_jira.json"
SEVERITY = {"High": "severity-major", "Medium": "severity-minor", "Low": "severity-trivial"}
NHAN_CHUNG = "bug-vong-1"
LINK_TYPE = "Relates"
SUMMARY_MAX = 255


@dataclass(frozen=True)
class BugSpec:
    ma: str
    fields: dict
    story: str
    files: tuple[tuple[Path, str], ...]


def ascii_name(text: str) -> str:
    t = unicodedata.normalize("NFKD", text.replace("đ", "d").replace("Đ", "D"))
    return re.sub(r"[^A-Za-z0-9._-]+", "_", t.encode("ascii", "ignore").decode()).strip("_")


def evidence_notes(raw: str) -> dict[str, str]:
    """Chú thích `# ...` sau mỗi dòng bằng chứng (yaml.safe_load bỏ mất chúng)."""
    return {m[1]: m[2].strip() for m in re.finditer(r"^\s+- (runs/\S+)\s+#(.*)$", raw, re.M)}


def evidence_files(paths: list[str]) -> tuple[tuple[Path, str], ...]:
    out: dict[str, Path] = {}
    for rel in paths:
        p = ROOT / rel
        if p.is_file():
            files = [p]
        elif p.is_dir():
            files = sorted(p.rglob("*.png")) or sorted(f for f in p.iterdir() if f.is_file())
        else:
            sys.exit(f"Bằng chứng không tồn tại: {rel}")
        tag = "_".join(x for x in Path(rel).parts if x.startswith(("TC-", "dot-", "lan", "bug-"))) or p.parent.name
        for f in files:
            name = ascii_name(f"{tag}_{f.name}" if f != p else f"{p.parent.name}_{f.name}")
            if name in out and out[name] != f:
                sys.exit(f"Trùng tên đính kèm {name}: {out[name]} và {f}")
            out[name] = f
    return tuple((f, n) for n, f in out.items())


def text(t: str, bold: bool = False) -> dict:
    return {"type": "text", "text": t, **({"marks": [{"type": "strong"}]} if bold else {})}


def para(*parts: dict) -> dict:
    return {"type": "paragraph", "content": list(parts)}


def heading(t: str) -> dict:
    return {"type": "heading", "attrs": {"level": 3}, "content": [text(t)]}


def items(xs: list[str], ordered: bool) -> dict:
    return {"type": "orderedList" if ordered else "bulletList",
            "content": [{"type": "listItem", "content": [para(text(x))]} for x in xs]}


def description(ma: str, b: dict, story: str, tc_keys: dict[str, str], notes: dict[str, str],
                n_files: int) -> dict:
    sev = SEVERITY[b["priority"]].split("-")[1].capitalize()
    cas = [f"{c} (Zephyr {tc_keys[c]})" for c in b["ca"]] or [
        "Không ca tự động nào Fail vì lỗi này; phát hiện trong lúc chạy vòng 1 (xem bằng chứng)."]
    body = [
        para(text("Mã nội bộ: ", True), text(f"{ma}   "), text("Mức độ (Severity = Priority): ", True),
             text(f"{b['priority']} ({sev})")),
        para(text("Yêu cầu: ", True), text(f"{b['uc']} (Story {story})   "), text("Màn: ", True),
             text(", ".join(b["man"]))),
        para(text("Môi trường: ", True), text(b["moi_truong"])),
        heading("Test case Fail"), items(cas, False),
        heading("Bước tái hiện"), items(b["buoc_tai_hien"], True),
        heading("Kết quả thực tế"), para(text(b["thuc_te"])),
        heading("Kết quả mong đợi"), para(text(b["mong_doi"])),
        heading("Ảnh hưởng"), para(text(b["anh_huong"])),
    ]
    for k, title in (("nguyen_nhan_nghi_ngo", "Nguyên nhân nghi ngờ (đọc mã nguồn SUT)"), ("ghi_chu", "Ghi chú")):
        if b.get(k):
            body += [heading(title), para(text(b[k]))]
    ev = [f"{p} — {notes[p]}" if p in notes else p for p in b["bang_chung"]]
    body += [heading(f"Bằng chứng ({n_files} tệp đính kèm; thư mục gốc chỉ lưu trên máy chạy, ngoài git)"),
             items(ev, False)]
    return {"type": "doc", "version": 1, "content": body}


def specs() -> dict[str, BugSpec]:
    raw = BUGS_YAML.read_text()
    bugs: dict[str, dict] = yaml.safe_load(raw)
    notes = evidence_notes(raw)
    stories: dict[str, str] = json.loads((ROOT / "automation/stories.json").read_text())
    comps: dict[str, dict] = json.loads((ROOT / "automation/components.json").read_text())
    tc_keys: dict[str, str] = json.loads((ROOT / "automation/zephyr_keys.json").read_text())
    cases = {c["ma"]: (khu, c) for khu, _, c in load_cases()}
    out: dict[str, BugSpec] = {}
    for ma, b in bugs.items():
        if b["ca"]:
            khu, first_c = cases[b["ca"][0]]
            owner = first_c["owner"]
        else:
            matches = [(k, c["owner"]) for k, c in cases.values() if b["man"][0] in c.get("man", [])]
            if not matches:
                sys.exit(f"{ma}: không tìm được khu/owner cho màn {b['man'][0]}")
            khu, owner = Counter(matches).most_common(1)[0][0]
        files = evidence_files(b["bang_chung"])
        story = stories[b["uc"]]
        out[ma] = BugSpec(ma, {
            "summary": f"[{ma}] {b['tom_tat']}"[:SUMMARY_MAX],
            "priority": {"name": b["priority"]},
            "labels": sorted([ma, NHAN_CHUNG, SEVERITY[b["priority"]], b["uc"]]),
            "components": [{"id": comps[khu]["id"]}],
            "assignee": {"accountId": CFG["accounts"][owner]},
            "description": description(ma, b, story, tc_keys, notes, len(files)),
        }, story, files)
    return out


def existing() -> dict[str, dict]:
    found: dict[str, dict] = {}
    token = None
    while True:
        r = jira("POST", "/rest/api/3/search/jql", {
            "jql": f"project = {KEY} AND issuetype = Bug AND labels = {NHAN_CHUNG}",
            "fields": ["summary", "labels", "priority", "assignee", "components", "attachment", "issuelinks"],
            "maxResults": 100, **({"nextPageToken": token} if token else {})})
        for i in r.get("issues", []):
            for lb in i["fields"]["labels"]:
                if re.fullmatch(r"BUG-\d+", lb):
                    if lb in found:
                        sys.exit(f"{lb} có hai issue: {found[lb]['key']} và {i['key']}")
                    found[lb] = i
        token = r.get("nextPageToken")
        if not token:
            return found


def linked_keys(issue: dict) -> set[str]:
    out = set()
    for link in issue["fields"]["issuelinks"]:
        if link["type"]["name"] == LINK_TYPE:
            out.add((link.get("outwardIssue") or link.get("inwardIssue"))["key"])
    return out


def converge(s: BugSpec, cur: dict | None) -> tuple[str, str, str]:
    did = []
    if cur is None:
        r = jira("POST", "/rest/api/3/issue", {"fields": {"project": {"key": KEY}, "issuetype": {"name": "Bug"},
                                                          **s.fields}})
        cur = jira("GET", f"/rest/api/3/issue/{r['key']}?fields=attachment,issuelinks")
        did.append("mới")
    else:
        jira("PUT", f"/rest/api/3/issue/{cur['key']}", {"fields": s.fields})
        did.append("sửa")
    have = {a["filename"] for a in cur["fields"]["attachment"]}
    up = [(f, n) for f, n in s.files if n not in have]
    if up:
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(lambda fn: jira_attach(cur["key"], fn[0], fn[1]), up))
        did.append(f"{len(up)} tệp")
    if s.story not in linked_keys(cur):
        jira("POST", "/rest/api/3/issueLink", {"type": {"name": LINK_TYPE}, "inwardIssue": {"key": cur["key"]},
                                               "outwardIssue": {"key": s.story}})
        did.append("link")
    return cur["key"], cur["id"], "+".join(did)


def write_back(keys: dict[str, tuple[str, str]]) -> None:
    BUGS_JIRA.write_text(json.dumps({m: {"key": k, "id": i} for m, (k, i) in sorted(keys.items())},
                                    indent=1) + "\n")
    raw = BUGS_YAML.read_text()
    for ma, (k, _) in keys.items():
        raw, n = re.subn(rf"(^{ma}:\n(?:(?!^BUG-).*\n)*?)  jira: .*$", rf"\g<1>  jira: {k}", raw, count=1,
                         flags=re.M)
        if n != 1:
            sys.exit(f"Không tìm được dòng `jira:` của {ma} trong {BUGS_YAML}")
    BUGS_YAML.write_text(raw)


def kiem(want: dict[str, BugSpec]) -> list[str]:
    found = existing()
    in_yaml = {m: (b or {}).get("jira") for m, b in yaml.safe_load(BUGS_YAML.read_text()).items()}
    saved = json.loads(BUGS_JIRA.read_text()) if BUGS_JIRA.exists() else {}
    errs = [f"{m}: issue {found[m]['key']} không còn trong bugs.yaml" for m in found if m not in want]
    for m, s in want.items():
        i = found.get(m)
        if i is None:
            errs.append(f"{m}: chưa có issue Jira")
            continue
        f = i["fields"]
        got = {"summary": f["summary"], "priority": f["priority"]["name"],
               "assignee": (f["assignee"] or {}).get("accountId"),
               "component": [c["id"] for c in f.get("components") or []],
               "nhãn": sorted(f["labels"]), "khóa trong bugs.yaml": in_yaml.get(m),
               "bugs_jira.json": saved.get(m), "link Story": s.story in linked_keys(i)}
        exp = {"summary": s.fields["summary"], "priority": s.fields["priority"]["name"],
               "assignee": s.fields["assignee"]["accountId"],
               "component": [c["id"] for c in s.fields["components"]],
               "nhãn": s.fields["labels"], "khóa trong bugs.yaml": i["key"],
               "bugs_jira.json": {"key": i["key"], "id": i["id"]}, "link Story": True}
        errs += [f"{m} ({i['key']}): {k} = {got[k]!r}, cần {exp[k]!r}" for k in exp if got[k] != exp[k]]
        missing = {n for _, n in s.files} - {a["filename"] for a in f["attachment"]}
        if missing:
            errs.append(f"{m} ({i['key']}): thiếu {len(missing)} tệp đính kèm, vd {sorted(missing)[0]}")
    return errs


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kiem", action="store_true", help="chỉ đối chiếu, không ghi")
    a = ap.parse_args()
    want = specs()
    if not a.kiem:
        found = existing()
        keys: dict[str, tuple[str, str]] = {}
        tally: Counter = Counter()
        failed: list[str] = []
        for m, s in want.items():
            try:
                k, i, did = converge(s, found.get(m))
            except HTTPError as e:  # một bug lỗi không dừng cả lượt; báo cuối lượt và thoát 1
                failed.append(f"{m}: {e}")
                continue
            keys[m] = (k, i)
            tally[did] += 1
            print(f"  {m} → {k} {did}", flush=True)
        write_back({**{m: (v["key"], v["id"]) for m, v in (
            json.loads(BUGS_JIRA.read_text()) if BUGS_JIRA.exists() else {}).items()}, **keys})
        print(f"Jira {KEY}: {dict(tally)}")
        for f in failed:
            print("LỖI", f)
        if failed:
            sys.exit(1)
    errs = kiem(want)
    for e in errs[:60]:
        print("LỆCH", e)
    n = Counter(s.fields["priority"]["name"] for s in want.values())
    print(f"Jira {KEY}: {len(want)} bug {dict(n)}, {sum(len(s.files) for s in want.values())} tệp đính kèm, "
          f"{len(errs)} chỗ lệch.")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
