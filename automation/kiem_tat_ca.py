#!/usr/bin/env python3
"""Kiểm toàn bộ sản phẩm vòng 1 bằng một lệnh. Thoát 1 nếu có bất kỳ chỗ lệch nào.

Hai chiều đối chiếu, cùng neo vào nguồn chuẩn (testcases/*.yaml, results/vong1_execution.json, results/bugs.yaml):
  1. Nguồn ↔ Jira/Zephyr: chạy song song 5 lệnh kiểm sẵn có (cần token Jira/Zephyr) và kiem_slide.py.
  2. Nguồn ↔ báo cáo: sinh lại BAO_CAO_KIEM_THU.md, BAO_CAO_KIEM_THU.html và chữ của bộ slide trong bộ nhớ,
     so với tệp đang có trong repo; kèm đếm độc lập Pass/Fail/Not Executed/Bug so với số bộ sinh dùng.

Chạy: python3 automation/kiem_tat_ca.py            (đủ, cần mạng + token)
      python3 automation/kiem_tat_ca.py --offline  (bỏ 4 lệnh gọi API)
"""
import argparse
import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml
from pptx import Presentation

import bao_cao
import bao_cao_html
import sinh_slide
from atl import ROOT
from du_lieu_trinh_bay import collect_data
from testcase import load_cases

LENH = [
    ("Kết quả các khu", ["chay_ca.py", "--kiem"], False),
    ("Bộ slide (OOXML, nội dung)", ["kiem_slide.py"], False),
    ("Test Case Zephyr", ["zephyr_kiem.py"], True),
    ("Bug Jira", ["jira_bugs.py", "--kiem"], True),
    ("Cycle/Execution Zephyr", ["zephyr_exec.py", "--kiem"], True),
    ("Bộ lọc & Dashboard", ["jira_dash.py", "--kiem"], True),
]


def chay(args):
    p = subprocess.run([sys.executable, *args], cwd=ROOT / "automation", capture_output=True, text=True)
    dong = (p.stdout + p.stderr).strip().splitlines()
    return p.returncode == 0, dong[-1] if dong else "(không in gì)"


def chu_slide(path):
    out = []
    for s in Presentation(str(path)).slides:
        out.append([sh.text_frame.text for sh in s.shapes if sh.has_text_frame])
        out.append(s.notes_slide.notes_text_frame.text if s.has_notes_slide else "")
    return out


# Chi tiết nội bộ không được lọt ra sản phẩm công khai (repo, slide, HTML). Ghi chú đầy đủ nằm ở md chỉ có trên máy.
NOI_BO = re.compile(r"1[.,]?043|\b656 ca|set.?cover|rut_gon|_du-phong|deprecated|ngoài vòng 1|62,5%"
                    r"|rút gọn (bộ|test|ca|còn|xuống|về)\b", re.I)
BASE64 = re.compile(r"data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+")


def kiem_noi_bo():
    """Quét chữ slide (cả Speaker Notes) và mọi tệp văn bản sẽ lên repo; trả về danh sách chỗ lộ."""
    lo = []
    tep = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    # Báo cáo và slide không lên repo nhưng vẫn được trình bày cho giảng viên: luôn quét nếu có trên máy.
    tep += [str(p.relative_to(ROOT)) for p in (bao_cao.OUT, bao_cao_html.OUT_HTML, sinh_slide.OUT_PATH) if p.exists()]
    for f in tep:
        if f == "automation/kiem_tat_ca.py" or not (ROOT / f).is_file():
            continue
        if f.endswith(".pptx"):
            van_ban = " ".join(" ".join(x) if isinstance(x, list) else x for x in chu_slide(ROOT / f))
        else:
            try:
                van_ban = BASE64.sub("", (ROOT / f).read_text(encoding="utf-8"))
            except (UnicodeDecodeError, OSError):
                continue
        lo += [f"{f}: '{m.group(0)}'" for m in NOI_BO.finditer(van_ban)]
    return lo


