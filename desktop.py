import socket
import subprocess
import sys
import time
from pathlib import Path
import webview


def wait_for_port(host: str, port: int, timeout: float = 20.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.5)
            if sock.connect_ex((host, port)) == 0:
                return True
        time.sleep(0.3)
    return False


def main() -> None:
    root_dir = Path(__file__).resolve().parent
    python_exe = sys.executable

    backend = subprocess.Popen(
        [python_exe, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=root_dir,
    )
    frontend = subprocess.Popen(
        [
            python_exe,
            "-m",
            "streamlit",
            "run",
            "dashboard.py",
            "--server.headless",
            "true",
            "--server.port",
            "8501",
        ],
        cwd=root_dir,
    )

    try:
        wait_for_port("127.0.0.1", 8000, timeout=20.0)
        wait_for_port("127.0.0.1", 8501, timeout=25.0)

        webview.create_window(
            title="FinAI - Akıllı Kişisel Finans & Karar Destek Paneli",
            url="http://127.0.0.1:8501",
            width=1280,
            height=820,
            min_size=(960, 640),
        )
        webview.start()
    finally:
        for proc in (frontend, backend):
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()


if __name__ == "__main__":
    main()