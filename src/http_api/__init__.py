"""HTTP layer of the demo, written once with FastAPI and shared by the four providers.

It only knows HTTP: the computation stays in `application`, and each provider folder
(src/providers/) only plugs this app into its platform.
"""

import os
from typing import Annotated

from fastapi import FastAPI, Query, Request
from fastapi.responses import JSONResponse

from application import (
    InvalidParameters,
    SourceUnavailable,
    compute_statistics,
    describe_file,
)


def create_app(default_provider: str) -> FastAPI:
    """`default_provider` is returned in every answer, unless APP_PROVIDER overrides it."""
    app = FastAPI(title="CO2 statistics")

    def respond(body: dict, status: int = 200) -> JSONResponse:
        provider = os.getenv("APP_PROVIDER", default_provider)
        return JSONResponse({**body, "provider": provider}, status_code=status)

    @app.exception_handler(InvalidParameters)
    def invalid_parameters(request: Request, exc: InvalidParameters):
        return respond({"errors": exc.errors}, 400)

    @app.exception_handler(SourceUnavailable)
    def source_unavailable(request: Request, exc: SourceUnavailable):
        return respond({"errors": [str(exc)]}, 502)

    @app.get("/stats")
    def statistics(
        request: Request,
        # Declared for /docs only: the business logic validates the raw value itself.
        from_year: Annotated[str | None, Query(alias="from")] = None,
    ):
        return respond(compute_statistics(dict(request.query_params)))

    @app.get("/file")
    def file_info():
        return respond(describe_file())

    return app
