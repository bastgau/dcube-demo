"""Serves the Cloud Run function (src/providers/google/main.py) for the VS Code debugger (F5)."""

from importlib import import_module
from pathlib import Path

from functions_framework import create_app  # noqa: TID251 (local debug runner)

# Imported before the adapter, so that it is src/application (where the breakpoints are set)
# and not the copy that scripts/build.sh puts in the Google folder.
import application  # noqa: F401

serve = import_module("debug-server").serve  # hyphen: no import statement
ROOT = Path(__file__).resolve().parents[1]
GOOGLE = ROOT / "src" / "providers" / "google"

app = create_app(target="statistics", source=str(GOOGLE / "main.py"))
serve(app, 8080, (ROOT / "src" / "application", GOOGLE))
