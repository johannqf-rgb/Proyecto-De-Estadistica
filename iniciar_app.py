"""Lanzador integral para iniciar Backend (FastAPI) y Frontend (React/Vite) con un clic."""

from __future__ import annotations

import os
import shutil
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = ROOT_DIR / "frontend"


def _build_env() -> dict[str, str]:
    env = os.environ.copy()
    extra_paths = [
        str(Path.home() / ".local" / "bin"),
        str(Path.home() / ".local" / "opt" / "node" / "bin"),
    ]
    current_path = env.get("PATH", "")
    env["PATH"] = os.pathsep.join([*extra_paths, current_path]) if current_path else os.pathsep.join(extra_paths)
    return env


def _wait_for_port(host: str, port: int, timeout_s: float = 20.0) -> bool:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.5):
                return True
        except OSError:
            time.sleep(0.25)
    return False


def _stop_process(proc: subprocess.Popen[bytes] | None) -> None:
    if proc is None or proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


def main() -> int:
    env = _build_env()
    npm_exe = shutil.which("npm", path=env["PATH"])
    if not npm_exe:
        print("Error: no se encontró 'npm' en el sistema.", file=sys.stderr)
        return 1

    if not (FRONTEND_DIR / "node_modules").exists():
        print("Instalando dependencias del frontend (npm install)...")
        subprocess.run([npm_exe, "install"], cwd=FRONTEND_DIR, env=env, check=True)

    backend_proc: subprocess.Popen[bytes] | None = None
    frontend_proc: subprocess.Popen[bytes] | None = None

    def _handle_signal(_signum: int, _frame: object) -> None:
        raise KeyboardInterrupt

    signal.signal(signal.SIGINT, _handle_signal)
    signal.signal(signal.SIGTERM, _handle_signal)

    try:
        print("Iniciando Backend FastAPI en http://127.0.0.1:8000 ...")
        backend_proc = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "backend.main:app", "--host", "127.0.0.1", "--port", "8000"],
            cwd=ROOT_DIR,
            env=env,
        )

        if not _wait_for_port("127.0.0.1", 8000, timeout_s=20.0):
            print("Error: el backend no respondió en el puerto 8000.", file=sys.stderr)
            return 1

        print("Iniciando Frontend React + Vite en http://localhost:5173 ...")
        frontend_proc = subprocess.Popen(
            [npm_exe, "run", "dev", "--", "--port", "5173"],
            cwd=FRONTEND_DIR,
            env=env,
        )

        print("\n============================================================")
        print("  PROYECTO ESTADÍSTICA UMSA — LISTO PARA USAR")
        print("  App Web Interactiva: http://localhost:5173")
        print("  API Swagger (Docs):  http://127.0.0.1:8000/docs")
        print("  Presiona Ctrl+C o Stop en PyCharm para detener ambos.")
        print("============================================================\n")

        while True:
            if backend_proc.poll() is not None:
                print(f"Backend finalizó con código {backend_proc.returncode}.")
                return int(backend_proc.returncode or 1)
            if frontend_proc.poll() is not None:
                print(f"Frontend finalizó con código {frontend_proc.returncode}.")
                return int(frontend_proc.returncode or 1)
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nDeteniendo servidores...")
        return 0
    finally:
        _stop_process(frontend_proc)
        _stop_process(backend_proc)


if __name__ == "__main__":
    raise SystemExit(main())
