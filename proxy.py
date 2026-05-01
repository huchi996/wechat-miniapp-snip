"""
System-level helpers: proxy, cert, process management
"""

import os
import time
import subprocess

CERT_FILE = os.path.join(os.path.expanduser("~"), ".mitmproxy", "mitmproxy-ca-cert.cer")
PROXY_PORT = 8080


def run_cmd(cmd):
    return subprocess.run(
        cmd, shell=True, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=30,
    )


def is_admin():
    try:
        import ctypes
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def install_cert():
    if not os.path.exists(CERT_FILE):
        return False, "CA cert not found"
    r = run_cmd(f'certutil -addstore Root "{CERT_FILE}"')
    if r.returncode == 0:
        return True, "OK"
    return False, r.stderr[:200] if r.stderr else "certutil failed"


def set_proxy():
    run_cmd(
        f'reg add "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings"'
        f" /v ProxyEnable /t REG_DWORD /d 1 /f"
    )
    run_cmd(
        f'reg add "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings"'
        f' /v ProxyServer /t REG_SZ /d "127.0.0.1:{PROXY_PORT}" /f'
    )


def unset_proxy():
    run_cmd(
        f'reg add "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings"'
        f" /v ProxyEnable /t REG_DWORD /d 0 /f"
    )
