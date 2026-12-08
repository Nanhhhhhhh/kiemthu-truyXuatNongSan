#!/usr/bin/env python3
"""Test case: phiếu việc theo khu, kiểm tra, coverage, CSV import Zephyr.

Nguồn chuẩn là testcases/<khu>.yaml (người hoặc agent viết). Script này:
  1. Sinh testcases/_dau-vao/<khu>.yaml: mục SRS, màn, câu hỏi mở mà khu phải phủ. Mỗi mục SRS
     (MF/AF/EX của UC) giao đúng một khu: khu của dòng đối chiếu đầu tiên nhắc nó, không có thì khu
     chiếm nhiều dòng nhất của UC. Nhóm CHUNG phủ BR-C, NFR, phân quyền (requirements/chung.yaml).
  2. Kiểm từng ca: trường bắt buộc, mã, tham chiếu (UC, mục, màn, câu hỏi mở), giá trị cho phép,
     ca chỉ phủ mục "Bỏ" phải khong-chay, và CHỐNG BỊA: mọi chuỗi trong ngoặc kép ở `mong_doi`
     phải có nguyên văn trong tài liệu SUT hoặc mã nguồn apps/mobile/src ở commit ghim.
  3. Coverage: mọi UC, mục MF/AF/EX, màn, câu hỏi mở, mục chung đều có ít nhất một ca.
  4. Không lỗi thì sinh testcases/zephyr_import.csv (Owner = accountId, Coverage = Story key nếu đã có
     automation/stories.json) và testcases/README.md.

Chạy: python3 automation/testcase.py            # mọi khu, thoát 1 nếu còn lỗi
      python3 automation/testcase.py --khu NH   # chỉ kiểm tệp và phần việc của một khu
"""
import argparse
import csv
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "automation/config.json").read_text())
SUT, REV = Path(CFG["sut"]["path"]), CFG["sut"]["commit"]
REQ, TC = ROOT / "requirements", ROOT / "testcases"

KHU = {  # mã khu → (tệp, tên, khóa owners_by_area)
    "CK-XT": ("01-cong-khai-va-xac-thuc", "Công khai và xác thực"),
    "NH": ("02-nong-ho", "Nông hộ"),
    "SX": ("03-quan-ly-san-xuat", "Quản lý – sản xuất"),
    "QL": ("04-quan-ly-nhat-ky-lo-tem", "Quản lý – nhật ký, lô, tem"),
    "QT-NT": ("05-quan-tri-va-nen-tang", "Quản trị đơn vị và nền tảng"),
    "CHUNG": ("06-chung-va-phi-chuc-nang", "Chung và phi chức năng"),
}
LOAI = ["Positive", "Negative", "Boundary", "Security", "Usability", "Accessibility",
        "Compatibility", "Network", "Permission", "Performance"]
UU_TIEN = ["High", "Normal", "Low"]
THUC_THI = ["tu-dong", "tay", "khong-chay"]
MA_RE = re.compile(r"^TC-(MB-[A-Z]{2}-[A-Z]{0,2}\d{2}|TP-[A-ZĐ]+|CHUNG-[A-Z]+)-\d{2,3}$")
QUOTE_RE = re.compile(r"[\"“]([^\"”\n]*)[\"”]")  # ghép mọi cặp ngoặc; chỉ kiểm chuỗi từ 4 ký tự (xem validate)


def git(*args):
    return subprocess.run(["git", "-C", str(SUT), *args], check=True, capture_output=True, text=True).stdout


def norm(s):
    return re.sub(r"\s+", " ", s.replace("“", '"').replace("”", '"')).strip()


def corpus():
    """Văn bản dùng để kiểm chuỗi nguyên văn: tài liệu SRS/mobile và mã nguồn app ở commit ghim."""
    files = [f for f in git("ls-tree", "-r", "--name-only", REV, "docs/srs", "apps/mobile/docs", "apps/mobile/src").split()
             if f.endswith((".md", ".ts", ".tsx"))]
    return norm("\n".join(git("show", f"{REV}:{f}") for f in files))


def load_req():
    ucs = {p.stem: yaml.safe_load(p.read_text()) for p in sorted((REQ / "uc").glob("UC_*.yaml"))}
    screens = {s["ma"]: s for s in yaml.safe_load((REQ / "man-hinh.yaml").read_text())}
    questions = {q["ma"]: q for q in yaml.safe_load((REQ / "cau-hoi-mo.yaml").read_text())}
    chung = {c["ma"]: c for c in yaml.safe_load((REQ / "chung.yaml").read_text())}
    return ucs, screens, questions, chung


