"""Local server for the VS Code debugger (F5), shared by the debug-<cloud>.py scripts.
As with Azure, saving a source file stops the server: press F5 again."""

import threading
import time
from pathlib import Path
from wsgiref.simple_server import make_server


def last_save(folders: tuple[Path, ...]) -> float:
    return max(f.stat().st_mtime for folder in folders for f in folder.glob("*.py"))


def serve(app, port: int, folders: tuple[Path, ...], stop_on_save: bool = True) -> None:
    started_from = last_save(folders)

    def watch(server):
        while last_save(folders) <= started_from:
            time.sleep(1)
        print("File saved: stopping the server.")
        server.shutdown()

    with make_server("127.0.0.1", port, app) as server:
        if stop_on_save:
            threading.Thread(target=watch, args=(server,), daemon=True).start()
        print(f"Function: http://localhost:{port}/stats")
        server.serve_forever()
