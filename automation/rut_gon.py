#!/usr/bin/env python3
"""Rút bộ test case về tập nhỏ nhất vẫn giữ đủ coverage (vòng chạy 1). Chạy một lần trên bộ đầy đủ.

1. Gộp: các ca chỉ phủ mục "Bỏ" (đã duyệt bỏ trên mobile, luôn Not Executed) của cùng một UC thành một ca.
2. Chọn: set cover tham lam. Đích phủ = mọi mục MF/AF/EX của SRS, mọi màn, mọi câu hỏi mở, mọi mục chung
   (BR-C, NFR, PQ), mọi nhóm của ca chung (PHIEN, PQ, BAOMAT, MANG, QUYEN, GIAODIEN, TRUYCAP, TUONGTHICH,
   HIEUNANG, NGHIEPVU, DEMO), và ở mỗi khu ít nhất một ca Security, Permission, Network.
   Mỗi lượt lấy ca phủ thêm nhiều đích nhất; hòa thì ưu tiên High > Normal > Low, rồi tu-dong > tay > khong-chay.
3. Ghi: ca được chọn ở lại testcases/<khu>.yaml (giữ mã và thứ tự gốc); ca còn lại chuyển sang
   testcases/_du-phong/<khu>.yaml (không đẩy Zephyr, không chạy vòng 1, dùng lại được khi có thời gian).

Chạy: python3 automation/rut_gon.py   (sau đó: python3 automation/testcase.py)
"""
import re
from collections import defaultdict

import yaml

from testcase import KHU, TC, assign, load_cases, load_req

RANK = {"High": 0, "Normal": 1, "Low": 2}
EXEC = {"tu-dong": 0, "tay": 1, "khong-chay": 2}


def main():
    ucs, screens, questions, chung = load_req()
    items = assign(ucs)
    cases = load_cases()
    for _, _, c in cases:  # load_cases gắn owner theo đầu tệp; không ghi cứng vào từng ca
        c.pop("owner", None)

    def bo_only(c):
        s = [v for x in c["muc"] if (c["uc"], x) in items for v in items[(c["uc"], x)]["trang_thai_mobile"]]
        return bool(s) and all(v == "Bỏ" for v in s)

    # 1. Gộp ca "Bỏ" theo UC
    bo = defaultdict(list)
    for k, f, c in cases:
        if k != "CHUNG" and bo_only(c):
            bo[c["uc"]].append((k, f, c))
    merged_away, pool = set(), []
    for uc, group in bo.items():
        if len(group) < 2:
            continue
        k, f, first = group[0]
        muc = list(dict.fromkeys(x for _, _, c in group for x in c["muc"]))
        man = list(dict.fromkeys(m for _, _, c in group for m in c["man"]))
        merged = {**first, "ten": f"Các mục đã duyệt bỏ trên mobile của {uc}: {', '.join(muc)}",
                  "muc": muc, "man": man, "uu_tien": "Low",
                  "buoc": [f"Với từng mục {', '.join(muc)}: tìm trên app chức năng tương ứng ({'; '.join(c['ten'] for _, _, c in group)})."],
                  "mong_doi": "Không có trên mobile, đúng phạm vi đã duyệt (doi-chieu-srs.md ghi Bỏ). Thao tác làm trên web.",
                  "ly_do_khong_chay": "Đã duyệt bỏ trên mobile (doi-chieu-srs.md, trạng thái Bỏ). Gộp từ "
                                      + ", ".join(c["ma"] for _, _, c in group) + "."}
        merged.pop("ghi_chu", None)
        for _, _, c in group:
            merged_away.add(c["ma"])
        pool.append((k, f, merged))
    pool += [(k, f, c) for k, f, c in cases if c["ma"] not in merged_away]

    # 2. Set cover
    def targets(k, c):
        t = set()
        for x in c.get("muc") or []:
            if k == "CHUNG":
                t.add(("CHUNG", x))
            elif (c["uc"], x) in items:
                t.add((c["uc"], x))
        t |= {("MAN", m) for m in c.get("man") or [] if m in screens and screens[m]["loai"] == "màn"}
        t |= {("CH", q) for q in c.get("cau_hoi_mo") or []}
        if k == "CHUNG":
            t.add(("NHOM", re.match(r"TC-CHUNG-([A-Z]+)-", c["ma"]).group(1)))
        if c["loai"] in ("Security", "Permission", "Network"):
            t.add(("LOAI", k, c["loai"]))
        return t

    scored = [(k, f, c, targets(k, c)) for k, f, c in pool]
    left = set().union(*(t for *_, t in scored))
    chosen = set()
    while left:
        k, f, c, t = max(scored, key=lambda p: (len(p[3] & left), -RANK[p[2]["uu_tien"]], -EXEC[p[2]["thuc_thi"]]))
        chosen.add(c["ma"])
        left -= t

    # 3. Ghi lại, giữ thứ tự gốc
    keep, spare = defaultdict(list), defaultdict(list)
    merged_by_ma = {c["ma"]: c for _, _, c in pool}
    for k, f, c in cases:
        if c["ma"] in chosen:
            keep[f].append(merged_by_ma[c["ma"]])
            if merged_by_ma[c["ma"]] is not c:  # bản gộp thay chỗ: giữ bản gốc ở dự phòng
                spare[f].append(c)
        else:
            spare[f].append(c)
    (TC / "_du-phong").mkdir(exist_ok=True)
    for khu, (fname, name) in KHU.items():
        path = TC / f"{fname}.yaml"
        head = {k: v for k, v in yaml.safe_load(path.read_text()).items() if k != "cases"}
        path.write_text(yaml.safe_dump({**head, "cases": keep[path.name]}, allow_unicode=True, sort_keys=False, width=1000))
        (TC / "_du-phong" / f"{fname}.yaml").write_text(yaml.safe_dump(
            {**head, "ghi_chu": "Ca dự phòng: bị loại khỏi vòng 1 bởi automation/rut_gon.py (đích phủ đã có ca khác). "
                                "Không đẩy Zephyr. Ca gộp 'Bỏ' giữ bản gốc ở đây.",
             "cases": spare[path.name]}, allow_unicode=True, sort_keys=False, width=1000))
        print(f"{khu}: giữ {len(keep[path.name])}, dự phòng {len(spare[path.name])}")
    print(f"Tổng giữ {sum(map(len, keep.values()))} / {len(cases)}; gộp {len(merged_away)} ca 'Bỏ'.")


if __name__ == "__main__":
    main()
