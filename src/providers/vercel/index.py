"""VERCEL ADAPTER (Python runtime): Vercel runs the ASGI application named `app`.

Vercel detects FastAPI in an `index.py` at the root of the project and sends it every path: no
vercel.json rewrite, which would replace the path the app receives.
"""

import sys
from pathlib import Path

# The shared code is copied to the root of the Vercel project by scripts/build.sh.
sys.path.insert(0, str(Path(__file__).resolve().parents[0]))

from http_api import create_app

app = create_app("vercel")
