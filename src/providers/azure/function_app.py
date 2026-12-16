"""AZURE FUNCTIONS ADAPTER (Python v2 programming model). The only file that knows about Azure.

HTTP triggers: read the query string, call the business logic (package `application`,
in src/application), return the result as JSON.
"""

import json
import os

import azure.functions as func

from application import (
    InvalidParameters,
    SourceUnavailable,
    compute_statistics,
    describe_file,
)

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)


def provider() -> str:
    # APP_PROVIDER=local (set by the dev container) keeps the name and adds " (local)".
    value = os.getenv("APP_PROVIDER", "azure-functions")
    return "azure-functions (local)" if value == "local" else value


def respond(body: dict, status: int = 200) -> func.HttpResponse:
    return func.HttpResponse(
        json.dumps({**body, "provider": provider()}),
        status_code=status,
        mimetype="application/json",
    )


# GET /stats?from=2000 : download, compute, return.
@app.route(route="stats", methods=["GET"])
def statistics(req: func.HttpRequest) -> func.HttpResponse:
    try:
        return respond(compute_statistics(dict(req.params)))
    except InvalidParameters as exc:
        return respond({"errors": exc.errors}, 400)
    except SourceUnavailable as exc:
        return respond({"errors": [str(exc)]}, 502)


# GET /file : download, describe, return.
@app.route(route="file", methods=["GET"])
def file(req: func.HttpRequest) -> func.HttpResponse:
    try:
        return respond(describe_file())
    except SourceUnavailable as exc:
        return respond({"errors": [str(exc)]}, 502)
