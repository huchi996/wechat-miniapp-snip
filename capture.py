"""
mitmproxy capture addon
"""

from mitmproxy import http
import json
import os
import sys
from datetime import datetime

try:
    import io
    if sys.platform == "win32":
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
except Exception:
    pass

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(SCRIPT_DIR, "data")
OUTFILE = os.path.join(DATA_DIR, "captured_api.json")
STATE_FILE = os.path.join(DATA_DIR, ".capture_state.json")

SKIP_DOMAINS = [
    "microsoft.com", "windows.com", "msn.com",
    "googleapis.com", "google.com", "gstatic.com",
    "apple.com", "cdn-go.cn", "gtm.io",
    "hm.baidu.com",
]


def should_skip(url):
    for d in SKIP_DOMAINS:
        if d in url:
            return True
    return False


def response(flow: http.HTTPFlow):
    try:
        _handle_response(flow)
    except Exception as e:
        print(f"[addon error] {e}")
        sys.stdout.flush()


def _handle_response(flow: http.HTTPFlow):
    url = flow.request.pretty_url
    if should_skip(url):
        return

    os.makedirs(DATA_DIR, exist_ok=True)

    entry = {
        "id": id(flow),
        "url": url,
        "method": flow.request.method,
        "status": flow.response.status_code,
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "content_type": flow.response.headers.get("content-type", ""),
    }

    if flow.request.content:
        try:
            entry["request_body"] = flow.request.content.decode("utf-8")[:5000]
        except Exception:
            entry["request_body_length"] = len(flow.request.content)

    if flow.response.content:
        try:
            body = flow.response.content.decode("utf-8")
            ct = entry["content_type"]
            if any(t in ct for t in ["json", "text", "html", "xml", "javascript"]):
                entry["response_body"] = body[:10000]
            else:
                entry["response_body_length"] = len(flow.response.content)
        except Exception:
            entry["response_body_length"] = len(flow.response.content)

    entries = []
    if os.path.exists(OUTFILE):
        try:
            with open(OUTFILE, "r", encoding="utf-8") as f:
                entries = json.load(f)
        except Exception:
            pass
    entries.append(entry)
    with open(OUTFILE, "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)

    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump({"count": len(entries), "last_url": url, "last_time": entry["timestamp"]}, f)
    except Exception:
        pass

    print(f"  [{flow.request.method}] {flow.response.status_code} {url[:100]}")
    sys.stdout.flush()


def error(flow: http.HTTPFlow):
    print(f"[conn error] {flow.error}")
    sys.stdout.flush()


def done():
    print(f"[done] Capture finished, data in {OUTFILE}")
