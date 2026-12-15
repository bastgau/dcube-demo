"""The src/providers/<cloud> folders are not packages: make them importable.
The download is replaced by a small CSV: the tests do not use the network."""

import sys
from pathlib import Path

import pytest

PROVIDERS = Path(__file__).resolve().parents[2] / "src" / "providers"
for folder in ("azure", "amazon", "google", "vercel"):
    sys.path.insert(0, str(PROVIDERS / folder))

CSV = "Date,Decimal Date,Average\n" + "\n".join(
    f"{y}-{m:02d},0,{400 + y - 2015}.0" for y in range(2015, 2026) for m in range(1, 13)
)


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    import application.service

    monkeypatch.setattr(application.service, "download", lambda url: CSV)


@pytest.fixture(autouse=True)
def default_provider(monkeypatch):
    """The dev container sets APP_PROVIDER=local (.devcontainer/.env): test the adapters' defaults."""
    monkeypatch.delenv("APP_PROVIDER", raising=False)


@pytest.fixture
def source_down(monkeypatch):
    import application.service
    from application import SourceUnavailable

    def down(url):
        raise SourceUnavailable("download failed: test")

    monkeypatch.setattr(application.service, "download", down)
