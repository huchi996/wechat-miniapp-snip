"""
WeChat Mini-Program Packet Capture
微信小程序抓包工具

用法: python app.py
浏览器打开 http://localhost:5000
"""

import sys
import io
import atexit

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from views import app, stop_capture, state

WEB_PORT = 5010


def main():
    print()
    print("=" * 50)
    print("  WeChat Mini-Program Snip")
    print(f"  http://localhost:{WEB_PORT}")
    print("=" * 50)
    print()

    atexit.register(lambda: stop_capture() if state["running"] else None)

    try:
        app.run(host="0.0.0.0", port=WEB_PORT, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        if state["running"]:
            stop_capture()
        print("\nBye!")


if __name__ == "__main__":
    main()
