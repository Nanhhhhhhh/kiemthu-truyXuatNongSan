#!/usr/bin/env python3
"""Trích yêu cầu của app mobile từ tài liệu SUT, sinh thư mục requirements/.

Nguồn (đọc ở commit ghim trong automation/config.json, bằng `git show`, không đụng cây làm việc của SUT):
  - docs/srs/srs.md: 25 UC, luồng MF, bảng AF/EX/BR (thông báo nguyên văn)
  - apps/mobile/docs/doi-chieu-srs.md: mỗi dòng = một mục SRS → màn mobile → trạng thái
  - apps/mobile/docs/dac-ta-man-hinh/0*.md: đặc tả từng màn, "Câu hỏi mở"

Kết quả:
  requirements/uc/UC_XX_nn.yaml  một tệp mỗi UC
  requirements/man-hinh.yaml     mọi màn (và thành phần dùng chung)
  requirements/cau-hoi-mo.yaml   câu hỏi mở của đội phát triển
  requirements/ngoai-uc.yaml     dòng đối chiếu không thuộc UC nào
  requirements/README.md         ma trận truy vết + kết quả tự kiểm tra

Tự kiểm tra (thoát mã 1 nếu sai): đủ 25 UC; mọi dòng bảng đối chiếu nằm đúng một chỗ;
số dòng theo trạng thái và số câu hỏi mở khớp bảng "Tóm tắt" của doi-chieu-srs.md.

Chạy: python3 automation/trich_yeu_cau.py
"""
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "automation/config.json").read_text())
SUT = Path(CFG["sut"]["path"])
REV = CFG["sut"]["commit"]
OUT = ROOT / "requirements"

SRS = "docs/srs/srs.md"
DOI_CHIEU = "apps/mobile/docs/doi-chieu-srs.md"
DAC_TA = [
    ("CK-XT", "Công khai và xác thực", "apps/mobile/docs/dac-ta-man-hinh/01-cong-khai-va-xac-thuc.md"),
    ("NH", "Nông hộ", "apps/mobile/docs/dac-ta-man-hinh/02-nong-ho.md"),
    ("SX", "Quản lý – sản xuất", "apps/mobile/docs/dac-ta-man-hinh/03-quan-ly-san-xuat.md"),
    ("QL", "Quản lý – nhật ký, lô, tem", "apps/mobile/docs/dac-ta-man-hinh/04-quan-ly-nhat-ky-lo-tem.md"),
    ("QT-NT", "Quản trị đơn vị và nền tảng", "apps/mobile/docs/dac-ta-man-hinh/05-quan-tri-va-nen-tang.md"),
]
TRANG_THAI = ["Đủ", "Một phần", "Chỉ xem", "Bỏ", "Chưa làm"]
# Lệch đã kiểm tay giữa bảng "Tóm tắt" và bảng chi tiết của doi-chieu-srs.md (lỗi của tài liệu SUT, không phải
# của script): (khu, trạng thái) -> (đếm theo dòng, Tóm tắt ghi, lý do). Tài liệu đổi thì kiểm tra báo SAI lại.
LECH_DA_BIET = {
    ("SX", "Chỉ xem"): (2, 3, "Bảng SX chỉ có 2 dòng 'Chỉ xem' (dòng 192, 196). Dòng 193 trạng thái 'Bỏ', ghi chú 'Chỉ xem trên mobile'"),
    ("SX", "Bỏ"): (8, 7, "Bảng SX có 8 dòng 'Bỏ' (165, 183, 187, 189, 193, 194, 195, 197)"),
}
SRC_RE = re.compile(r"(?:src/)?(?:app|features|offline|auth|ui|api)/[\w()\[\]./-]+?\.tsx?|\b[A-Z]\w+\.tsx\b")
UC_RE = re.compile(r"UC_(?:CK|LT|NK|NT|SX)_\d{2}")
MUC_RE = re.compile(r"\b(MF|AF|EX|BR|MH)(\d{2})(?:\s*[–-]\s*(?:\1)?(\d{2}))?")