def assign(ucs):
    """(uc, mục) → khu, kèm trạng thái mobile, màn, ghi chú của mọi dòng đối chiếu nhắc mục đó."""
    out = {}
    for code, uc in ucs.items():
        rows = uc["doi_chieu"]
        main = Counter(r["khu"] for r in rows).most_common(1)[0][0]
        items = [(k, x) for k in ("luong_chinh", "luong_thay_the", "ngoai_le") for x in uc[k]]
        for kind, x in items:
            hit = [r for r in rows if x["ma"] in r["ma_muc"]]
            out[(code, x["ma"])] = {
                "khu": hit[0]["khu"] if hit else main,
                "mo_ta": x.get("ten") or x.get("Điều kiện phát sinh") or x.get("Điều kiện / Hành động", ""),
                "xu_ly_srs": x.get("Xử lý hệ thống", ""),
                "thong_bao": x.get("thong_bao_nguyen_van", []),
                "trang_thai_mobile": [r["trang_thai"] for r in hit] or ["(chưa đối chiếu)"],
                "man": sorted({m for r in hit for m in r["man"]}),
                "ghi_chu": [r["ghi_chu"] for r in hit if r["ghi_chu"]],
                "nguon": x["nguon"],
            }
    return out


def work_orders(ucs, screens, questions, chung, items):
    owners = CFG["owners_by_area"]
    (TC / "_dau-vao").mkdir(parents=True, exist_ok=True)
    for khu, (fname, name) in KHU.items():
        wo = {"khu": khu, "ten_khu": name, "owner": owners.get(fname, ""),
              "tep_test_case": f"testcases/{fname}.yaml", "phien_ban_sut": REV}
        if khu == "CHUNG":
            wo["muc_chung_can_phu"] = [{"ma": c["ma"], "noi_dung": c["noi_dung"], "nguon": c["nguon"]} for c in chung.values()]
            wo["nguon_ca_chung"] = "apps/mobile/docs/huong-dan-kiem-thu.md mục 5 (quyền, mạng, phiên và phân quyền, giao diện, đối chiếu web)"
        else:
            by_uc = defaultdict(list)
            for (uc, ma), v in items.items():
                if v["khu"] == khu:
                    by_uc[uc].append({"ma": ma, **v})
            wo["uc"] = [{"ma": uc, "ten": ucs[uc]["ten"], "tep_yeu_cau": f"requirements/uc/{uc}.yaml",
                         "muc_can_phu": [{k: v for k, v in x.items() if k != "khu"} for x in xs]}
                        for uc, xs in sorted(by_uc.items())]
            wo["man_can_phu"] = [{"ma": s["ma"], "ten": s["ten"], "nguon": s["nguon"]}
                                 for s in screens.values() if s["khu"] == khu]
            wo["cau_hoi_mo_can_phu"] = [{"ma": q["ma"], "tieu_de": q["tieu_de"], "man": q["man"]}
                                        for q in questions.values() if q["khu"] == khu]
        (TC / "_dau-vao" / f"{fname}.yaml").write_text(
            yaml.safe_dump(wo, allow_unicode=True, sort_keys=False, width=1000))


def load_cases(only=None):
    out = []
    for khu, (fname, _) in KHU.items():
        if only and khu != only:
            continue
        p = TC / f"{fname}.yaml"
        if p.exists():
            doc = yaml.safe_load(p.read_text()) or {}
            for c in doc.get("cases") or []:
                c.setdefault("owner", doc.get("owner") or CFG["owners_by_area"].get(fname))
                out.append((khu, p.name, c))
    return out


