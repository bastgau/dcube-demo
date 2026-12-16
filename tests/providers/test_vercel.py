"""Vercel adapter, without Vercel: the ASGI `app` is called by FastAPI's test client.
Does not replace `vercel dev` or a deployment."""

import importlib.util
from pathlib import Path

from fastapi.testclient import TestClient

FILE = Path(__file__).resolve().parents[2] / "src/providers/vercel/api/index.py"


def test_vercel():
    spec = importlib.util.spec_from_file_location("vercel_index", FILE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    client = TestClient(module.app)

    r = client.get("/stats?from=2024")
    assert (r.status_code, r.json()["count"], r.json()["provider"]) == (
        200,
        24,
        "vercel",
    )
    assert client.get("/stats?from=x").status_code == 400

    r = client.get("/file")
    assert (r.status_code, r.json()["rows"]) == (200, 132)


def test_local_run_keeps_the_provider_name(monkeypatch):
    from http_api import create_app

    monkeypatch.setenv("APP_PROVIDER", "local")
    r = TestClient(create_app("vercel")).get("/stats?from=x")
    assert r.json()["provider"] == "vercel (local)"
