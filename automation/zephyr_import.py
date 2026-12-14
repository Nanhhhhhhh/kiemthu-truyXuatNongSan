#!/usr/bin/env python3
"""Đưa test case từ testcases/*.yaml lên Zephyr Scale qua REST API (thay cho import CSV trên giao diện).

Mỗi ca: thư mục theo khu/UC, tên `TC-... - <tên>`, objective, precondition, priority, nhãn, owner (accountId),
trạng thái Approved, estimatedTime, mỗi bước là một test step (dữ liệu ở bước đầu, kết quả mong đợi ở bước
cuối), liên kết Coverage tới Story (automation/stories.json, stories_ids.json).

Chạy lại an toàn: ca đã có trên Zephyr (khớp mã TC ở đầu tên) thì bỏ qua; khóa lưu ở automation/zephyr_keys.json.
Ca có trong YAML mà nội dung đổi sau khi đã đẩy: dùng --cap-nhat để ghi đè trường và bước.

Ước lượng thời gian chạy (estimatedTime) theo quy ước của nhóm, không phải số đo:
  tay: High 10 phút, Normal 6, Low 4 · tu-dong: 3 phút (chạy flow + xem bằng chứng) · khong-chay: 0.

Chạy: python3 automation/zephyr_import.py [--gioi-han N] [--cap-nhat]
"""
import argparse
import html
import json
import sys
import threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import yaml

from atl import CFG, ROOT, HTTPError, zephyr, zephyr_all

KEY = CFG["project"]["key"]
sys.path.insert(0, str(ROOT / "automation"))
from testcase import KHU, load_cases  # noqa: E402  (cùng nguồn chuẩn với CSV)

UOC_LUONG_PHUT = {("tay", "High"): 10, ("tay", "Normal"): 6, ("tay", "Low"): 4}
KEYS_FILE = ROOT / "automation/zephyr_keys.json"


def h(text):
    return html.escape(str(text or ""), quote=False).replace("\n", "<br>")


def estimate_ms(c):
    if c["thuc_thi"] == "khong-chay":
        return 0
    if c["thuc_thi"] == "tu-dong":
        return 3 * 60_000
    return UOC_LUONG_PHUT[("tay", c["uu_tien"])] * 60_000


def ensure_project():
    ids = {p["key"]: p for p in zephyr("GET", "/projects")["values"]}
    if KEY not in ids or not ids[KEY]["enabled"]:
        sys.exit(f"Zephyr chưa bật cho {KEY}: vào Jira → project {KEY} → Project settings → Apps → Zephyr → bật.")


def ensure_folders(paths):
    folders = zephyr_all(f"/folders?projectKey={KEY}&folderType=TEST_CASE")
    by = {(f["parentId"], f["name"]): f["id"] for f in folders}
    out = {}
    for path in sorted(set(paths)):
        parent = None
        for name in [p for p in path.split("/") if p]:
            if (parent, name) not in by:
                f = zephyr("POST", "/folders", {"parentId": parent, "name": name, "projectKey": KEY,
                                                "folderType": "TEST_CASE"})
                by[(parent, name)] = f["id"]
            parent = by[(parent, name)]
        out[path] = parent
    return out


def existing_keys():
    keys = json.loads(KEYS_FILE.read_text()) if KEYS_FILE.exists() else {}
    for tc in zephyr_all(f"/testcases?projectKey={KEY}"):  # khôi phục nếu tệp khóa mất
        keys.setdefault(tc["name"].split(" - ", 1)[0], tc["key"])
    return keys


def body(c, khu, ucs_ten, folder_id, approved, comp_id):
    uc = c["uc"]
    obj = [f"<b>{h(uc)}</b> {h(', '.join(c['muc']))}"]
    if c.get("man"):
        obj.append(f"Màn: {h(', '.join(c['man']))}")
    if c.get("cau_hoi_mo"):
        obj.append(f"Câu hỏi mở: {h(', '.join(c['cau_hoi_mo']))}")
    if c.get("ghi_chu"):
        obj.append(f"Ghi chú: {h(c['ghi_chu'])}")
    if c["thuc_thi"] == "khong-chay":
        obj.append(f"<b>Không chạy:</b> {h(c['ly_do_khong_chay'])}")
    return {"projectKey": KEY, "name": f"{c['ma']} - {c['ten']}", "objective": "<br>".join(obj),
            "precondition": h(c["tien_dieu_kien"]), "estimatedTime": estimate_ms(c),
            "labels": [c["loai"], f"khu-{khu}", c["thuc_thi"]] + (["cau-hoi-mo"] if c.get("cau_hoi_mo") else []),
            "priorityName": c["uu_tien"], "statusName": approved, "folderId": folder_id,
            "componentId": comp_id, "ownerId": CFG["accounts"][c["owner"]]}