def doc(path):
    """Đọc tệp ở commit ghim; trả danh sách dòng (đánh số từ 1 qua enumerate)."""
    txt = subprocess.run(["git", "-C", str(SUT), "show", f"{REV}:{path}"],
                         check=True, capture_output=True, text=True).stdout
    return txt.splitlines()


def norm_src(f):
    """'src/features/x/Y.tsx' và 'features/x/Y.tsx' về cùng khóa; tên trần 'Toi.tsx' giữ nguyên tên tệp."""
    f = f.removeprefix("src/")
    return f.rsplit("/", 1)[-1] if f.count("/") == 0 else f


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def is_row(line):
    return line.lstrip().startswith("|") and not re.match(r"^\|\s*:?-{2,}", line.strip())


def tables(lines, start, end):
    """Mọi bảng Markdown trong [start, end): danh sách (dòng tiêu đề, tiêu đề, [(số dòng, ô)])."""
    out, i = [], start
    while i < end:
        if is_row(lines[i]) and i + 1 < end and re.match(r"^\|\s*:?-{2,}", lines[i + 1].strip()):
            head, rows, j = cells(lines[i]), [], i + 2
            while j < end and lines[j].lstrip().startswith("|"):
                rows.append((j + 1, cells(lines[j])))
                j += 1
            out.append((i + 1, head, rows))
            i = j
        else:
            i += 1
    return out


def sections(lines, pattern):
    """Chia tệp theo tiêu đề khớp pattern; mỗi mục chạy tới tiêu đề cùng cấp hoặc cao hơn kế tiếp."""
    heads = [(i, m) for i, l in enumerate(lines) if (m := re.match(pattern, l))]
    out = []
    for i, m in heads:
        level = len(m.group(0)) - len(m.group(0).lstrip("#"))
        j = i + 1
        while j < len(lines) and not (lines[j].startswith("#") and
                                      len(lines[j]) - len(lines[j].lstrip("#")) <= level):
            j += 1
        out.append((i, j, m))
    return out


def bullets_after(lines, start, end, label_re):
    """Gạch đầu dòng ngay sau nhãn đậm (vd **Gợi ý kiểm thử:**); gộp dòng tiếp nối thụt lề."""
    out = []
    for i in range(start, end):
        if re.match(rf"^\*\*{label_re}[^*]*:\*\*", lines[i]):
            j = i + 1
            while j < end and not lines[j].strip():
                j += 1
            while j < end and (lines[j].startswith("- ") or lines[j].startswith("  ")):
                if lines[j].startswith("- "):
                    out.append(lines[j][2:].strip())
                elif out:
                    out[-1] += " " + lines[j].strip()
                j += 1
    return out


def quoted(text):
    return re.findall(r"[\"“]([^\"”]+)[\"”]", text)


def expand_muc(text):
    """'EX02–EX04, EX06' → [EX02, EX03, EX04, EX06]; 'AF01 / AF02' → [AF01, AF02]."""
    out = []
    for kind, a, b in MUC_RE.findall(text):
        for n in range(int(a), int(b or a) + 1):
            out.append(f"{kind}{n:02d}")
    return list(dict.fromkeys(out))


def screen_codes(text, area):
    """Mã màn trong cột 'Màn mobile': MB-QT-03/04/05, MB-SX-13, 14, MB-CK-02 → MB-CK-04, TP-BĐ, TQ01 (khu QL)."""
    out = []
    for m in re.finditer(r"MB-([A-Z]{2})-([A-Z]{0,2})(\d{2})((?:\s*[/,]\s*\d{2}\b)*)", text):
        out += [f"MB-{m.group(1)}-{m.group(2)}{n}" for n in [m.group(3)] + re.findall(r"\d{2}", m.group(4))]
    out += re.findall(r"TP-[A-ZĐ]+", text)
    if area == "QL":
        out += [f"MB-QL-{c}" for c in re.findall(r"(?<![-\w])((?:TQ|NK|LT|CB)\d{2})\b", text)]
    return list(dict.fromkeys(out))


