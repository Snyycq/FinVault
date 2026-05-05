"""
FinVault Launcher
Usage: python run.py [--dev]
"""
import subprocess
import sys
import os
import webbrowser
import time
import threading


def main():
    os.makedirs("data", exist_ok=True)

    dev_mode = "--dev" in sys.argv
    port = 8765

    cmd = [
        sys.executable, "-m", "uvicorn",
        "backend.main:app",
        "--host", "127.0.0.1",
        "--port", str(port),
    ]
    if dev_mode:
        cmd.append("--reload")

    def start_server():
        subprocess.run(cmd)

    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()

    time.sleep(2)
    webbrowser.open(f"http://127.0.0.1:{port}")
    print(f"\n  FinVault is running at http://127.0.0.1:{port}")
    print("  Press Ctrl+C to stop.\n")

    try:
        server_thread.join()
    except KeyboardInterrupt:
        print("\nFinVault stopped.")


if __name__ == "__main__":
    main()