def steps(c):
    n = len(c["buoc"])
    return {"mode": "OVERWRITE", "items": [{"inline": {
        "description": h(s),
        "testData": h(c.get("du_lieu", "")) if i == 0 else "",
        "expectedResult": h(c["mong_doi"]) if i == n - 1 else ""}} for i, s in enumerate(c["buoc"])]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gioi-han", type=int, help="chỉ đẩy N ca đầu (chạy thử)")
    ap.add_argument("--cap-nhat", action="store_true", help="ghi đè ca đã có")
    ap.add_argument("--luong", type=int, default=8, help="số lệnh gọi song song")
    a = ap.parse_args()
    ensure_project()
    stories = json.loads((ROOT / "automation/stories.json").read_text())
    story_ids = json.loads((ROOT / "automation/stories_ids.json").read_text())
    comps = json.loads((ROOT / "automation/components.json").read_text())
    ucs_ten = {p.stem: yaml.safe_load(p.read_text())["ten"] for p in (ROOT / "requirements/uc").glob("UC_*.yaml")}
    cases = load_cases()[: a.gioi_han] if a.gioi_han else load_cases()

    def folder_of(khu, c):
        return f"/{KHU[khu][1]}/" + (f"{c['uc']} – {ucs_ten[c['uc']]}" if c["uc"] in ucs_ten else c["loai"])

    folders = ensure_folders([folder_of(k, c) for k, _, c in cases])
    st = {s["name"]: s["id"] for s in zephyr_all(f"/statuses?projectKey={KEY}&statusType=TEST_CASE")}
    approved = "Approved" if "Approved" in st else sys.exit(f"Không có trạng thái Approved: {list(st)}")
    keys = existing_keys()
    lock = threading.Lock()
    tally = Counter()

    def one(item):
        """Một ca đến trạng thái đủ: có test case, đúng component, đúng một link Coverage, đủ bước."""
        khu, _, c = item
        comp_id = int(comps[khu]["id"])
        b = body(c, khu, ucs_ten, folders[folder_of(khu, c)], approved, comp_id)
        story = int(story_ids[stories[c["uc"]]])
        key = keys.get(c["ma"])
        if key is None:
            key = zephyr("POST", "/testcases", b)["key"]
            with lock:
                keys[c["ma"]] = key
                KEYS_FILE.write_text(json.dumps(keys, indent=1, ensure_ascii=False) + "\n")
            zephyr("POST", f"/testcases/{key}/links/issues", {"issueId": story})
            zephyr("POST", f"/testcases/{key}/teststeps", steps(c))
            return "mới"
        cur = zephyr("GET", f"/testcases/{key}")
        did = []
        if a.cap_nhat:
            cur.update({k: v for k, v in b.items()
                        if k not in ("statusName", "priorityName", "folderId", "ownerId", "componentId")})
            cur.update({"status": {"id": st[approved]}, "folder": {"id": b["folderId"]},
                        "component": {"id": comp_id}, "owner": {"accountId": b["ownerId"]}})
            zephyr("PUT", f"/testcases/{key}", cur)
            did.append("sửa")
        elif (cur.get("component") or {}).get("id") != comp_id:
            cur["component"] = {"id": comp_id}
            zephyr("PUT", f"/testcases/{key}", cur)
            did.append("component")
        if story not in [l["issueId"] for l in cur.get("links", {}).get("issues", [])]:
            zephyr("POST", f"/testcases/{key}/links/issues", {"issueId": story})
            did.append("link")
        if a.cap_nhat or zephyr("GET", f"/testcases/{key}/teststeps?maxResults=1")["total"] != len(c["buoc"]):
            zephyr("POST", f"/testcases/{key}/teststeps", steps(c))
            did.append("bước")
        return "+".join(did) or "đủ"

    failed = []

    def safe(item):
        try:
            return one(item)
        except HTTPError as e:  # một ca lỗi không dừng cả lượt; báo cuối lượt
            failed.append(f"{item[2]['ma']}: {e}")
            return "lỗi"

    # Nhãn là giá trị dùng chung của project: hai luồng cùng tạo một nhãn mới thì luồng sau nhận 409.
    # Nên đi tuần tự trước một ca cho mỗi nhãn chưa từng gặp, rồi mới chạy song song.
    have = {lb for t in zephyr_all(f"/testcases?projectKey={KEY}") for lb in t.get("labels", [])}
    first, rest = [], []
    for item in cases:
        lbs = set(body(item[2], item[0], ucs_ten, 0, approved, 0)["labels"])
        (first if lbs - have else rest).append(item)
        have |= lbs
    for item in first:
        tally[safe(item)] += 1
    with ThreadPoolExecutor(max_workers=a.luong) as pool:
        for i, r in enumerate(pool.map(safe, rest), 1):
            tally[r] += 1
            if i % 100 == 0:
                print(f"  {i}/{len(rest)} {dict(tally)}", flush=True)
    print(f"Zephyr {KEY}: {dict(tally)}; {len(keys)} ca có khóa.")
    for f in failed:
        print("LỖI", f)
    if failed:
        sys.exit(1)
    if not a.gioi_han:
        retire(load_cases(), st)


DU_PHONG = "Dự phòng (ngoài vòng 1)"


def retire(cases, st):
    """Ca đã lên Zephyr mà không còn trong bộ vòng 1 (đã chuyển sang testcases/_du-phong/):
    không xóa, mà chuyển vào thư mục Dự phòng và đặt Deprecated. Đảo lại được."""
    keep = {c["ma"] for _, _, c in cases}
    folder = ensure_folders([f"/{DU_PHONG}"])[f"/{DU_PHONG}"]
    n = 0
    for t in zephyr_all(f"/testcases?projectKey={KEY}"):
        if t["name"].split(" - ", 1)[0] in keep:
            continue
        if t["status"]["id"] == st["Deprecated"] and (t.get("folder") or {}).get("id") == folder:
            continue
        cur = zephyr("GET", f"/testcases/{t['key']}")
        cur.update({"status": {"id": st["Deprecated"]}, "folder": {"id": folder}})
        zephyr("PUT", f"/testcases/{t['key']}", cur)
        n += 1
    print(f"Dự phòng: {n} ca chuyển sang '{DU_PHONG}', trạng thái Deprecated.")


if __name__ == "__main__":
    main()
