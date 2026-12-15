"""Launch the local web app and open its browser after readiness."""

import argparse
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import threading
import time
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parents[1]


def get_json(url):
    with urllib.request.urlopen(url, timeout=1) as response:
        return json.load(response)


def ensure_ollama():
    url = "http://127.0.0.1:11434/api/tags"
    try:
        get_json(url)
        return
    except (OSError, ValueError):
        pass
    portable = ROOT.parent / ".tools/ollama/ollama.exe"
    executable = str(portable) if portable.is_file() else shutil.which("ollama")
    if not executable:
        raise RuntimeError("Install/start Ollama and run: ollama pull qwen2.5:1.5b")
    environment = os.environ.copy()
    environment["OLLAMA_HOST"] = "127.0.0.1:11434"
    if portable.is_file():
        environment["OLLAMA_MODELS"] = str(ROOT.parent / ".tools/models")
    logs = ROOT / "artifacts"
    logs.mkdir(exist_ok=True)
    with (logs / "ollama-launch.log").open("ab") as log:
        process = subprocess.Popen(
            [executable, "serve"],
            env=environment,
            stdout=log,
            stderr=log,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    for _ in range(40):
        try:
            get_json(url)
            print("Ollama is ready (background service).", flush=True)
            return
        except (OSError, ValueError):
            if process.poll() is not None:
                break
            time.sleep(0.5)
    raise RuntimeError("Ollama did not start. See artifacts/ollama-launch.log")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--kind", required=True)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check dependencies without starting services",
    )
    args = parser.parse_args()
    os.chdir(ROOT)
    import sys

    sys.path.insert(0, str(ROOT))
    try:
        import uvicorn
        from app.main import app
    except ImportError as error:
        raise RuntimeError(
            "Dependencies missing. Run setup.ps1 first. " + str(error)
        ) from error
    if args.check:
        print("Launcher dependencies OK:", ROOT.name)
        return
    url = f"http://127.0.0.1:{args.port}"
    try:
        running = get_json(url + "/health")
    except (OSError, ValueError):
        running = None
    if isinstance(running, dict) and running.get("project") == args.kind:
        print("App is already running:", url)
        webbrowser.open(url)
        return
    with socket.socket() as probe:
        if probe.connect_ex(("127.0.0.1", args.port)) == 0:
            raise RuntimeError(
                f"Port {args.port} is in use by another service. Close that service first."
            )
    if args.kind == "sql":
        ensure_ollama()

    def open_when_ready():
        for _ in range(60):
            try:
                if get_json(url + "/health").get("project") == args.kind:
                    webbrowser.open(url)
                    return
            except (OSError, ValueError):
                pass
            time.sleep(0.5)
        print("Browser did not open automatically. Visit:", url, flush=True)

    threading.Thread(target=open_when_ready, daemon=True).start()
    print("Opening", url, "- keep this window open. Press Ctrl+C to stop.", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=args.port)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except Exception as error:
        print("ERROR:", error, flush=True)
        raise SystemExit(1)
