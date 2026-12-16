"""Serves the Lambda function (src/providers/amazon/handler.py) on this machine, port 3002.

`sam local` needs Docker, which the dev container does not have: each HTTP request is turned
into a Function URL event (format 2.0, the fields Mangum reads) given to `handler`.
Used by F5 (stops when a source file is saved) and by scripts/start-amazon.sh (--keep-running).
"""

import sys
from http import HTTPStatus
from importlib import import_module
from pathlib import Path

# Imported before the adapter, so that they come from src/ (where the breakpoints are set)
# and not from the copies that scripts/build.sh puts in the Amazon folder.
import application  # noqa: F401
import http_api  # noqa: F401

AMAZON = Path(__file__).resolve().parents[1] / "src" / "providers" / "amazon"
sys.path.insert(1, str(AMAZON))

from handler import handler


def app(environ, start_response):
    method, path = environ["REQUEST_METHOD"], environ["PATH_INFO"]
    event = {
        "version": "2.0",
        "rawPath": path,
        "rawQueryString": environ.get("QUERY_STRING", ""),
        "headers": {"host": environ.get("HTTP_HOST", "localhost")},
        "requestContext": {
            "http": {"method": method, "path": path, "sourceIp": "127.0.0.1"}
        },
    }
    response = handler(event, None)
    status = HTTPStatus(response["statusCode"])
    start_response(f"{status.value} {status.phrase}", list(response["headers"].items()))
    return [response["body"].encode()]


serve = import_module("debug-server").serve_wsgi  # hyphen: no import statement
serve(app, 3002, AMAZON, "--keep-running" in sys.argv)
