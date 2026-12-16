"""AWS and GCP adapters, without any cloud."""

import json

from fastapi.testclient import TestClient


def event(path, params=None):
    """Lambda Function URL event (format 2.0), reduced to the fields read by the adapter."""
    return {
        "version": "2.0",
        "rawPath": path,
        "rawQueryString": "&".join(f"{k}={v}" for k, v in (params or {}).items()),
        "headers": {"host": "localhost"},
        "requestContext": {"http": {"method": "GET", "path": path, "sourceIp": "test"}},
        "queryStringParameters": params,
    }


def test_amazon():
    import handler

    r = handler.handler(event("/stats", {"from": "2024"}), None)
    body = json.loads(r["body"])
    assert (r["statusCode"], body["count"], body["provider"]) == (200, 24, "aws-lambda")
    assert handler.handler(event("/stats", {"from": "x"}), None)["statusCode"] == 400
    assert handler.handler(event("/other"), None)["statusCode"] == 404


def test_amazon_source_down(source_down):
    import handler

    assert handler.handler(event("/stats"), None)["statusCode"] == 502


def test_google():
    import main

    client = TestClient(main.app)
    r = client.get("/stats?from=2024")
    assert (r.status_code, r.json()["count"], r.json()["provider"]) == (
        200,
        24,
        "cloud-run",
    )
    assert client.get("/stats?from=x").status_code == 400
