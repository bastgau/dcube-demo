"""Serves the Lambda function (src/providers/amazon/handler.py) on this machine, port 3002.

`sam local` needs Docker, which the dev container does not have: each HTTP request is turned
into a Function URL event (format 2.0, only the fields the adapter reads) given to `handler`.
Used by F5 (stops when a source file is saved) and by scripts/start-amazon.sh (--keep-running).
"""

import sys
from http import HTTPStatus
from importlib import import_module
from pathlib import Path
from urllib.parse import parse_qsl

# Imported before the adapter, so that it is src/application (where the breakpoints are set)
# and not the copy that scripts/build.sh puts in the Amazon folder.
import application  # noqa: F401

serve = import_module("debug-server").serve  # hyphen: no import statement
ROOT = Path(__file__).resolve().parents[1]
AMAZON = ROOT / "src" / "providers" / "amazon"
sys.path.insert(1, str(AMAZON))

from handler import handler


def app(environ, start_response):
    event = {
        "rawPath": environ["PATH_INFO"],
        "requestContext": {"http": {"method": environ["REQUEST_METHOD"]}},
        "queryStringParameters": dict(parse_qsl(environ.get("QUERY_STRING", ""))),
    }
    response = handler(event, None)
    status = HTTPStatus(response["statusCode"])
    start_response(f"{status.value} {status.phrase}", list(response["headers"].items()))
    return [response["body"].encode()]


serve(
    app,
    3002,
    (ROOT / "src" / "application", AMAZON),
    stop_on_save="--keep-running" not in sys.argv,
)
