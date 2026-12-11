import os
import sys
import time
import subprocess

def is_backend_running():
    try:
        import requests
        res = requests.get("http://127.0.0.1:8000/", timeout=1)
        return res.status_code == 200
    except Exception:
        return False

def start_backend():
    if is_backend_running():
        print("Backend server is already active at http://127.0.0.1:8000.")
        return None

    print("Starting FastAPI Backend server at http://127.0.0.1:8000...")
    env = os.environ.copy()
    env["PYTHONPATH"] = "."
    return subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.main:app", "--host", "127.0.0.1", "--port", "8000"],
        env=env
    )

def main():
    print("==================================================")
    print("      SIMPLE MOBILE BANKING APPLICATION          ")
    print("==================================================")
    print("Initializing environment...")

    # Launch Backend Server if not running
    backend_proc = start_backend()
    if backend_proc:
        time.sleep(2)  # Wait for backend startup

    print("Launching KivyMD Mobile Interface...")
    try:
        env = os.environ.copy()
        env["PYTHONPATH"] = "."
        subprocess.run([sys.executable, "mobile/main.py"], env=env)
    finally:
        if backend_proc:
            print("Shutting down backend server...")
            backend_proc.terminate()
            backend_proc.wait()
            print("Application stopped.")

if __name__ == "__main__":
    main()
