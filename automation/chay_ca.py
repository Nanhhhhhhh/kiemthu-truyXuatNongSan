#!/usr/bin/env python3
"""Chạy ca tự động (flow Maestro) trên bản `M up` hiện tại và ghi kết quả vào results/vong1_execution.json.

Mỗi ca tự động có một flow `flows/<khu>/<mã ca>.yaml` (khu viết thường, ví dụ flows/ck-xt/).
Script:
  1. Kiểm flow trước khi chạy: mỗi `assertVisible` là thước đo của ca, nên chuỗi của nó phải nằm
     nguyên văn trong `mong_doi` (hoặc `du_lieu`) của ca (testcases/*.yaml). Lệch thì không chạy.
  2. Chạy mọi ca đã chọn trong một lần gọi `maestro test` (tuần tự, emulator là tài nguyên dùng chung),
     lấy kết quả và thời gian từng ca từ báo cáo JUnit. Ca đỏ được chạy lại một lần ngay sau đó, để
     Fail luôn là lỗi tái hiện được. Bằng chứng ở runs/<runId>/evidence/ca/dot-<giờ>/.
  3. Ghi kết quả: Pass khi flow xanh. Flow đỏ ghi Fail kèm bước hỏng và `phan_loai: false`:
     người chạy xem ảnh lúc hỏng rồi mới chốt. Lỗi sản phẩm → đặt `phan_loai: true`, `bug: BUG-nn`
     (nháp trong results/bugs.yaml, bước 6 đẩy lên Jira); lỗi flow → sửa flow, chạy lại.
     `ghi_chu` do người viết, được giữ qua các lần chạy và nối vào `comment`.

Chạy: python3 automation/chay_ca.py TC-MB-CK-01-01 TC-MB-CK-01-05   # một vài ca
      python3 automation/chay_ca.py --khu CK-XT [--khong-chay-lai] # mọi flow của khu
      python3 automation/chay_ca.py --demo TC-MB-XT-01-02           # chạy thật để trình diễn, không ghi kết quả
      python3 automation/chay_ca.py --kiem                          # chỉ kiểm flow + kết quả, không chạy
      python3 automation/chay_ca.py --ghi <mã> --ghi-chu "..." [--bug BUG-nn --phan-loai]
      python3 automation/chay_ca.py --ghi <mã> --trang-thai Blocked --ghi-chu "lý do"
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FLOWS, KQ, BUGS = ROOT / "flows", ROOT / "results/vong1_execution.json", ROOT / "results/bugs.yaml"
MAESTRO = Path.home() / ".maestro/bin/maestro"
ENV = {**os.environ, "JAVA_HOME": "/opt/homebrew/opt/openjdk@17", "MAESTRO_CLI_NO_ANALYTICS": "1",
       "MAESTRO_CLI_ANALYSIS_NOTIFICATION_DISABLED": "true"}
GHIM = json.loads((ROOT / "automation/config.json").read_text())["sut"]["commit"]
TRANG_THAI = {"Pass", "Fail", "Blocked", "Not Executed"}


def norm(s):
    return re.sub(r"\s+", " ", s.replace("“", '"').replace("”", '"')).strip()


def cac_ca():
    ca = {}
    for f in sorted((ROOT / "testcases").glob("0*.yaml")):
        d = yaml.safe_load(f.read_text())
        for c in d["cases"]:
            ca[c["ma"]] = {**c, "khu": d["khu"]}
    return ca


def flow_cua(ma, khu):
    return FLOWS / khu.lower() / f"{ma}.yaml"


def kiem_flow(path, ca):
    """Trả danh sách lỗi: assertVisible phải lấy nguyên văn từ mong_doi (hoặc du_lieu, khi kiểm ô giữ
    nguyên giá trị đã nhập); `.*` trong chuỗi là phần động, từng khúc còn lại phải có nguyên văn. Ca phải là tu-dong. Điều hướng (extendedWaitUntil, tapOn) không bị kiểm."""
    loi, mong_doi = [], norm(ca["mong_doi"] + " " + str(ca.get("du_lieu") or ""))
    if ca["thuc_thi"] != "tu-dong":
        loi.append(f"ca là '{ca['thuc_thi']}', không phải tu-dong")
    van_ban = path.read_text()
    if "_chung/mo.yaml" not in van_ban and "_chung/dang-xuat-sach.yaml" not in van_ban:
        loi.append("phải mở đầu bằng flow con _chung/mo.yaml (ca khách) hoặc _chung/dang-xuat-sach.yaml")
    if "_chung/dang-nhap" in van_ban and "onFlowComplete" not in van_ban.split("---")[0]:
        loi.append("flow có đăng nhập phải khai onFlowComplete chạy _chung/dang-xuat-sach.yaml")
    for buoc in yaml.safe_load_all(van_ban):
        for b in buoc if isinstance(buoc, list) else []:
            chuoi = b.get("assertVisible") if isinstance(b, dict) else None
            if isinstance(chuoi, dict):
                chuoi = chuoi.get("text")
            if isinstance(chuoi, str) and any(k and k not in mong_doi for k in norm(chuoi).split(".*")):
                loi.append(f"assertVisible {chuoi!r} không có nguyên văn trong mong_doi")
    return loi


def moi_truong():
    run = Path(json.loads((ROOT / "runs/current.json").read_text())["runDir"])
    st = json.loads((run / "state.json").read_text())
    mb = st.get("mobile") or {}
    if not mb.get("serial") or mb.get("downAt") or st.get("downAt"):
        sys.exit(f"Bản {st['runId']} không chạy (cần V up && M up).")
    return run, st, mb


def chay_dot(cac_ma, ca, run, st, mb):
    """Chạy nhiều ca trong MỘT lần gọi Maestro (đỡ khởi động JVM mỗi ca, khoảng 3–4 giây đo được), đọc
    kết quả từng ca từ báo cáo JUnit. Bằng chứng ca X ở runs/<runId>/evidence/ca/dot-<giờ>/<giờ Maestro>/X/."""
    luc = datetime.datetime.now()
    out = run / "evidence/ca" / f"dot-{luc:%H%M%S}"
    out.mkdir(parents=True, exist_ok=True)
    bien = ["-e", f"METRO={mb['metroPort']}", "-e", f"API=http://localhost:{st['ports']['api']}/api"]
    subprocess.run([str(MAESTRO), "--device", mb["serial"], "test", *bien,
                    str(FLOWS / "_chung/khoi-dong.yaml")], env=ENV, capture_output=True, text=True)
    p = subprocess.run([str(MAESTRO), "--device", mb["serial"], "test", *bien,
                        "--format", "JUNIT", "--output", str(out / "junit.xml"), "--test-output-dir", str(out),
                        *[str(flow_cua(ma, ca[ma]["khu"])) for ma in cac_ma]],
                       env=ENV, capture_output=True, text=True)
    (out / "maestro.txt").write_text(p.stdout + p.stderr)
    bao_cao = {}
    if (out / "junit.xml").exists():
        for tc in ET.parse(out / "junit.xml").iter("testcase"):
            hong = tc.find("failure")
            if hong is None:
                hong = tc.find("error")
            bao_cao[tc.get("name")] = {"sec": round(float(tc.get("time") or 0)),
                                       "hong": None if hong is None else (hong.get("message") or hong.text or "flow đỏ").strip()[:300]}
    kq = {}
    for ma in cac_ma:
        r = bao_cao.get(ma, {"sec": 0, "hong": "Maestro không báo kết quả ca này, xem maestro.txt của đợt"})
        thu_muc = next(out.glob(f"*/{ma}"), out)
        if r["hong"] is None and thu_muc != out:
            for logcat in thu_muc.rglob("device-logcat*.txt"):
                logcat.unlink(missing_ok=True)
        kq[ma] = {"rc": 0 if r["hong"] is None else 1, "sec": r["sec"], "luc": luc.isoformat(timespec="seconds"),
                  "runId": st["runId"], "commit": st.get("gitRev"), "evidence": str(thu_muc.relative_to(ROOT)),
                  "hong": r["hong"]}
    return kq


def khoa_hong(hong):
    """Chuỗi bị assert trong câu báo hỏng: log và JUnit của Maestro viết câu báo khác nhau cho cùng một bước."""
    m = re.search(r'"([^"]+)"', hong or "")
    return m.group(1) if m else hong


def ghi(ket_qua, ma, lan):
    """Kết quả = lần chạy mới nhất. Phần người viết (ghi_chu, bug, phan_loai) được giữ, trừ khi flow
    hỏng ở bước khác lần trước: khi đó phải phân loại lại."""
    cu = ket_qua.get(ma, {})
    xanh = lan["rc"] == 0
    giu = not xanh and cu.get("status") == "Fail" and khoa_hong(cu.get("lan", [{}])[-1].get("hong")) == khoa_hong(lan["hong"])
    ket_qua[ma] = {
        "status": "Pass" if xanh else "Fail",
        "sec": lan["sec"],
        "evidence": lan["evidence"],
        "comment": f"Tự động (Maestro), run {lan['runId']}, SUT {GHIM} (checkout {lan['commit']})."
                   + ("" if xanh else f" Hỏng ở: {lan['hong']}")
                   + (f" {cu['ghi_chu']}" if cu.get("ghi_chu") else ""),
        "ghi_chu": cu.get("ghi_chu"),
        "bug": cu.get("bug") if giu else None,
        "phan_loai": xanh or (giu and cu.get("phan_loai", False)),
        "lan": cu.get("lan", []) + [lan],
    }


def kiem_ket_qua(ket_qua, ca):
    bugs = (yaml.safe_load(BUGS.read_text()) or {}) if BUGS.exists() else {}
    loi = []
    for ma, r in ket_qua.items():
        if ma not in ca:
            loi.append(f"{ma}: không có trong testcases")
        if r.get("status") not in TRANG_THAI:
            loi.append(f"{ma}: trạng thái lạ {r.get('status')!r}")
        if r.get("status") == "Fail" and not r.get("phan_loai"):
            loi.append(f"{ma}: Fail chưa phân loại (xem ảnh ở {r.get('evidence')})")
        if r.get("status") == "Fail" and r.get("phan_loai") and r.get("bug") not in bugs:
            loi.append(f"{ma}: Fail phải trỏ tới một bug trong {BUGS.relative_to(ROOT)}")
        if r.get("status") in ("Blocked", "Not Executed") and not r.get("comment"):
            loi.append(f"{ma}: {r['status']} phải có lý do")
    return loi


def ghi_tay(a):
    """Phân loại / ghi chú / Blocked do người viết. Dựng lại `comment` theo cùng khuôn với ghi()."""
    ket_qua = json.loads(KQ.read_text()) if KQ.exists() else {}
    r = ket_qua.get(a.ghi)
    if not a.ghi_chu:
        return "Thiếu --ghi-chu."
    if a.trang_thai:
        ket_qua[a.ghi] = {"status": a.trang_thai, "sec": 0, "evidence": (r or {}).get("evidence"),
                          "comment": a.ghi_chu, "ghi_chu": a.ghi_chu, "bug": a.bug, "phan_loai": True,
                          "lan": (r or {}).get("lan", [])}
    else:
        if not r or not r.get("lan"):
            return f"{a.ghi} chưa chạy lần nào."
        if a.phan_loai and not a.bug:
            return "--phan-loai cần --bug."
        lan = r["lan"][-1]
        r.update(ghi_chu=a.ghi_chu, bug=a.bug or r.get("bug"), phan_loai=r["status"] == "Pass" or a.phan_loai or r.get("phan_loai", False))
        r["comment"] = (f"Tự động (Maestro), run {lan['runId']}, SUT {GHIM} (checkout {lan['commit']})."
                        + ("" if r["status"] == "Pass" else f" Hỏng ở: {lan['hong']}") + f" {a.ghi_chu}")
    KQ.write_text(json.dumps(ket_qua, ensure_ascii=False, indent=1, sort_keys=True))
    print(f"{a.ghi}: {ket_qua[a.ghi]['status']}, bug={ket_qua[a.ghi].get('bug')}, phan_loai={ket_qua[a.ghi]['phan_loai']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ma", nargs="*")
    ap.add_argument("--khu")
    ap.add_argument("--khong-chay-lai", action="store_true", help="không tự chạy lại ca đỏ")
    ap.add_argument("--kiem", action="store_true")
    ap.add_argument("--demo", action="store_true", help="chạy và in kết quả nhưng không ghi results/vong1_execution.json")
    ap.add_argument("--ghi", metavar="MA", help="ghi phần người viết cho một ca rồi thoát (cùng --ghi-chu ...)")
    ap.add_argument("--ghi-chu")
    ap.add_argument("--bug")
    ap.add_argument("--phan-loai", action="store_true", help="xác nhận Fail là lỗi sản phẩm (cần --bug)")
    ap.add_argument("--trang-thai", choices=["Blocked", "Not Executed"], help="ca không chạy được, --ghi-chu là lý do")
    a = ap.parse_args()
    if a.ghi:
        sys.exit(ghi_tay(a))

    ca = cac_ca()
    co_flow = {p.stem: p for p in FLOWS.glob("*/TC-*.yaml")}
    loi_flow = {ma: kiem_flow(p, ca[ma]) if ma in ca else ["không có ca này"] for ma, p in co_flow.items()}
    loi_flow = {ma: l for ma, l in loi_flow.items() if l}
    for ma, l in loi_flow.items():
        print(f"FLOW SAI {ma}: " + "; ".join(l))
    ket_qua = json.loads(KQ.read_text()) if KQ.exists() else {}

    if a.kiem:
        loi = kiem_ket_qua(ket_qua, ca)
        print("\n".join(loi))
        dem = {s: sum(r["status"] == s for r in ket_qua.values()) for s in sorted(TRANG_THAI)}
        print(f"{len(co_flow)} flow, {len(ket_qua)} ca có kết quả {dem}, {len(loi_flow)} flow sai, {len(loi)} lỗi kết quả")
        sys.exit(1 if loi or loi_flow else 0)

    chon = a.ma or sorted(ma for ma, p in co_flow.items() if a.khu and ca.get(ma, {}).get("khu") == a.khu)
    thieu = [ma for ma in chon if ma not in co_flow]
    if not chon or thieu or any(ma in loi_flow for ma in chon):
        sys.exit(f"Không chạy: thiếu flow {thieu}" if thieu else "Không chạy: chưa chọn ca hoặc flow sai.")

    run, st, mb = moi_truong()
    KQ.parent.mkdir(exist_ok=True)

    def dot(cac_ma, nhan):
        kq = chay_dot(cac_ma, ca, run, st, mb)
        ket_qua = json.loads(KQ.read_text()) if KQ.exists() else {}  # đọc lại: giữ phần người viết trong lúc chạy
        for ma in cac_ma:
            if not a.demo:
                ghi(ket_qua, ma, kq[ma])
            print(f"{nhan} {ma} {'XANH' if kq[ma]['rc'] == 0 else 'ĐỎ'} {kq[ma]['sec']}s  {kq[ma]['evidence']}"
                  + (f"\n   {kq[ma]['hong']}" if kq[ma]["hong"] else ""), flush=True)
        if not a.demo:
            KQ.write_text(json.dumps(ket_qua, ensure_ascii=False, indent=1, sort_keys=True))
        return [ma for ma in cac_ma if kq[ma]["rc"] != 0]

    do = dot(chon, "lần 1")
    # Flow chạm hạn mức/cooldown (OTP, đặt lại mật khẩu...) khai dòng `# chay-lai: khong` để không tự chạy lại.
    do = [ma for ma in do if "# chay-lai: khong" not in flow_cua(ma, ca[ma]["khu"]).read_text()]
    if do and not a.khong_chay_lai:
        dot(do, "chạy lại ca đỏ")  # Fail phải tái hiện được; xanh ở lần lại thì kết quả là Pass, lịch sử giữ ở `lan`

if __name__ == "__main__":
    main()
