"""VERCEL FUNCTIONS ADAPTER (Python runtime, file-based function in /api). The only file that knows about Vercel.

No framework: Vercel accepts a WSGI application named `app`, both deployed and
with `vercel dev` (which refuses a BaseHTTPRequestHandler class). vercel.json rewrites /stats to this function.
"""

import json
import os
import sys
from pathlib import Path
from urllib.parse import parse_qsl

# The business logic is copied to the root of the Vercel project
# (src/providers/vercel/application) by scripts/build.sh.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from application import InvalidParameters, SourceUnavailable, compute_statistics


def provider() -> str:
    return os.getenv("APP_PROVIDER", "vercel")


def app(environ, start_response):
    """GET /stats?from=2000 : download, compute, return."""
    status = "200 OK"
    try:
        body = compute_statistics(dict(parse_qsl(environ.get("QUERY_STRING", ""))))
    except InvalidParameters as exc:
        status, body = "400 Bad Request", {"errors": exc.errors}
    except SourceUnavailable as exc:
        status, body = "502 Bad Gateway", {"errors": [str(exc)]}
    data = json.dumps({**body, "provider": provider()}).encode()
    headers = [("Content-Type", "application/json"), ("Content-Length", str(len(data)))]
    start_response(status, headers)
    return [data]
