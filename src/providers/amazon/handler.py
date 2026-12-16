"""AWS LAMBDA ADAPTER (Function URL, payload format 2.0). The only file that knows about AWS."""

import json
import os

from application import (
    InvalidParameters,
    SourceUnavailable,
    compute_statistics,
    describe_file,
)


def provider() -> str:
    # APP_PROVIDER=local (set by the dev container) keeps the name and adds " (local)".
    value = os.getenv("APP_PROVIDER", "aws-lambda")
    return "aws-lambda (local)" if value == "local" else value


def respond(body: dict, status: int = 200) -> dict:
    return {
        "statusCode": status,
        "headers": {"content-type": "application/json"},
        "body": json.dumps({**body, "provider": provider()}),
    }


def handler(event: dict, context) -> dict:
    """GET /stats?from=2000 : download, compute, return. GET /file : describe the file."""
    method = event["requestContext"]["http"]["method"]
    path = event.get("rawPath", "/").rstrip("/")
    if method != "GET" or path not in ("/stats", "/file"):
        return respond({"errors": [f"unknown route: {method} {path}"]}, 404)
    try:
        if path == "/file":
            return respond(describe_file())
        return respond(compute_statistics(event.get("queryStringParameters") or {}))
    except InvalidParameters as exc:
        return respond({"errors": exc.errors}, 400)
    except SourceUnavailable as exc:
        return respond({"errors": [str(exc)]}, 502)
