"""Azure adapter, without Azure: the function is called as the host would call it.
Does not replace a run with `func start`."""

import json

import azure.functions as func
import function_app

# get_functions() can only be called once (it checks that names are unique).
FUNCTIONS = {f.get_function_name(): f for f in function_app.app.get_functions()}


def call(**params):
    req = func.HttpRequest(method="GET", url="/stats", body=b"", params=params)
    return FUNCTIONS["statistics"].get_user_function()(req)


def test_two_http_functions():
    assert set(FUNCTIONS) == {"statistics", "file"}
    bindings = json.loads(FUNCTIONS["statistics"].get_function_json())["bindings"]
    assert {b["type"] for b in bindings} == {"httpTrigger", "http"}


def test_stats():
    resp = call(**{"from": "2020"})
    body = json.loads(resp.get_body())
    assert (resp.status_code, body["first_month"], body["provider"]) == (
        200,
        "2020-01",
        "azure-functions",
    )


def test_invalid_parameter():
    assert call(**{"from": "abc"}).status_code == 400


def test_source_down(source_down):
    assert call().status_code == 502


def test_file():
    req = func.HttpRequest(method="GET", url="/file", body=b"")
    resp = FUNCTIONS["file"].get_user_function()(req)
    assert (resp.status_code, json.loads(resp.get_body())["rows"]) == (200, 132)
