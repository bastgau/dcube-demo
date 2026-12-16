"""AWS and GCP adapters, without any cloud."""

import json

import flask


def event(path, params=None):
    """Lambda Function URL event (format 2.0), reduced to the fields read by the adapter."""
    return {
        "rawPath": path,
        "requestContext": {"http": {"method": "GET"}},
        "queryStringParameters": params,
    }


def test_amazon():
    import handler

    r = handler.handler(event("/stats", {"from": "2024"}), None)
    body = json.loads(r["body"])
    assert (r["statusCode"], body["count"], body["provider"]) == (200, 24, "aws-lambda")
    assert handler.handler(event("/stats", {"from": "x"}), None)["statusCode"] == 400
    assert handler.handler(event("/other"), None)["statusCode"] == 404
    r = handler.handler(event("/file"), None)
    assert (r["statusCode"], json.loads(r["body"])["rows"]) == (200, 132)


def test_amazon_source_down(source_down):
    import handler

    assert handler.handler(event("/stats"), None)["statusCode"] == 502


def test_google():
    import main

    app = flask.Flask(__name__)
    with app.test_request_context("/stats?from=2024"):
        body, status = main.statistics(flask.request)
    assert (status, body["count"], body["provider"]) == (200, 24, "cloud-run-functions")
    with app.test_request_context("/stats?from=x"):
        assert main.statistics(flask.request)[1] == 400
    with app.test_request_context("/file"):
        body, status = main.statistics(flask.request)
    assert (status, body["rows"]) == (200, 132)
