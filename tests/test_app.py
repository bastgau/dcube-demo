import shutil
import subprocess
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).parents[1] / "src" / "demo" / "app.py")


@pytest.fixture(autouse=True)
def fake_machine(monkeypatch, tmp_path):
    """Isolate the app from the real machine: home folder, variables and tools."""
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.delenv("APP_TITLE", raising=False)
    monkeypatch.delenv("APP_ENV", raising=False)
    monkeypatch.setattr(shutil, "which", lambda name: f"/usr/bin/{name}")
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda cmd, **_: subprocess.CompletedProcess(cmd, 0, stdout=f"{cmd[0]} 1.0\n"),
    )
    return tmp_path


def run_app():
    app = AppTest.from_file(APP).run()
    assert not app.exception
    return app


def test_defaults_without_env_variables():
    app = run_app()

    assert app.title[0].value == "APP_TITLE missing: the .env file is not loaded"
    assert app.caption[0].value == "Environment: not set"


def test_env_variables_are_displayed(monkeypatch):
    monkeypatch.setenv("APP_TITLE", "My title")
    monkeypatch.setenv("APP_ENV", "test")

    app = run_app()

    assert app.title[0].value == "My title"
    assert app.caption[0].value == "Environment: test"


def test_tool_versions():
    table = run_app().table[0].value

    assert list(table["version"]) == [
        "uv 1.0",
        "prek 1.0",
        "jq 1.0",
        "gh 1.0",
        "git 1.0",
    ]


def test_missing_tools(monkeypatch):
    monkeypatch.setattr(shutil, "which", lambda _: None)

    table = run_app().table[0].value

    assert set(table["version"]) == {"❌ missing"}


def test_ssh_not_mounted():
    assert run_app().warning[0].value == "~/.ssh is not mounted"


def test_ssh_mounted(fake_machine):
    (fake_machine / ".ssh").mkdir()
    (fake_machine / ".ssh" / "id_test").touch()

    assert run_app().success[0].value == "~/.ssh mounted: 1 file(s), writable"


def test_cache_size(fake_machine):
    (fake_machine / ".cache").mkdir()
    (fake_machine / ".cache" / "blob").write_bytes(b"x" * 2_000_000)

    assert "2.0 MB" in run_app().info[0].value


def test_greeting_follows_the_input():
    app = run_app()

    app.text_input[0].input("Ada").run()

    assert app.markdown[-1].value == "Hello Ada 👋"
