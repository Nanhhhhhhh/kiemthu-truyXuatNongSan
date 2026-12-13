"""Client nhỏ cho Jira Cloud REST và Zephyr Scale REST. Token đọc từ ~/jira_token.txt, ~/zephyr_token.txt.

Không in, không ghi token. Email đăng nhập Jira lấy từ automation/config.json (`email`).
"""
import base64
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "automation/config.json").read_text())
SITE = CFG["site"].rstrip("/")
ZEPHYR = CFG.get("zephyr_base", "https://api.zephyrscale.smartbear.com/v2")


def _tok(name):
    return Path(os.path.expanduser(f"~/{name}")).read_text().strip()


class HTTPError(Exception):
    def __init__(self, status, body, method, url):
        super().__init__(f"{method} {url} -> {status}: {body[:500]}")
        self.status, self.body = status, body


def _req(method, url, headers, body=None, retries=4):
    data = json.dumps(body).encode() if body is not None else None
    for attempt in range(retries):
        r = urllib.request.Request(url, data=data, method=method,
                                   headers={**headers, "Accept": "application/json",
                                            **({"Content-Type": "application/json"} if data else {})})
        try:
            with urllib.request.urlopen(r, timeout=60) as resp:
                raw = resp.read().decode()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace")
            if e.code == 429 and attempt < retries - 1:  # giới hạn tần suất: chờ rồi thử lại
                time.sleep(int(e.headers.get("Retry-After", 5)))
                continue
            raise HTTPError(e.code, text, method, url) from None


def jira(method, path, body=None):
    auth = base64.b64encode(f"{CFG['email']}:{_tok('jira_token.txt')}".encode()).decode()
    return _req(method, f"{SITE}{path}", {"Authorization": f"Basic {auth}"}, body)


def jira_attach(issue_key, file_path, name):
    """Đính kèm một tệp vào issue (multipart/form-data, tên tệp `name`). Trả về danh sách attachment Jira."""
    auth = base64.b64encode(f"{CFG['email']}:{_tok('jira_token.txt')}".encode()).decode()
    boundary = f"----kiemthu{time.time_ns()}"
    data = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{name}\"\r\n"
            f"Content-Type: application/octet-stream\r\n\r\n").encode() + Path(file_path).read_bytes() + \
        f"\r\n--{boundary}--\r\n".encode()
    r = urllib.request.Request(f"{SITE}/rest/api/3/issue/{issue_key}/attachments", data=data, method="POST",
                               headers={"Authorization": f"Basic {auth}", "Accept": "application/json",
                                        "X-Atlassian-Token": "no-check",
                                        "Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        with urllib.request.urlopen(r, timeout=120) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        raise HTTPError(e.code, e.read().decode(errors="replace"), "POST", r.full_url) from None


def zephyr(method, path, body=None):
    return _req(method, f"{ZEPHYR}{path}", {"Authorization": f"Bearer {_tok('zephyr_token.txt')}"}, body)


def zephyr_all(path):
    """Gom mọi trang của một danh sách Zephyr (startAt/maxResults)."""
    out, start = [], 0
    sep = "&" if "?" in path else "?"
    while True:
        page = zephyr("GET", f"{path}{sep}maxResults=1000&startAt={start}")
        out += page.get("values", [])
        if page.get("isLast", True) or not page.get("values"):
            return out
        start += len(page["values"])
