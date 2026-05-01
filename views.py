"""
Flask routes
"""

import os
import json
import time
import subprocess
from datetime import datetime

from flask import Flask, render_template, jsonify, request, make_response

from proxy import is_admin, install_cert, set_proxy, unset_proxy, PROXY_PORT
from store import read_state, read_entries, read_entry, get_domains, clear, filter_entries, paginate, export_entries

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CAPTURE_SCRIPT = os.path.join(BASE_DIR, "capture.py")

app = Flask(__name__)

state = {
    "running": False,
    "pid": None,
    "proxy_enabled": False,
    "start_time": None,
    "proc": None,
}


# ── pages ──

@app.route("/")
def index():
    r = make_response(render_template("index.html"))
    r.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return r


# ── api ──

RESTARTED = False

@app.route("/api/status")
def api_status():
    global RESTARTED
    restarted = False
    if state["running"] and state["proc"] and state["proc"].poll() is not None:
        proc = _start_mitmdump()
        time.sleep(1)
        if proc.poll() is None:
            state["pid"] = proc.pid
            state["proc"] = proc
            restarted = True
            RESTARTED = True
        else:
            stop_capture()
            RESTARTED = False

    cert_file = os.path.join(os.path.expanduser("~"), ".mitmproxy", "mitmproxy-ca-cert.cer")
    data = {
        "running": state["running"],
        "pid": state["pid"],
        "proxy_enabled": state["proxy_enabled"],
        "restarted": restarted or RESTARTED,
        "cert_installed": os.path.exists(cert_file),
        "is_admin": is_admin(),
        "start_time": state["start_time"],
    }
    cs = read_state()
    if cs:
        data["last_capture"] = cs
    if not restarted:
        RESTARTED = False
    return jsonify(data)
    data = {
        "running": state["running"],
        "pid": state["pid"],
        "proxy_enabled": state["proxy_enabled"],
        "cert_installed": os.path.exists(cert_file),
        "is_admin": is_admin(),
        "start_time": state["start_time"],
    }
    cs = read_state()
    if cs:
        data["last_capture"] = cs
    return jsonify(data)


@app.route("/api/entries")
def api_entries():
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 50))
    domain = request.args.get("domain", "").strip()
    method = request.args.get("method", "").strip()
    search = request.args.get("search", "").strip()

    entries = read_entries()
    entries = filter_entries(entries, domain=domain, method=method, search=search)
    return jsonify(paginate(entries, page, per_page))


@app.route("/api/entry/<int:idx>")
def api_entry_detail(idx):
    e = read_entry(idx)
    if e is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(e)


@app.route("/api/domains")
def api_domains():
    return jsonify(get_domains())


def _start_mitmdump():
    proc = subprocess.Popen(
        ["mitmdump", "-s", CAPTURE_SCRIPT, "-p", str(PROXY_PORT),
         "--set", "block_global=false",
         "--set", "ssl_insecure=true",
         "--set", "stream_large_bodies=1m",
         "--set", "connection_strategy=lazy",
         "-q"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace", bufsize=1,
    )
    return proc


@app.route("/api/action/start")
def api_start():
    if state["running"]:
        return jsonify({"success": False, "message": "Already running"})
    clear()
    proc = _start_mitmdump()
    time.sleep(1.5)
    if proc.poll() is not None:
        return jsonify({"success": False, "message": "mitmdump failed to start"})
    state["running"] = True
    state["pid"] = proc.pid
    state["proc"] = proc
    state["start_time"] = datetime.now().strftime("%H:%M:%S")
    set_proxy()
    state["proxy_enabled"] = True
    return jsonify({"success": True, "message": f"Started (PID {proc.pid})"})


@app.route("/api/action/stop")
def api_stop():
    stop_capture()
    return jsonify({"success": True, "message": "Stopped"})


@app.route("/api/action/cert")
def api_cert():
    ok, msg = install_cert()
    return jsonify({"success": ok, "message": msg})


@app.route("/api/action/clear")
def api_clear():
    clear()
    return jsonify({"success": True, "message": "Cleared"})


@app.route("/api/action/export")
def api_export():
    data = export_entries()
    if not data:
        return jsonify({"error": "no data"}), 404
    return jsonify(data)


# ── capture lifecycle ──

def stop_capture():
    if state["proc"] and state["proc"].poll() is None:
        state["proc"].terminate()
        try:
            state["proc"].wait(timeout=5)
        except subprocess.TimeoutExpired:
            state["proc"].kill()
    subprocess.run(
        "taskkill /F /IM mitmdump.exe 2>nul",
        shell=True, capture_output=True, text=True,
    )
    unset_proxy()
    state["running"] = False
    state["proxy_enabled"] = False
    state["pid"] = None
    state["proc"] = None
