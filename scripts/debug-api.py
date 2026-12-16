"""Serves the FastAPI app alone (src/http_api) with uvicorn, port 8000, for F5."""

from importlib import import_module

from http_api import app

debug_server = import_module("debug-server")  # hyphen: no import statement
debug_server.serve_asgi(app, 8000, debug_server.SRC / "http_api", keep_running=False)