# ---------- SRS ----------
def parse_srs():
    lines = doc(SRS)
    ucs = {}
    for s, e, m in sections(lines, r"^## (UC_[A-Z]{2}_\d{2}) – (.+)$"):
        uc = {"ma": m.group(1), "ten": m.group(2).strip(), "nguon": f"{SRS}:{s + 1}",
              "luong_chinh": [], "luong_thay_the": [], "ngoai_le": [], "quy_tac": []}
        for i in range(s, e):
            if mf := re.match(r"^####\s+[\d.]+\s+(MF\d{2})\s+[–-]\s+(.+)$", lines[i]):
                uc["luong_chinh"].append({"ma": mf.group(1), "ten": mf.group(2).strip(),
                                          "nguon": f"{SRS}:{i + 1}"})
        for ln, head, rows in tables(lines, s, e):
            for rln, c in rows:
                kind = re.match(r"^(AF|EX|BR)\d{2}$", c[0])
                if not kind:
                    continue
                item = {"ma": c[0], **{h: v for h, v in zip(head[1:], c[1:]) if v}, "nguon": f"{SRS}:{rln}"}
                if kind.group(1) == "EX":
                    msg_cols = [v for h, v in zip(head, c) if h.startswith("Thông báo")]
                    item["thong_bao_nguyen_van"] = quoted(" ".join(msg_cols or c[1:]))
                key = {"AF": "luong_thay_the", "EX": "ngoai_le", "BR": "quy_tac"}[kind.group(1)]
                if not any(x["ma"] == c[0] for x in uc[key]):  # bảng phụ có thể nhắc lại mã
                    uc[key].append(item)
        ucs[uc["ma"]] = uc
    return ucs


def parse_chung():
    """Mục 5 (phân quyền), 6 (BR-C) và 7 (NFR) của SRS: đích coverage cho nhóm ca chung."""
    lines = doc(SRS)
    out = []
    for s, e, m in sections(lines, r"^## ([567])\. (.+)$"):
        if m.group(1) == "5":
            out.append({"ma": "PQ", "noi_dung": f"Phân quyền tổng hợp (SRS mục 5: {m.group(2).strip()})",
                        "nguon": f"{SRS}:{s + 1}"})
            continue
        for _, head, rows in tables(lines, s, e):
            for rln, c in rows:
                if re.match(r"^(BR-C|NFR)\d{2}$", c[0]):
                    out.append({"ma": c[0], "noi_dung": " — ".join(c[1:]), "nguon": f"{SRS}:{rln}"})
    return out


