#!/usr/bin/env python3
"""Dựng project Jira TXNS và Story yêu cầu. Chạy lại an toàn: chỉ tạo phần còn thiếu.

- Project company-managed (classic) software, key/name từ automation/config.json, lead = chủ token.
- Một Story mỗi UC (25) + một Story "CHUNG" cho nhóm ca chung và phi chức năng. Mỗi Story mang nhãn
  bằng mã UC (vd `UC_NT_01`) để tìm lại khi chạy lần sau; mô tả nêu nguồn SRS, màn, số ca.
- Ghi automation/stories.json: {"UC_NT_01": "TXNS-1", ...} (dùng cho cột Coverage),
  automation/stories_ids.json: {"TXNS-1": "10010", ...} (id số, Zephyr cần khi liên kết) và
  automation/components.json: {"CK-XT": {"id": "...", "name": "..."}, ...} (6 khu vực chức năng).

Chạy: python3 automation/jira_setup.py
"""
import json
from collections import Counter

import yaml

from atl import CFG, HTTPError, ROOT, jira
from testcase import KHU, load_cases

KEY, NAME = CFG["project"]["key"], CFG["project"]["name"]
COMPONENTS = {
    "CK-XT": ("CK-XT – Công khai & Xác thực", "Trang chủ, quét/tra mã tem, hành trình, báo tem giả, đăng nhập/OTP, đăng ký thí điểm"),
    "NH": ("NH – Nông hộ", "Trang chính nông hộ, ghi nhật ký canh tác, chặn thu hoạch khi còn cách ly"),
    "SX": ("SX – Quản lý sản xuất", "Vùng trồng, thửa, nông hộ, danh mục vật tư, quy trình mẫu, sản phẩm & chứng nhận"),
    "QL": ("QL – Nhật ký, lô & tem", "Tổng quan, duyệt/điều chỉnh/nhập hộ nhật ký, tạo/tách/đóng gói lô, tem QR & cảnh báo"),
    "QT-NT": ("QT-NT – Quản trị & Nền tảng", "Hồ sơ đơn vị, phân quyền, duyệt đơn vị đăng ký, danh mục dùng chung, audit log"),
    "CHUNG": ("CHUNG – Quy tắc chung & Phi chức năng", "Bảo mật, phân quyền chéo, tương thích khổ màn, hiệu năng, quy tắc BR-C & NFR"),
}


def ensure_project():
    try:
        p = jira("GET", f"/rest/api/3/project/{KEY}")
        print(f"Project {KEY} đã có (id {p['id']}, {p['style']}).")
        return p
    except HTTPError as e:
        if e.status != 404:
            raise
    me = jira("GET", "/rest/api/3/myself")
    jira("POST", "/rest/api/3/project", {
        "key": KEY, "name": NAME, "projectTypeKey": "software",
        "projectTemplateKey": "com.pyxis.greenhopper.jira:gh-simplified-kanban-classic",
        "leadAccountId": me["accountId"], "assigneeType": "UNASSIGNED",
        "description": "Dự án kiểm thử app mobile truyXuatNongSan (bài tập nhóm môn Kiểm thử).",
    })
    p = jira("GET", f"/rest/api/3/project/{KEY}")
    print(f"Đã tạo project {KEY} (id {p['id']}, {p['style']}).")
    return p


def adf(paragraphs):
    return {"type": "doc", "version": 1, "content": [
        {"type": "paragraph", "content": [{"type": "text", "text": t}]} for t in paragraphs if t]}


