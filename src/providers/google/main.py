"""GOOGLE CLOUD RUN FUNCTIONS ADAPTER (functions-framework). The only file that knows about GCP."""

import os

import functions_framework

from application import (
    InvalidParameters,
    SourceUnavailable,
    compute_statistics,
    describe_file,
)


def provider() -> str:
    # APP_PROVIDER=local (set by the dev container) keeps the name and adds " (local)".
    value = os.getenv("APP_PROVIDER", "cloud-run-functions")
    return "cloud-run-functions (local)" if value == "local" else value


@functions_framework.http
def statistics(request):
    """Entry point (--target=statistics). GET /stats?from=2000 and GET /file. `request` is a Flask request."""
    path = request.path.rstrip("/")
    if request.method != "GET" or path not in ("/stats", "/file"):
        return {
            "errors": [f"unknown route: {request.method} {path}"],
            "provider": provider(),
        }, 404
    try:
        if path == "/file":
            return {**describe_file(), "provider": provider()}, 200
        return {
            **compute_statistics(request.args.to_dict()),
            "provider": provider(),
        }, 200
    except InvalidParameters as exc:
        return {"errors": exc.errors, "provider": provider()}, 400
    except SourceUnavailable as exc:
        return {"errors": [str(exc)], "provider": provider()}, 502