def validate(cases, ucs, screens, questions, chung, items, text):
    errs, seen = [], Counter(c.get("ma") for _, _, c in cases)
    for khu, fname, c in cases:
        where = f"{fname}:{c.get('ma', '?')}"
        def e(msg):
            errs.append(f"{where}: {msg}")
        for f in ("ma", "ten", "uc", "muc", "man", "loai", "uu_tien", "thuc_thi", "tien_dieu_kien", "buoc", "mong_doi"):
            if c.get(f) in (None, "", []) and not (f == "man" and khu == "CHUNG"):
                e(f"thiếu `{f}`")
        ma = c.get("ma", "")
        if not MA_RE.match(ma):
            e(f"mã sai dạng (TC-<mã màn>-NN hoặc TC-CHUNG-<NHÓM>-NN): {ma}")
        if seen[ma] > 1:
            e("mã trùng")
        m = MA_RE.match(ma)
        if m and m.group(1).startswith(("MB-", "TP-")) and m.group(1) not in (c.get("man") or []):
            e(f"màn trong mã ({m.group(1)}) không có trong `man`")
        uc, muc = c.get("uc"), c.get("muc") or []
        if khu == "CHUNG":
            bad = [x for x in muc if x not in chung]
            if bad:
                e(f"`muc` không có trong requirements/chung.yaml: {bad}")
            if uc != "CHUNG":
                e("ca nhóm chung phải có uc: CHUNG")
        elif uc not in ucs:
            e(f"UC không tồn tại: {uc}")
        else:
            known = {x["ma"] for k in ("luong_chinh", "luong_thay_the", "ngoai_le", "quy_tac") for x in ucs[uc][k]}
            bad = [x for x in muc if x not in known and not re.match(r"^MH\d{2}$", x)]
            if bad:
                e(f"`muc` không có trong {uc}: {bad}")
            sts = [s for x in muc if (uc, x) in items for s in items[(uc, x)]["trang_thai_mobile"]]
            if sts and all(s == "Bỏ" for s in sts) and c.get("thuc_thi") != "khong-chay":
                e("mọi mục phủ đều 'Bỏ' (đã duyệt bỏ trên mobile) → thuc_thi phải là khong-chay (quyết định 1)")
        for x in c.get("man") or []:
            if x not in screens:
                e(f"màn không tồn tại: {x}")
        for x in c.get("cau_hoi_mo") or []:
            if x not in questions:
                e(f"câu hỏi mở không tồn tại: {x}")
        if c.get("loai") not in LOAI:
            e(f"`loai` phải thuộc {LOAI}")
        if c.get("uu_tien") not in UU_TIEN:
            e(f"`uu_tien` phải thuộc {UU_TIEN}")
        if c.get("thuc_thi") not in THUC_THI:
            e(f"`thuc_thi` phải thuộc {THUC_THI}")
        if c.get("thuc_thi") == "khong-chay" and not c.get("ly_do_khong_chay"):
            e("khong-chay phải có `ly_do_khong_chay`")
        if c.get("owner") not in CFG["accounts"] or not str(CFG["accounts"].get(c.get("owner"), "")).startswith("712020:"):
            e(f"owner không có accountId trong config: {c.get('owner')}")
        if not isinstance(c.get("buoc"), list):
            e("`buoc` phải là danh sách")
        for q in QUOTE_RE.findall(str(c.get("mong_doi", ""))):
            if len(q.strip()) >= 4 and norm(q) not in text:
                e(f"chuỗi nguyên văn không có trong SRS/đặc tả/mã nguồn: \"{q}\"")
    return errs


def coverage(cases, ucs, screens, questions, chung, items, only=None):
    cov = defaultdict(list)
    for khu, _, c in cases:
        for x in c.get("muc") or []:
            cov[("CHUNG" if khu == "CHUNG" else c.get("uc"), x)].append(c["ma"])
        cov[("UC", c.get("uc"))].append(c["ma"])
        for x in c.get("man") or []:
            cov[("MAN", x)].append(c["ma"])
        for x in c.get("cau_hoi_mo") or []:
            cov[("CH", x)].append(c["ma"])
    gaps = []
    def want(key, label, khu):
        if (only is None or khu == only) and not cov[key]:
            gaps.append((khu, label))
    for (uc, ma), v in items.items():
        want((uc, ma), f"{uc} {ma}", v["khu"])
    for uc in ucs:
        main = Counter(r["khu"] for r in ucs[uc]["doi_chieu"]).most_common(1)[0][0]
        want(("UC", uc), f"UC {uc}", main)
    for s in screens.values():
        if s["loai"] == "màn":
            want(("MAN", s["ma"]), f"màn {s['ma']}", s["khu"])
    for q in questions.values():
        want(("CH", q["ma"]), f"câu hỏi mở {q['ma']}", q["khu"])
    for x in chung:
        want(("CHUNG", x), f"mục chung {x}", "CHUNG")
    return cov, gaps


