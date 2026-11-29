import sys
import time
import subprocess
import webview

from pathlib import Path
from urllib.request import urlopen


ROOT_DIR = Path(__file__).resolve().parent

PORT = 8502
URL = f"http://127.0.0.1:{PORT}"


def start_server():

    return subprocess.Popen(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(ROOT_DIR / "app.py"),
            "--server.address",
            "127.0.0.1",
            "--server.port",
            str(PORT),
            "--server.headless",
            "true"
        ],
        cwd=ROOT_DIR
    )


def wait_for_server(process):

    for _ in range(60):

        if process.poll() is not None:
            raise RuntimeError("Streamlit server exited.")

        try:
            with urlopen(
                f"{URL}/_stcore/health",
                timeout=1
            ) as response:

                if response.status == 200:
                    return

        except OSError:
            time.sleep(0.5)

    raise RuntimeError("Streamlit failed to start.")


def main():

    process = start_server()

    try:

        wait_for_server(process)

        webview.create_window(
            title="Email Intelligence",
            url=URL,
            width=1200,
            height=850,
            min_size=(900, 600)
        )

        webview.start()

    finally:

        process.terminate()

        try:
            process.wait(timeout=5)

        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


if __name__ == "__main__":
    main()