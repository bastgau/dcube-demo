"""Azure adapter, without Azure: a request goes through the same bridge as on the host.
Does not replace a run with `func start`."""

import asyncio
import json

import azure.functions as func
import function_app


def call(query: str = ""):
    req = func.HttpRequest(
        method="GET", url=f"http://localhost/stats{query}", body=b"", headers={}
    )
    return asyncio.run(func.AsgiMiddleware(function_app.web).handle_async(req))


def test_stats():
    resp = call("?from=2020")
    body = json.loads(resp.get_body())
    assert (resp.status_code, body["first_month"], body["provider"]) == (
        200,
        "2020-01",
        "azure-functions",
    )


def test_invalid_parameter():
    assert call("?from=abc").status_code == 400


def test_source_down(source_down):
    assert call().status_code == 502
