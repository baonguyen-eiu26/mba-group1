"""Mở dashboard: tìm cổng trống trên máy, chạy Streamlit ở localhost và tự mở trình duyệt.
Được gọi bởi Chay_dashboard.bat (Windows) hoặc Chay_dashboard.command (Mac). Đóng cửa sổ dòng lệnh để tắt dashboard."""
import os
import socket
import subprocess
import sys
import time
import urllib.request
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))


def in_use(port):
    """True if anything answers on this port over IPv4 or IPv6 (a server on '::' would hijack 'localhost')."""
    for fam, host in ((socket.AF_INET, "127.0.0.1"), (socket.AF_INET6, "::1")):
        try:
            with socket.socket(fam, socket.SOCK_STREAM) as c:
                c.settimeout(0.3)
                if c.connect_ex((host, port)) == 0:
                    return True
        except OSError:
            pass
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(("127.0.0.1", port))
    except OSError:
        return True
    return False


def free_port(start=8501, tries=100):
    for port in range(start, start + tries):
        if not in_use(port):
            return port
    with socket.socket() as s:                      # fall back to any port the OS gives
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    port = free_port()
    url = f"http://127.0.0.1:{port}"
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")   # no __pycache__ inside the shared Drive folder
    cmd = [sys.executable, "-m", "streamlit", "run", os.path.join(HERE, "app.py"),
           "--server.port", str(port), "--server.address", "127.0.0.1", "--server.headless", "true",
           "--browser.gatherUsageStats", "false", "--theme.base", "light", "--theme.primaryColor", "#1f3864"]
    print(f"Cổng trống tìm được: {port}", flush=True)
    proc = subprocess.Popen(cmd, cwd=HERE, env=env)
    for _ in range(240):                            # wait up to 2 minutes for the server
        if proc.poll() is not None:
            print("Dashboard không khởi động được (xem lỗi ở trên).", flush=True)
            sys.exit(1)
        try:
            urllib.request.urlopen(url + "/_stcore/health", timeout=1)
            break
        except Exception:
            time.sleep(0.5)
    print(f"\n  Dashboard đang chạy tại {url}\n  Giữ cửa sổ này mở trong lúc dùng; đóng cửa sổ để tắt dashboard.\n", flush=True)
    if not os.environ.get("BUS520_NO_BROWSER"):
        webbrowser.open(url)
    try:
        proc.wait()
    except KeyboardInterrupt:
        proc.terminate()


if __name__ == "__main__":
    main()
