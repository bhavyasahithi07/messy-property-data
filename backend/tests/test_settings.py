from pathlib import Path

import pytest

from app.settings import SettingsError, load_settings, to_sqlalchemy_url

URL = "postgresql://someone:hunter2@db.example.com:5432/homes?sslmode=require"
CONVERTED = (
    "postgresql+psycopg://someone:hunter2@db.example.com:5432/homes?sslmode=require"
)


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Keep a developer's own .env and variables out of these tests."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("PORT", raising=False)


def test_render_url_is_converted(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", URL)
    assert load_settings().database_url.get_secret_value() == CONVERTED


def test_converted_url_is_unchanged() -> None:
    assert to_sqlalchemy_url(CONVERTED) == CONVERTED


def test_missing_url_is_named() -> None:
    with pytest.raises(SettingsError, match="DATABASE_URL: Field required"):
        load_settings()


@pytest.mark.parametrize(
    "bad_url",
    [
        "",
        "mysql://someone:hunter2@db.example.com/homes",
        "postgresql://someone:hunter2@db.example.com:hunter2/homes",
    ],
)
def test_bad_url_is_refused_without_showing_it(
    monkeypatch: pytest.MonkeyPatch, bad_url: str
) -> None:
    monkeypatch.setenv("DATABASE_URL", bad_url)
    with pytest.raises(SettingsError, match="DATABASE_URL") as caught:
        load_settings()
    assert "hunter2" not in str(caught.value)
    assert "db.example.com" not in str(caught.value)
    # A chained error would be printed in the log's stack trace.
    assert caught.value.__context__ is None or caught.value.__suppress_context__


def test_printing_settings_hides_the_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", URL)
    settings = load_settings()
    assert "hunter2" not in f"{settings!r} {settings}"


def test_port_comes_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", URL)
    assert load_settings().port == 8000
    monkeypatch.setenv("PORT", "9000")
    assert load_settings().port == 9000


@pytest.mark.parametrize("bad_port", ["abc", "0", "70000"])
def test_bad_port_is_refused(monkeypatch: pytest.MonkeyPatch, bad_port: str) -> None:
    monkeypatch.setenv("DATABASE_URL", URL)
    monkeypatch.setenv("PORT", bad_port)
    with pytest.raises(SettingsError, match="PORT"):
        load_settings()
