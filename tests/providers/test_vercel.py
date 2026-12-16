"""Vercel adapter: the WSGI `app` runs in a real local HTTP server (standard library).
Does not replace `vercel dev` or a deployment."""

import importlib.util
import json
import threading
import urllib.error
import urllib.request
from pathlib import Path
from wsgiref.simple_server import make_server

import pytest

FILE = (
    Path(__file__).resolve().parents[2]
    / "src"
    / "providers"
    / "vercel"
    / "api"
    / "index.py"
)


@pytest.fixture
def url():
    spec = importlib.util.spec_from_file_location("vercel_index", FILE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    server = make_server("127.0.0.1", 0, module.app)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def get(url):
    try:
        with urllib.request.urlopen(url) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def test_vercel(url):
    status, body = get(f"{url}/stats?from=2024")
    assert (status, body["count"], body["provider"]) == (200, 24, "vercel")
    assert get(f"{url}/stats?from=x")[0] == 400
    status, body = get(f"{url}/file")
    assert (status, body["rows"]) == (200, 132)


def test_local_run_keeps_the_provider_name(url, monkeypatch):
    monkeypatch.setenv("APP_PROVIDER", "local")
    assert get(f"{url}/stats?from=x")[1]["provider"] == "vercel (local)"


def test_file_through_the_production_rewrite(url):
    status, body = get(f"{url}/api/index?route=file")
    assert (status, body["rows"]) == (200, 132)
