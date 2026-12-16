"""Serves the Vercel function (src/providers/vercel/api/index.py) for the VS Code debugger (F5).

It does not replace `vercel dev` (scripts/start-vercel.sh): no rewrites, every path runs the
function.
"""

import importlib.util
from importlib import import_module
from pathlib import Path

# Imported before the adapter, so that it is src/application (where the breakpoints are set)
# and not the copy that scripts/build.sh puts in the Vercel folder.
import application  # noqa: F401

serve = import_module("debug-server").serve  # hyphen: no import statement
ROOT = Path(__file__).resolve().parents[1]
API = ROOT / "src" / "providers" / "vercel" / "api"

spec = importlib.util.spec_from_file_location("vercel_index", API / "index.py")
index = importlib.util.module_from_spec(spec)
spec.loader.exec_module(index)

serve(index.app, 3001, (ROOT / "src" / "application", API))  # 3000 is for vercel dev