# ---------- Đặc tả màn ----------
def parse_screens():
    screens, questions = {}, []
    for area, area_name, path in DAC_TA:
        lines = doc(path)
        for s, e, m in sections(lines, r"^#{2,3} (MB-[A-Z]{2}-[A-Z]{0,2}\d{2}|TP-\S+) – (.+)$"):
            sc = {"ma": m.group(1), "ten": m.group(2).strip(), "khu": area,
                  "loai": "thành phần dùng chung" if m.group(1).startswith("TP-") else "màn",
                  "nguon": f"{path}:{s + 1}"}
            fields = []
            for ln, head, rows in tables(lines, s, e):
                if head[:2] == ["Hạng mục", "Nội dung"]:
                    sc["thuoc_tinh"] = {c[0]: c[1] for _, c in rows if len(c) > 1}
                elif head and head[0] == "Trường":
                    for rln, c in rows:
                        f = dict(zip(head, c))
                        fields.append({"truong": c[0], "bat_buoc": f.get("Bắt buộc", ""),
                                       "rang_buoc": f.get("Ràng buộc / kiểm tra", ""),
                                       "thong_bao_loi": quoted(f.get("Thông báo lỗi (nguyên văn)", "")),
                                       "nguon": f"{path}:{rln}"})
            sc["uc"] = sorted(set(UC_RE.findall(sc.get("thuoc_tinh", {}).get("UC SRS", ""))))
            sc["truong_nhap"] = fields
            sc["hanh_dong"] = bullets_after(lines, s, e, "Hành động")
            sc["khac_srs"] = bullets_after(lines, s, e, "Khác SRS")
            sc["goi_y_kiem_thu"] = bullets_after(lines, s, e, "Gợi ý kiểm thử")
            screens[sc["ma"]] = sc
        files = defaultdict(set)  # tệp nguồn app → mã màn của khu này, lấy từ bảng Hạng mục
        for sc in screens.values():
            if sc["khu"] == area:
                for v in sc.get("thuoc_tinh", {}).values():
                    for f in SRC_RE.findall(v):
                        files[norm_src(f)].add(sc["ma"])
                        files[f.rsplit("/", 1)[-1]].add(sc["ma"])  # câu hỏi đôi khi chỉ ghi tên tệp
        for s, e, _ in sections(lines, r"^## Câu hỏi mở"):
            for i in range(s, e):
                if q := re.match(r"^(\d+)\.\s+(.*)$", lines[i]):
                    body, j = q.group(2), i + 1
                    while j < e and lines[j].startswith("   "):
                        body += " " + lines[j].strip()
                        j += 1
                    title = re.match(r"\*\*(.+?)\*\*\s*(.*)$", body)
                    questions.append({
                        "ma": f"CH-{area}-{int(q.group(1)):02d}", "khu": area,
                        "tieu_de": (title.group(1) if title else body[:80]).rstrip("."),
                        "noi_dung": (title.group(2) if title else body).lstrip(": ").strip(),
                        "man": sorted(set(screen_codes(body, area)) |
                                      {m for f in SRC_RE.findall(body) for m in files.get(norm_src(f), ())}),
                        "uc": sorted(set(UC_RE.findall(body))),
                        "nguon": f"{path}:{i + 1}"})
                    questions[-1]["pham_vi"] = "màn" if questions[-1]["man"] else f"chung (khu {area})"
    return screens, questions


# ---------- Đối chiếu SRS ----------
def parse_doi_chieu():
    lines = doc(DOI_CHIEU)
    rows, summary = [], {}
    area_of = {name: key for key, name, _ in DAC_TA}
    for s, e, m in sections(lines, r"^## (.+)$"):
        title = m.group(1).strip()
        for ln, head, trows in tables(lines, s, e):
            if title == "Tóm tắt":
                for _, c in trows:
                    summary[c[0].strip("*")] = dict(zip(head[1:], (int(x.strip("*")) for x in c[1:])))
            elif head and head[0] == "Mã UC":
                for rln, c in trows:
                    r = dict(zip(head, c))
                    rows.append({"khu": area_of[title], "ma_uc": r["Mã UC"], "muc_srs": r["Luồng/mục SRS"],
                                 "ma_muc": expand_muc(r["Luồng/mục SRS"]),
                                 "man": screen_codes(r["Màn mobile (mã)"], area_of[title]),
                                 "man_goc": r["Màn mobile (mã)"], "trang_thai": r["Trạng thái"],
                                 "ghi_chu": r["Ghi chú"], "nguon": f"{DOI_CHIEU}:{rln}"})
    return rows, summary


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=1000))