def story_specs():
    cases = [c for p in sorted((ROOT / "testcases").glob("0[1-6]-*.yaml"))
             for c in (yaml.safe_load(p.read_text()).get("cases") or [])]
    per_uc = Counter(c["uc"] for c in cases)
    specs = []
    for p in sorted((ROOT / "requirements/uc").glob("UC_*.yaml")):
        u = yaml.safe_load(p.read_text())
        st = ", ".join(f"{k} {v}" for k, v in u["tom_tat"].items())
        specs.append((u["ma"], f"{u['ma']} – {u['ten']}", [
            f"Yêu cầu: {u['ma']} – {u['ten']}. Nguồn: SRS {u['nguon']} (SUT commit {u['phien_ban_sut']}).",
            f"Màn mobile: {', '.join(m['ma'] for m in u['man'])}.",
            f"Đối chiếu SRS của đội phát triển: {st}. Mục SRS chưa đối chiếu: "
            f"{', '.join(u['muc_srs_chua_doi_chieu']) or 'không'}.",
            f"Test case phủ: {per_uc[u['ma']]} ca (repo kiểm thử: requirements/uc/{u['ma']}.yaml, testcases/).",
        ]))
    specs.append(("CHUNG", "CHUNG – Quy tắc chung, phi chức năng, phân quyền", [
        "Yêu cầu: SRS mục 5 (phân quyền tổng hợp), mục 6 (BR-C01..BR-C14), mục 7 (NFR01..NFR08), "
        "và các ca chung của apps/mobile/docs/huong-dan-kiem-thu.md mục 5 (quyền thiết bị, mạng, phiên, giao diện).",
        f"Test case phủ: {per_uc['CHUNG']} ca (testcases/06-chung-va-phi-chuc-nang.yaml).",
    ]))
    return specs


def ensure_components():
    have = {c["name"]: c for c in jira("GET", f"/rest/api/3/project/{KEY}/components")}
    out, created = {}, 0
    for khu, (name, desc) in COMPONENTS.items():
        owner = CFG["owners_by_area"][KHU[khu][0]]
        lead = CFG["accounts"][owner]
        if name not in have:
            c = jira("POST", "/rest/api/3/component", {
                "name": name, "description": desc, "project": KEY,
                "leadAccountId": lead, "assigneeType": "COMPONENT_LEAD",
            })
            have[name] = c
            created += 1
        out[khu] = {"id": str(have[name]["id"]), "name": name}
    (ROOT / "automation/components.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    print(f"Component: {created} mới, {len(out)} tổng (đã ghi automation/components.json).")
    return out


def ensure_stories(comps):
    found = {}
    start = 0
    while True:  # mọi Story hiện có của project, theo nhãn mã UC
        r = jira("POST", "/rest/api/3/search/jql", {
            "jql": f"project = {KEY} AND issuetype = Story", "fields": ["summary", "labels", "components"],
            "maxResults": 100, **({"nextPageToken": start} if start else {})})
        for i in r.get("issues", []):
            for lb in i["fields"]["labels"]:
                if lb != "yeu-cau":
                    found[lb] = (i["key"], i["id"], [c["id"] for c in i["fields"].get("components") or []])
        start = r.get("nextPageToken")
        if not start:
            break
    uc_khu = {}
    for uc in {c["uc"] for _, _, c in load_cases()}:
        uc_khu[uc] = Counter(k for k, _, c in load_cases() if c["uc"] == uc).most_common(1)[0][0]
    created, updated = 0, 0
    for code, summary, desc in story_specs():
        cid = comps[uc_khu[code]]["id"]
        if code in found:
            key, iid, cur_cids = found[code]
            if cur_cids != [cid]:
                jira("PUT", f"/rest/api/3/issue/{key}", {"fields": {"components": [{"id": cid}]}})
                updated += 1
            continue
        i = jira("POST", "/rest/api/3/issue", {"fields": {
            "project": {"key": KEY}, "issuetype": {"name": "Story"}, "summary": summary,
            "labels": [code, "yeu-cau"], "components": [{"id": cid}], "description": adf(desc)}})
        found[code] = (i["key"], i["id"], [cid])
        created += 1
    print(f"Story: {created} mới, {updated} cập nhật component, {len(found)} tổng.")
    return {k: (v[0], v[1]) for k, v in found.items()}


def main():
    ensure_project()
    comps = ensure_components()
    found = ensure_stories(comps)
    order = sorted((k for k in found if k.startswith("UC_")), key=lambda k: int(found[k][0].split("-")[1]))
    stories = {k: found[k][0] for k in order + ["CHUNG"] if k in found}
    (ROOT / "automation/stories.json").write_text(json.dumps(stories, ensure_ascii=False, indent=2) + "\n")
    (ROOT / "automation/stories_ids.json").write_text(
        json.dumps({found[k][0]: found[k][1] for k in stories}, indent=2) + "\n")
    print(f"Đã ghi automation/stories.json ({len(stories)} Story).")


if __name__ == "__main__":
    main()
