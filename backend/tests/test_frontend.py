from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from app.main import create_app


@pytest.fixture
def client(engine: Engine, tmp_path: Path) -> TestClient:
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets" / "app.js").write_text("start()")
    (tmp_path / "index.html").write_text("<h1>Property data</h1>")
    return TestClient(create_app(engine, frontend_dist=tmp_path))


@pytest.mark.parametrize("path", ["/", "/imports/12", "/review", "/houses/12"])
def test_refreshing_any_page_loads_the_app(client: TestClient, path: str) -> None:
    response = client.get(path)
    assert response.status_code == 200
    assert "Property data" in response.text
    assert response.headers["Cache-Control"] == "no-cache"


def test_assets_are_served(client: TestClient) -> None:
    assert client.get("/assets/app.js").text == "start()"


def test_api_still_answers(client: TestClient) -> None:
    assert client.get("/api/health").json()["status"] == "ok"


@pytest.mark.parametrize("path", ["/api", "/api/nowhere", "/assets/missing.js"])
def test_missing_api_or_asset_is_a_404_not_the_page(
    client: TestClient, path: str
) -> None:
    response = client.get(path)
    assert response.status_code == 404
    assert response.json()["code"] == "not_found"
    assert "Check the link" in response.json()["message"]
