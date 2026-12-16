"""VERCEL ADAPTER (Python runtime): Vercel runs the ASGI application named `app`.

vercel.json sends the requests to this function.
"""

import sys
from pathlib import Path

# The shared code is copied to the root of the Vercel project by scripts/build.sh.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from http_api import create_app

app = create_app("vercel")