def export(cases, ucs):
    stories = json.loads((ROOT / "automation/stories.json").read_text()) if (ROOT / "automation/stories.json").exists() else {}
    path = TC / "zephyr_import.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(["Name", "Objective", "Precondition", "Folder", "Priority", "Labels", "Owner",
                    "Coverage (Issues)", "Step", "Test Data", "Expected Result"])
        for khu, _, c in cases:
            uc = c["uc"]
            folder = f"/{KHU[khu][1]}/" + (f"{uc} – {ucs[uc]['ten']}" if uc in ucs else c["loai"])
            obj = f"{uc} {', '.join(c['muc'])}" + (f" · màn {', '.join(c['man'])}" if c.get("man") else "") + \
                  (f" · câu hỏi mở {', '.join(c['cau_hoi_mo'])}" if c.get("cau_hoi_mo") else "")
            if c.get("ghi_chu"):
                obj += f" · Ghi chú: {c['ghi_chu']}"
            if c["thuc_thi"] == "khong-chay":
                obj += f" · KHÔNG CHẠY: {c['ly_do_khong_chay']}"
            labels = [c["loai"], f"khu-{khu}", c["thuc_thi"]] + (["cau-hoi-mo"] if c.get("cau_hoi_mo") else [])
            w.writerow([f"{c['ma']} - {c['ten']}", obj, c["tien_dieu_kien"], folder, c["uu_tien"], " ".join(labels),
                        CFG["accounts"][c["owner"]], stories.get(uc, ""),
                        "\n".join(f"{i}. {s}" for i, s in enumerate(c["buoc"], 1)), c.get("du_lieu", ""), c["mong_doi"]])
    return path, bool(stories)


def readme(cases, ucs, cov, gaps, errs, has_stories):
    L = ["# Test case app mobile", "",
         f"Nguồn chuẩn: `testcases/<khu>.yaml`. CSV Zephyr và tệp này sinh bởi `automation/testcase.py` (SUT `{REV}`). "
         "Phiếu việc từng khu ở `_dau-vao/`.", "",
         f"**Tổng {len(cases)} ca.** Lỗi kiểm tra: {len(errs)}. Lỗ hổng coverage: {len(gaps)}."
         + ("" if has_stories else " Cột Coverage của CSV còn trống tới khi có `automation/stories.json` (bước 4)."), "",
         "## Theo khu", "", "| Khu | Owner | Ca | Tự động | Tay | Không chạy | High |", "|---|---|---|---|---|---|---|"]
    for khu, (_, name) in KHU.items():
        cs = [c for k, _, c in cases if k == khu]
        t = Counter(c["thuc_thi"] for c in cs)
        owners = ", ".join(sorted({c["owner"] for c in cs}))
        L.append(f"| {name} | {owners} | {len(cs)} | {t['tu-dong']} | {t['tay']} | {t['khong-chay']} | "
                 f"{sum(c['uu_tien'] == 'High' for c in cs)} |")
    L += ["", "## Theo loại", "", "| Loại | Ca |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in Counter(c["loai"] for _, _, c in cases).most_common()]
    L += ["", "## Theo owner", "", "| Owner | Ca |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in Counter(c["owner"] for _, _, c in cases).most_common()]
    L += ["", "## Coverage theo UC", "", "| UC | Tên | Ca |", "|---|---|---|"]
    L += [f"| {uc} | {ucs[uc]['ten']} | {len(set(cov[('UC', uc)]))} |" for uc in ucs]
    if gaps:
        L += ["", "## Lỗ hổng coverage", ""] + [f"- [{k}] {g}" for k, g in gaps]
    if errs:
        L += ["", "## Lỗi kiểm tra", ""] + [f"- {x}" for x in errs]
    (TC / "README.md").write_text("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--khu", choices=list(KHU))
    a = ap.parse_args()
    ucs, screens, questions, chung = load_req()
    items = assign(ucs)
    if a.khu is None:  # chạy theo khu (agent song song) không ghi tệp dùng chung
        work_orders(ucs, screens, questions, chung, items)
    cases = load_cases(a.khu)
    errs = validate(cases, ucs, screens, questions, chung, items, corpus())
    cov, gaps = coverage(cases, ucs, screens, questions, chung, items, a.khu)
    for x in errs:
        print("LỖI", x)
    for k, g in gaps:
        print("THIẾU", f"[{k}]", g)
    print(f"{len(cases)} ca, {len(errs)} lỗi, {len(gaps)} lỗ hổng coverage" + (f" (khu {a.khu})" if a.khu else ""))
    if a.khu is None:
        if not errs and not gaps:
            path, has = export(cases, ucs)
            print(f"Đã sinh {path.relative_to(ROOT)}")
        else:
            has = (ROOT / "automation/stories.json").exists()
        readme(cases, ucs, cov, gaps, errs, has)
    sys.exit(1 if errs or gaps else 0)


if __name__ == "__main__":
    main()
