import logging

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import Engine

from app.database import create_database_engine
from app.main import create_app

# Nothing listens on port 1, so connecting is refused.
UNREACHABLE = SecretStr("postgresql+psycopg://someone:hunter2@127.0.0.1:1/homes")


def test_health_is_ok_when_the_database_is_up(engine: Engine) -> None:
    response = TestClient(create_app(engine)).get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}


def test_health_is_503_when_the_database_is_down(
    caplog: pytest.LogCaptureFixture,
) -> None:
    app = create_app(create_database_engine(UNREACHABLE))
    response = TestClient(app).get("/api/health")

    assert response.status_code == 503
    body = response.json()
    assert body["code"] == "database_unavailable"
    assert body["message"] == (
        "The app can't reach its database. Wait a minute and try again."
    )

    errors = [r.getMessage() for r in caplog.records if r.levelno >= logging.ERROR]
    assert len(errors) == 1
    assert body["request_id"] in errors[0]
    assert "hunter2" not in caplog.text + response.text
