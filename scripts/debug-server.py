"""Local servers shared by the debug-<cloud>.py scripts, used by F5 and scripts/start-*.sh.
With F5, saving a source file stops the server: press F5 again."""

import threading
import time
from collections.abc import Callable
from pathlib import Path
from wsgiref.simple_server import make_server

import uvicorn

SRC = Path(__file__).resolve().parents[1] / "src"
SHARED = (SRC / "application", SRC / "http_api")


def watch_saves(folders: tuple[Path, ...], stop: Callable[[], None]) -> None:
    """Calls `stop` as soon as a Python file is saved, unless started with --keep-running."""

    def last_save() -> float:
        return max(
            f.stat().st_mtime for d in (*SHARED, *folders) for f in d.glob("*.py")
        )

    started_from = last_save()

    def watch():
        while last_save() <= started_from:
            time.sleep(1)
        print("File saved: stopping the server.")
        stop()

    threading.Thread(target=watch, daemon=True).start()


def serve_asgi(app, port: int, folder: Path, keep_running: bool) -> None:
    server = uvicorn.Server(uvicorn.Config(app, port=port))
    if not keep_running:
        watch_saves((folder,), lambda: setattr(server, "should_exit", True))
    server.run()


def serve_wsgi(app, port: int, folder: Path, keep_running: bool) -> None:
    with make_server("127.0.0.1", port, app) as server:
        if not keep_running:
            watch_saves((folder,), server.shutdown)
        print(f"Function: http://localhost:{port}/stats")
        server.serve_forever()