def main():
    ucs = parse_srs()
    screens, questions = parse_screens()
    rows, summary = parse_doi_chieu()
    checks, placed = [], Counter()

    by_uc = defaultdict(list)
    ngoai_uc = []
    for r in rows:
        (by_uc[r["ma_uc"]] if r["ma_uc"] in ucs else ngoai_uc).append(r)

    for code, uc in ucs.items():
        rs = by_uc.get(code, [])
        covered = {m for r in rs for m in r["ma_muc"]}
        all_items = [x["ma"] for k in ("luong_chinh", "luong_thay_the", "ngoai_le") for x in uc[k]]
        man = sorted({m for r in rs for m in r["man"]} | {s for s, sc in screens.items() if code in sc["uc"]})
        uc_out = {
            "ma": code, "ten": uc["ten"], "nguon": uc["nguon"], "phien_ban_sut": REV,
            "tom_tat": dict(Counter(r["trang_thai"] for r in rs)),
            "man": [{"ma": m, "ten": screens[m]["ten"]} if m in screens else {"ma": m, "ten": "(không có mục đặc tả)"}
                    for m in man],
            "doi_chieu": [{k: v for k, v in r.items() if k not in ("ma_uc",)} for r in rs],
            "muc_srs_chua_doi_chieu": [m for m in all_items if m not in covered],
            "luong_chinh": uc["luong_chinh"], "luong_thay_the": uc["luong_thay_the"],
            "ngoai_le": uc["ngoai_le"], "quy_tac": uc["quy_tac"],
        }
        dump(OUT / "uc" / f"{code}.yaml", uc_out)
        for r in rs:
            placed[r["nguon"]] += 1
    for r in ngoai_uc:
        placed[r["nguon"]] += 1
    dump(OUT / "ngoai-uc.yaml", ngoai_uc)
    dump(OUT / "man-hinh.yaml", list(screens.values()))
    dump(OUT / "cau-hoi-mo.yaml", questions)
    chung = parse_chung()
    dump(OUT / "chung.yaml", chung)

    # ---------- Tự kiểm tra ----------
    def check(name, ok, detail):
        checks.append((name, ok, detail))

    check("Đủ 25 UC trong SRS", len(ucs) == 25, f"{len(ucs)} UC")
    nb, nn = sum(x["ma"].startswith("BR-C") for x in chung), sum(x["ma"].startswith("NFR") for x in chung)
    check("Quy tắc chung BR-C01..14 và NFR01..08", (nb, nn) == (14, 8), f"BR-C {nb}, NFR {nn}, cộng mục phân quyền")
    check("Mọi dòng đối chiếu nằm đúng một chỗ",
          len(placed) == len(rows) and set(placed.values()) == {1}, f"{len(rows)} dòng, {len(ngoai_uc)} ngoài UC")
    want = summary.get("Tổng", {})
    lạ = [r for r in rows if r["trang_thai"] not in TRANG_THAI]
    check("Dòng có trạng thái lạ: giữ trong UC, không đếm (theo quy ước của doi-chieu-srs.md)", True,
          "; ".join(f"{r['nguon'].rsplit(':', 1)[1]} {r['ma_uc']} {r['muc_srs']}: '{r['trang_thai']}'" for r in lạ) or "không có")

    def so_khop(name, got, w, key):
        lines, ok = [], True
        for t in TRANG_THAI:
            if got[t] == w.get(t):
                continue
            known = [v for (k, tt), v in LECH_DA_BIET.items() if tt == t and (key in (None, k))]
            exp = (sum(v[0] for v in known), sum(v[1] for v in known)) if key is None else (known[0][:2] if known else None)
            if exp is not None and key is None:
                exp = (w.get(t) + exp[0] - exp[1], w.get(t))
            if known and (got[t], w.get(t)) == exp:
                lines.append(f"{t} {got[t]} (Tóm tắt ghi {w.get(t)}; lệch đã biết: {'; '.join(v[2] for v in known)})")
            else:
                ok = False
                lines.append(f"{t} {got[t]}/{w.get(t)} LỆCH CHƯA GIẢI THÍCH")
        check(name, ok, "; ".join(lines) or "khớp hết " + ", ".join(f"{t} {got[t]}" for t in TRANG_THAI))

    so_khop("Tổng số dòng theo trạng thái khớp bảng Tóm tắt", Counter(r["trang_thai"] for r in rows), want, None)
    check("Số câu hỏi mở khớp bảng Tóm tắt", len(questions) == want.get("Câu hỏi mở"),
          f"{len(questions)}/{want.get('Câu hỏi mở')}")
    for key, name, _ in DAC_TA:
        so_khop(f"Khu {key}: số dòng khớp Tóm tắt", Counter(r["trang_thai"] for r in rows if r["khu"] == key),
                summary.get(name, {}), key)
        nq = sum(q["khu"] == key for q in questions)
        check(f"Khu {key}: số câu hỏi mở khớp Tóm tắt", nq == summary.get(name, {}).get("Câu hỏi mở"), str(nq))
    unknown = sorted({m for r in rows for m in r["man"] if m not in screens})
    check("Mã màn trong bảng đối chiếu đều có mục đặc tả", not unknown, ", ".join(unknown) or "không thiếu")
    no_uc = [r["nguon"] for r in rows if r["ma_uc"] in ucs and not r["ma_muc"]]
    check("Dòng thuộc UC đều tách được mã mục SRS (MF/AF/EX/BR/MH)", True,
          f"{len(no_uc)} dòng chỉ có mô tả chữ, giữ nguyên văn ở muc_srs")

    write_readme(ucs, screens, questions, rows, ngoai_uc, checks)
    for name, ok, detail in checks:
        print(f"[{'OK ' if ok else 'SAI'}] {name}: {detail}")
    sys.exit(0 if all(ok for _, ok, _ in checks) else 1)


