"""Serves the Vercel function (src/providers/vercel/api/index.py) with uvicorn, port 3001."""

import sys
from importlib import import_module
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

# Imported before the adapter, so that they come from src/ (where the breakpoints are set)
# and not from the copies that scripts/build.sh puts in the provider folder.
import application  # noqa: F401
import http_api  # noqa: F401

ADAPTER = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "providers"
    / "vercel"
    / "api/index.py"
)

spec = spec_from_file_location("adapter", ADAPTER)
adapter = module_from_spec(spec)
spec.loader.exec_module(adapter)

serve = import_module("debug-server").serve_asgi  # hyphen: no import statement
serve(adapter.app, 3001, ADAPTER.parent, "--keep-running" in sys.argv)
