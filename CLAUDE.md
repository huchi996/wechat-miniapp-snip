# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

WeChat Mini-Program packet capture tool. Windows-only. Uses mitmproxy to intercept HTTPS traffic from WeChat mini-programs, with a Flask web UI to browse captured requests/responses.

## Running

```bash
python app.py
```
Opens web UI at `http://localhost:5010`. Requires `mitmproxy` and `flask` installed. Must run as admin for cert installation and proxy configuration.

## Architecture

**Entry point:** `app.py` — starts Flask server on port 5010, registers atexit cleanup for capture process.

**Backend (Flask):**
- `views.py` — All routes: single-page HTML, REST API (`/api/status`, `/api/entries`, `/api/entry/<idx>`, `/api/domains`), action endpoints (`/api/action/start|stop|cert|clear|export`). Manages capture lifecycle: spawns `mitmdump` subprocess, toggles Windows system proxy via registry.
- `store.py` — Data layer. Reads/writes `data/captured_api.json` (array of captured entries) and `data/.capture_state.json` (last capture metadata). Provides filtering (by domain, method, search text) and pagination.
- `proxy.py` — Windows-only helpers: checks admin via `ctypes`, installs mitmproxy CA cert via `certutil`, sets/unsets system proxy via Windows registry (`HKCU\...\Internet Settings`).

**mitmproxy addon:** `capture.py` — Loaded by `mitmdump -s capture.py`. The `response()` hook intercepts every response, filters out noise domains (Microsoft, Google, Apple, Baidu analytics, etc.), and appends entries to `data/captured_api.json`. Request/response bodies are truncated (5KB/10KB).

**Frontend:** Single HTML page (`templates/index.html`) with vanilla JS (`static/js/app.js`). Bilingual EN/ZH i18n via `static/js/i18n.js`, persisted in localStorage. During active capture, polls API every 2 seconds. Split-panel layout: entry list (left) with detail view (right).

## Data Flow

1. `views.py` spawns `mitmdump` on port 8080 with `capture.py` as addon
2. `capture.py` writes each intercepted response to `data/captured_api.json` (append-style)
3. Frontend polls `/api/entries` (paginated, filterable) and renders the list
4. Clicking an entry fetches `/api/entry/<idx>` for full request/response details

## Key Constraints

- Windows-only: proxy config uses registry, cert install uses `certutil`, process kill uses `taskkill`
- No test suite exists
- Data storage is plain JSON files in `data/` (no database)
- `capture.py` uses append-to-array-and-rewrite pattern — not efficient for large captures but sufficient for typical use
- Frontend has no build step — plain HTML/JS/CSS served as static files
