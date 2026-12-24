import csv
import io
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from helpers import DATA, GOOD_ROW, IMPORT_DATE, read_file, to_csv
from sqlalchemy import Engine, update

from app.export import COLUMNS, safe_cell
from app.importing import import_csv
from app.main import create_app
from app.tables import Property


@pytest.fixture
def client(database: Engine) -> TestClient:
    return TestClient(create_app(database))


def send(database: Engine, *changes: dict[str, str]) -> None:
    rows = [{**GOOD_ROW, **change} for change in changes]
    import_csv(database, "file.csv", to_csv(rows), IMPORT_DATE)


def export(client: TestClient) -> list[dict[str, str]]:
    response = client.get("/api/houses/export.csv")
    assert response.status_code == 200
    # Excel needs the hidden mark to show accents.
    assert response.content.startswith(b"\xef\xbb\xbf")
    text = io.StringIO(response.content.decode("utf-8-sig"), newline="")
    return list(csv.DictReader(text))


def test_the_messy_file_exports_105_houses(
    client: TestClient, database: Engine
) -> None:
    content = (DATA / "messy-properties.csv").read_bytes()
    import_csv(database, "messy.csv", content, IMPORT_DATE)
    rows = export(client)
    assert len(rows) == 105
    assert sum(row["missing_fields"] == "" for row in rows) <= 68
    gaps = {"zip", "beds", "baths"}
    assert sum(bool(gaps & set(r["missing_fields"].split("; "))) for r in rows) == 37
    assert client.get("/api/houses").json()["export"] == {"ready": 105, "left_out": 15}


def test_exported_values_match_the_answer_key(
    client: TestClient, database: Engine
) -> None:
    content = (DATA / "messy-properties.csv").read_bytes()
    import_csv(database, "messy.csv", content, IMPORT_DATE)
    exported = {(row["address"], row["city"]): row for row in export(client)}
    key = [
        row
        for row in read_file("properties.csv")
        if (row["address"], row["city"]) in exported
    ]
    assert len(key) == 27
    for row in key:
        found = exported[row["address"], row["city"]]
        for name in ("zip", "beds", "baths", "sqft", "year_built", "list_price"):
            assert Decimal(found[name]) == Decimal(row[name]), (row["address"], name)


def test_a_house_with_gaps_names_every_blank(
    client: TestClient, database: Engine
) -> None:
    send(database, {"address": "12 Oak St # a", "zip": "", "rent_estimate_monthly": ""})
    [row] = export(client)
    assert list(row) == list(COLUMNS)
    assert (row["address"], row["city"], row["state"]) == (
        "12 Oak St Unit A",
        "Dallas",
        "TX",
    )
    assert (row["zip"], row["status"], row["listed_date"]) == (
        "",
        "Active",
        "2026-05-01",
    )
    assert row["missing_fields"] == "zip; rent_estimate_monthly"


def test_waiting_and_rejected_houses_are_left_out(
    client: TestClient, database: Engine
) -> None:
    send(
        database,
        {"address": "1 Oak St"},
        {"address": "2 Oak St", "list_price": "12"},
        {"address": "3 Oak St"},
    )
    with database.begin() as connection:
        connection.execute(
            update(Property)
            .where(Property.street == "3 Oak St")
            .values(status="rejected")
        )
    assert [row["address"] for row in export(client)] == ["1 Oak St"]
    assert client.get("/api/houses").json()["export"] == {"ready": 1, "left_out": 2}


def test_a_settled_house_stays_in_while_a_new_row_waits(
    client: TestClient, database: Engine
) -> None:
    send(database, {})
    send(database, {"source": "Legacy", "year_built": "2019"})
    assert len(export(client)) == 1


@pytest.mark.parametrize(
    ("text", "safe"),
    [
        ("=1+1", "'=1+1"),
        ("+1", "'+1"),
        ("-1", "'-1"),
        ("@SUM(A1)", "'@SUM(A1)"),
        ("Dallas", "Dallas"),
        ("", ""),
    ],
)
def test_a_spreadsheet_can_not_run_a_cell(text: str, safe: str) -> None:
    assert safe_cell(text) == safe


def test_a_formula_in_a_file_is_exported_safely(
    client: TestClient, database: Engine
) -> None:
    send(database, {"status": "=1+1", "property_type": "@SUM(A1)"})
    [row] = export(client)
    assert (row["status"], row["property_type"]) == ("'=1+1", "'@sum(a1)")


def test_an_empty_export_still_has_its_header(client: TestClient) -> None:
    assert export(client) == []
    assert client.get("/api/houses").json()["export"] == {"ready": 0, "left_out": 0}
