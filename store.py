"""
Data store: read/write captured entries, state
"""

import os
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTFILE = os.path.join(DATA_DIR, "captured_api.json")
STATE_FILE = os.path.join(DATA_DIR, ".capture_state.json")


def _ensure_dir():
    os.makedirs(DATA_DIR, exist_ok=True)


def read_state():
    if not os.path.exists(STATE_FILE):
        return None
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def read_entries():
    if not os.path.exists(OUTFILE):
        return []
    try:
        with open(OUTFILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def read_entry(idx):
    entries = read_entries()
    if 0 <= idx < len(entries):
        return entries[idx]
    return None


def get_domains():
    entries = read_entries()
    domains = {}
    for e in entries:
        url = e.get("url", "")
        parts = url.split("/")
        domain = parts[2] if len(parts) > 2 else url
        domains[domain] = domains.get(domain, 0) + 1
    return sorted(domains.items(), key=lambda x: -x[1])


def clear():
    for f in [OUTFILE, STATE_FILE]:
        if os.path.exists(f):
            os.remove(f)


def filter_entries(entries, domain=None, method=None, search=None):
    if domain:
        entries = [e for e in entries if domain in e.get("url", "")]
    if method:
        entries = [e for e in entries if e.get("method", "") == method]
    if search:
        s = search.lower()
        entries = [
            e for e in entries
            if s in e.get("url", "").lower()
            or s in str(e.get("request_body", "")).lower()
            or s in str(e.get("response_body", "")).lower()
        ]
    return entries


def paginate(entries, page=1, per_page=50):
    total = len(entries)
    pages = max(1, (total + per_page - 1) // per_page)
    start = (page - 1) * per_page
    return {
        "entries": entries[start : start + per_page],
        "total": total,
        "page": page,
        "pages": pages,
    }


def export_entries():
    entries = read_entries()
    return [
        {
            "url": e.get("url"),
            "method": e.get("method"),
            "status": e.get("status"),
            "content_type": e.get("content_type", ""),
            "timestamp": e.get("timestamp", ""),
            "request_body": e.get("request_body", ""),
            "response_body": e.get("response_body", ""),
        }
        for e in entries
    ]
