import pytest
from fastapi.testclient import TestClient
from helpers import DATA, IMPORT_DATE
from sqlalchemy import Engine, func, select

from app import importing
from app.database import Lock, wait_for_lock
from app.importing import import_csv
from app.main import create_app
from app.tables import Base


@pytest.fixture
def client(database: Engine) -> TestClient:
    content = (DATA / "messy-properties.csv").read_bytes()
    import_csv(database, "messy.csv", content, IMPORT_DATE)
    return TestClient(create_app(database))


def sizes(database: Engine) -> set[int]:
    with database.connect() as connection:
        return {
            connection.scalar(select(func.count()).select_from(table)) or 0
            for table in Base.metadata.tables.values()
        }


@pytest.mark.parametrize("body", [{}, {"confirm": ""}, {"confirm": "clear"}])
def test_nothing_is_deleted_without_the_word(
    client: TestClient, database: Engine, body: dict[str, str]
) -> None:
    before = sizes(database)
    response = client.post("/api/clear", json=body)
    assert (response.status_code, response.json()["code"]) == (422, "not_confirmed")
    assert response.json()["message"] == (
        "Nothing was deleted. Type CLEAR in capitals to delete everything."
    )
    assert sizes(database) == before


def test_clearing_empties_every_table_and_a_new_import_works(
    client: TestClient, database: Engine
) -> None:
    old_id = client.get("/api/imports").json()["imports"][0]["id"]
    response = client.post("/api/clear", json={"confirm": "CLEAR"})
    assert (response.status_code, response.json()) == (200, {"houses_deleted": 120})
    assert sizes(database) == {0}

    content = (DATA / "messy-properties.csv").read_bytes()
    report = client.post("/api/imports", files={"file": ("m.csv", content)}).json()
    assert (report["rows"]["new"], report["houses"]["added"]) == (187, 120)
    # An old page must not show or answer something new by its old number.
    assert report["id"] > old_id


def test_clearing_waits_for_an_import(
    client: TestClient, database: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(importing, "LONGEST_WAIT", "50ms")
    with database.begin() as other_import:
        wait_for_lock(other_import, Lock.IMPORT)
        response = client.post("/api/clear", json={"confirm": "CLEAR"})
    assert (response.status_code, response.json()["code"]) == (503, "import_busy")
    assert 0 not in sizes(database)