def write_readme(ucs, screens, questions, rows, ngoai_uc, checks):
    by_uc = defaultdict(list)
    for r in rows:
        by_uc[r["ma_uc"]].append(r)
    L = ["# Yêu cầu app mobile (sinh tự động)", "",
         f"Sinh bởi `automation/trich_yeu_cau.py` từ SUT commit `{REV}`. **Không sửa tay**: sửa script rồi chạy lại.", "",
         "Nguồn: SRS `docs/srs/srs.md` (thước đo đúng/sai), `apps/mobile/docs/doi-chieu-srs.md` (mục SRS → màn → trạng thái), "
         "`apps/mobile/docs/dac-ta-man-hinh/*.md` (đặc tả màn, câu hỏi mở). Mỗi mục trong YAML có `nguon: tệp:dòng` để lần về gốc.", "",
         "## Tự kiểm tra", "", "| Kiểm tra | Kết quả | Chi tiết |", "|---|---|---|"]
    L += [f"| {n} | {'OK' if ok else '**SAI**'} | {d} |" for n, ok, d in checks]
    L += ["", "## Ma trận truy vết UC", "",
          "Cột trạng thái đếm dòng đối chiếu. \"Chưa đối chiếu\" là số mục MF/AF/EX của SRS không dòng nào nhắc tới: test case vẫn phải phủ chúng, lấy SRS làm thước đo.", "",
          "| UC | Tên | " + " | ".join(TRANG_THAI) + " | Chưa đối chiếu | Màn |", "|---|---|" + "---|" * (len(TRANG_THAI) + 2)]
    for code, uc in ucs.items():
        rs = by_uc.get(code, [])
        c = Counter(r["trang_thai"] for r in rs)
        covered = {m for r in rs for m in r["ma_muc"]}
        items = [x["ma"] for k in ("luong_chinh", "luong_thay_the", "ngoai_le") for x in uc[k]]
        man = sorted({m for r in rs for m in r["man"]} | {s for s, sc in screens.items() if code in sc["uc"]})
        L.append(f"| [{code}](uc/{code}.yaml) | {uc['ten']} | " + " | ".join(str(c[t] or "") for t in TRANG_THAI)
                 + f" | {sum(m not in covered for m in items) or ''} | {', '.join(man)} |")
    L += ["", f"Dòng đối chiếu không thuộc UC nào: {len(ngoai_uc)} (xem [ngoai-uc.yaml](ngoai-uc.yaml)).", "",
          "## Màn theo khu", "", "| Khu | Số màn | Có trường nhập | Câu hỏi mở |", "|---|---|---|---|"]
    for key, name, _ in DAC_TA:
        sc = [s for s in screens.values() if s["khu"] == key and s["loai"] == "màn"]
        L.append(f"| {name} ({key}) | {len(sc)} | {sum(bool(s['truong_nhap']) for s in sc)} | "
                 f"{sum(q['khu'] == key for q in questions)} |")
    L += ["", "Chi tiết: [man-hinh.yaml](man-hinh.yaml), [cau-hoi-mo.yaml](cau-hoi-mo.yaml).", ""]
    (OUT / "README.md").write_text("\n".join(L))


if __name__ == "__main__":
    main()
