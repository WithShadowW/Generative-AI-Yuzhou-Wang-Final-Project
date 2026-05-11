"""
launcher.py  —  Native desktop window for the Employee Assistant
Place in: employee-assistant/  (root directory, same level as app.py)

Run via:  ./run.sh   (recommended)
Or:       python launcher.py
"""

import subprocess
import threading
import time
import sys
import os


def _start_streamlit():
    """Launch Streamlit in a background daemon thread."""
    # Use the venv Python if available so all deps are accessible
    here = os.path.dirname(os.path.abspath(__file__))
    venv_py = os.path.join(here, ".venv", "bin", "python")
    python  = venv_py if os.path.exists(venv_py) else sys.executable

    subprocess.run(
        [
            python, "-m", "streamlit", "run", "app.py",
            "--server.headless",           "true",
            "--server.port",               "8501",
            "--server.enableCORS",         "false",
            "--server.enableXsrfProtection", "false",
            "--browser.gatherUsageStats",  "false",
        ],
        cwd=here,
    )


def _wait_for_streamlit(timeout=30):
    """Poll until Streamlit is accepting connections (or timeout)."""
    import urllib.request
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urllib.request.urlopen("http://localhost:8501", timeout=1)
            return True
        except Exception:
            time.sleep(0.5)
    return False


def main():
    try:
        import webview
    except ImportError:
        print("❌  pywebview not found.")
        print("    Run:  pip install pywebview")
        sys.exit(1)

    # ── Start Streamlit in background ──────────────────────────
    t = threading.Thread(target=_start_streamlit, daemon=True)
    t.start()

    print("⏳  Waiting for Streamlit to be ready...")
    ready = _wait_for_streamlit(timeout=30)
    if not ready:
        print("⚠️  Streamlit did not respond in 30s — opening anyway...")

    # ── Create native window ────────────────────────────────────
    # NOTE: private_mode=True disables WKWebView's aggressive disk cache,
    # so CSS / Google-Fonts changes show up immediately on relaunch.
    # debug=True enables right-click → Inspect Element for live tweaking.
    window = webview.create_window(
        title            = "Acme Chemical — Employee Assistant",
        url              = "http://localhost:8501",
        width            = 1640,
        height           = 920,
        min_size         = (1180, 720),
        resizable        = True,
        background_color = "#fdfaf4",
        text_select      = True,
    )

    # Try Mac-native renderer first, fall back to auto-detect
    try:
        webview.start(gui="cocoa", debug=False, private_mode=True)
    except Exception:
        try:
            webview.start(debug=False, private_mode=True)
        except Exception as e:
            print(f"❌  Could not open native window: {e}")
            print("    Falling back to browser — open http://localhost:8501")
            t.join()   # keep Streamlit alive


if __name__ == "__main__":
    main()
