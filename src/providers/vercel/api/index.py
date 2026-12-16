"""VERCEL FUNCTIONS ADAPTER (Python runtime, file-based function in /api). The only file that knows about Vercel.

No framework: Vercel accepts a WSGI application named `app`, both deployed and
with `vercel dev` (which refuses a BaseHTTPRequestHandler class).
vercel.json rewrites /stats and /file to this function.
"""

import json
import os
import sys
from pathlib import Path
from urllib.parse import parse_qsl

# The business logic is copied to the root of the Vercel project
# (src/providers/vercel/application) by scripts/build.sh.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from application import (
    InvalidParameters,
    SourceUnavailable,
    compute_statistics,
    describe_file,
)


def provider() -> str:
    # APP_PROVIDER=local (set by the dev container) keeps the name and adds " (local)".
    value = os.getenv("APP_PROVIDER", "vercel")
    return "vercel (local)" if value == "local" else value


def app(environ, start_response):
    """GET /stats?from=2000 : download, compute, return. GET /file : describe the file."""
    status = "200 OK"
    try:
        if environ.get("PATH_INFO", "").rstrip("/") == "/file":
            body = describe_file()
        else:
            query = environ.get("QUERY_STRING", "")
            body = compute_statistics(dict(parse_qsl(query)))
    except InvalidParameters as exc:
        status, body = "400 Bad Request", {"errors": exc.errors}
    except SourceUnavailable as exc:
        status, body = "502 Bad Gateway", {"errors": [str(exc)]}
    data = json.dumps({**body, "provider": provider()}).encode()
    headers = [("Content-Type", "application/json"), ("Content-Length", str(len(data)))]
    start_response(status, headers)
    return [data]
