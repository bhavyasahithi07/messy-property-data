import logging
from http import HTTPStatus

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from app.errors import REQUEST_ID_HEADER, ApiError
from app.main import create_app


def fail_unexpectedly() -> None:
    raise RuntimeError("SELECT secret FROM somewhere")


def fail_as_expected() -> None:
    raise ApiError(HTTPStatus.CONFLICT, "already_decided", "Sam decided first.")


def double(number: int) -> int:
    return number * 2


@pytest.fixture
def client(engine: Engine) -> TestClient:
    app: FastAPI = create_app(engine)
    app.get("/unexpected")(fail_unexpectedly)
    app.get("/expected")(fail_as_expected)
    app.get("/double")(double)
    return TestClient(app)


def test_unexpected_error_is_safe_and_logged_once(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    response = client.get("/unexpected")

    assert response.status_code == 500
    body = response.json()
    assert set(body) == {"code", "message", "request_id"}
    assert body["code"] == "unexpected_error"
    assert "SELECT" not in response.text
    assert "Traceback" not in response.text

    errors = [r for r in caplog.records if r.levelno >= logging.ERROR]
    assert len(errors) == 1
    assert errors[0].exc_info is not None
    assert body["request_id"] in errors[0].getMessage()


def test_expected_error_keeps_its_status_and_message(client: TestClient) -> None:
    response = client.get("/expected")
    assert response.status_code == 409
    assert response.json()["code"] == "already_decided"
    assert response.json()["message"] == "Sam decided first."


def test_unknown_address_uses_the_same_shape(client: TestClient) -> None:
    response = client.get("/nowhere")
    assert response.status_code == 404
    assert response.json()["code"] == "not_found"
    assert "Check the link" in response.json()["message"]


def test_wrong_method_uses_the_same_shape(client: TestClient) -> None:
    response = client.post("/double")
    assert response.status_code == 405
    assert response.json()["code"] == "method_not_allowed"
    assert "Refresh the page" in response.json()["message"]


def test_invalid_input_names_the_field(client: TestClient) -> None:
    response = client.get("/double", params={"number": "abc"})
    assert response.status_code == 422
    assert response.json()["code"] == "invalid_input"
    assert "number" in response.json()["message"]


def test_each_response_has_its_own_request_id(client: TestClient) -> None:
    first = client.get("/double", params={"number": 2})
    second = client.get("/nowhere")
    assert first.headers[REQUEST_ID_HEADER] != second.headers[REQUEST_ID_HEADER]
    assert second.headers[REQUEST_ID_HEADER] == second.json()["request_id"]