CO_BAO_CAO = all(p.exists() for p in (bao_cao.OUT, bao_cao_html.OUT_HTML, sinh_slide.OUT_PATH, sinh_slide.TEMPLATE_PATH))


def kiem_bao_cao():
    kq = []
    data = collect_data()
    if not CO_BAO_CAO:  # báo cáo và slide không nằm trên repo, chỉ có ở máy nhóm
        kq.append(("Báo cáo MD/HTML và slide: không có trên máy này, bỏ qua phần so với nguồn", True, ""))
        return kq + kiem_dem(data)
    md = bao_cao.render(bao_cao.load_all())
    kq.append(("BAO_CAO_KIEM_THU.md khớp nguồn", md == bao_cao.OUT.read_text(), "chạy lại automation/bao_cao.py"))

    html = bao_cao_html.render_html(data)
    kq.append(("BAO_CAO_KIEM_THU.html khớp nguồn", html == bao_cao_html.OUT_HTML.read_text(encoding="utf-8"),
               "chạy lại automation/bao_cao_html.py"))

    deck = sinh_slide.OUT_PATH
    with tempfile.TemporaryDirectory() as d:
        sinh_slide.OUT_PATH = Path(d) / "deck.pptx"
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                sinh_slide.main()
            khop = chu_slide(sinh_slide.OUT_PATH) == chu_slide(deck)
        finally:
            sinh_slide.OUT_PATH = deck
    kq.append((f"Chữ + Speaker Notes {len(sinh_slide.BUILDERS)} slide khớp nguồn", khop, "chạy lại automation/sinh_slide.py"))
    return kq + kiem_dem(data)


def kiem_dem(data):
    """Đếm độc lập từ tệp kết quả gốc, so với số bộ sinh dùng; kèm quét chi tiết nội bộ."""
    kq = []
    ket_qua = json.loads((ROOT / "results/vong1_execution.json").read_text())
    tt = Counter("Not Executed" if c["thuc_thi"] == "tay" else ket_qua[c["ma"]]["status"] for _, _, c in load_cases())
    muc = Counter(b["priority"] for b in yaml.safe_load((ROOT / "results/bugs.yaml").read_text()).values())
    dem = (sum(tt.values()), tt["Pass"], tt["Fail"], tt["Not Executed"], sum(muc.values()), muc["High"], muc["Medium"], muc["Low"])
    sinh = (data.n_tc, data.n_pass, data.n_fail, data.n_ne, data.n_bugs, data.bugs_high, data.bugs_medium, data.bugs_low)
    kq.append((f"Đếm độc lập = số bộ sinh dùng (ca/Pass/Fail/NE/Bug/H/M/L = {'/'.join(map(str, dem))})", dem == sinh,
               f"bộ sinh dùng {'/'.join(map(str, sinh))}"))
    lo = kiem_noi_bo()
    kq.append(("Không lộ chi tiết nội bộ trong repo/slide/HTML", not lo, "; ".join(lo[:5])))
    return kq


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="bỏ các lệnh cần gọi API Jira/Zephyr")
    a = ap.parse_args()

    lenh = [(ten, args) for ten, args, can_mang in LENH
            if not (a.offline and can_mang) and (CO_BAO_CAO or args[0] != "kiem_slide.py")]
    with ThreadPoolExecutor(len(lenh)) as ex:
        tuong_lai = [(ten, ex.submit(chay, args)) for ten, args in lenh]
        bao_cao_kq = kiem_bao_cao()
        dong = [(ten, *f.result()) for ten, f in tuong_lai]
    dong += bao_cao_kq

    loi = 0
    for ten, ok, chi_tiet in dong:
        loi += not ok
        print(f"{'OK  ' if ok else 'LỆCH'}  {ten}" + (f" — {chi_tiet}" if not ok or ten in dict(lenh) else ""))
    print(f"\n{len(dong)} mục kiểm, {loi} mục lệch{' (bỏ qua API: --offline)' if a.offline else ''}.")
    sys.exit(1 if loi else 0)


if __name__ == "__main__":
    main()
