#!/usr/bin/env python3
"""Đối chiếu Zephyr với nguồn chuẩn testcases/*.yaml, từng ca. Thoát 1 nếu lệch.

Kiểm: đủ số ca, không thừa; tên; owner; priority; trạng thái Approved; estimatedTime; nhãn; số bước;
thư mục đúng khu/UC; đúng một link Coverage tới Story của UC.

Chạy: python3 automation/zephyr_kiem.py
"""
import json
import sys
from collections import Counter

from atl import CFG, ROOT, zephyr, zephyr_all
from zephyr_import import DU_PHONG, KEY, estimate_ms
from testcase import KHU, load_cases

import yaml


def main():
    cases = {c["ma"]: (k, c) for k, _, c in load_cases()}
    stories = json.loads((ROOT / "automation/stories.json").read_text())
    story_ids = json.loads((ROOT / "automation/stories_ids.json").read_text())
    comps = json.loads((ROOT / "automation/components.json").read_text())
    ucs_ten = {p.stem: yaml.safe_load(p.read_text())["ten"] for p in (ROOT / "requirements/uc").glob("UC_*.yaml")}
    st = {s["id"]: s["name"] for s in zephyr_all(f"/statuses?projectKey={KEY}&statusType=TEST_CASE")}
    pr = {p["id"]: p["name"] for p in zephyr_all(f"/priorities?projectKey={KEY}")}
    fo = {f["id"]: f for f in zephyr_all(f"/folders?projectKey={KEY}&folderType=TEST_CASE")}

    def path(fid):
        parts = []
        while fid:
            parts.insert(0, fo[fid]["name"])
            fid = fo[fid]["parentId"]
        return "/" + "/".join(parts)

    tcs = zephyr_all(f"/testcases?projectKey={KEY}")
    spare = {c["ma"] for p in (ROOT / "testcases/_du-phong").glob("0*.yaml")
             for c in yaml.safe_load(p.read_text())["cases"]}
    errs, seen, retired = [], Counter(), 0
    for t in tcs:
        ma = t["name"].split(" - ", 1)[0]
        seen[ma] += 1
        if ma not in cases:
            ok = (ma in spare and st.get(t["status"]["id"]) == "Deprecated"
                  and t.get("folder") and path(t["folder"]["id"]) == f"/{DU_PHONG}")
            if ok:
                retired += 1
            else:
                errs.append(f"{t['key']} {ma}: không thuộc vòng 1 mà chưa ở '{DU_PHONG}' với trạng thái Deprecated")
            continue
        khu, c = cases[ma]
        want = {
            "tên": (t["name"], f"{c['ma']} - {c['ten']}"),
            "owner": ((t.get("owner") or {}).get("accountId"), CFG["accounts"][c["owner"]]),
            "component": ((t.get("component") or {}).get("id"), int(comps[khu]["id"])),
            "priority": (pr.get(t["priority"]["id"]), c["uu_tien"]),
            "trạng thái": (st.get(t["status"]["id"]), "Approved"),
            "ước lượng": (t.get("estimatedTime") or 0, estimate_ms(c)),
            "nhãn": (sorted(t["labels"]), sorted([c["loai"], f"khu-{khu}", c["thuc_thi"]] +
                                                  (["cau-hoi-mo"] if c.get("cau_hoi_mo") else []))),
            "thư mục": (path(t["folder"]["id"]) if t.get("folder") else None,
                        f"/{KHU[khu][1]}/" + (f"{c['uc']} – {ucs_ten[c['uc']]}" if c["uc"] in ucs_ten else c["loai"])),
        }
        for field, (got, exp) in want.items():
            if got != exp:
                errs.append(f"{t['key']} {ma}: {field} = {got!r}, cần {exp!r}")
        links = [l["issueId"] for l in t["links"]["issues"]] if t.get("links") else None
        if links is None:
            links = [l["issueId"] for l in zephyr("GET", f"/testcases/{t['key']}/links")["issues"]]
        if links != [int(story_ids[stories[c["uc"]]])]:
            errs.append(f"{t['key']} {ma}: link Coverage = {links}, cần [{story_ids[stories[c['uc']]]}]")
        n = zephyr("GET", f"/testcases/{t['key']}/teststeps?maxResults=100")["total"]
        if n != len(c["buoc"]):
            errs.append(f"{t['key']} {ma}: {n} bước, cần {len(c['buoc'])}")
    errs += [f"{m}: trùng {n} lần trên Zephyr" for m, n in seen.items() if n > 1]
    errs += [f"{m}: có trong YAML, chưa có trên Zephyr" for m in cases if m not in seen]
    for e in errs[:50]:
        print("LỆCH", e)
    print(f"Zephyr {KEY}: {len(tcs)} ca ({retired} dự phòng Deprecated), YAML vòng 1 {len(cases)} ca, {len(errs)} chỗ lệch.")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
