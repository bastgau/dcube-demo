"""VERCEL FUNCTIONS ADAPTER (Python runtime, file-based function in /api). The only file that knows about Vercel.

No framework: Vercel accepts a `handler` class that inherits from BaseHTTPRequestHandler
(standard library). vercel.json rewrites /stats to this function.
"""

import json
import os
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

# The business logic is copied to the root of the Vercel project
# (src/providers/vercel/application) by scripts/build.sh.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from application import InvalidParameters, SourceUnavailable, compute_statistics


def provider() -> str:
    return os.getenv("APP_PROVIDER", "vercel")


class handler(BaseHTTPRequestHandler):
    def respond(self, body: dict, status: int = 200) -> None:
        data = json.dumps({**body, "provider": provider()}).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        """GET /stats?from=2000 : download, compute, return."""
        parameters = dict(parse_qsl(urlsplit(self.path).query))
        try:
            self.respond(compute_statistics(parameters))
        except InvalidParameters as exc:
            self.respond({"errors": exc.errors}, 400)
        except SourceUnavailable as exc:
            self.respond({"errors": [str(exc)]}, 502)
