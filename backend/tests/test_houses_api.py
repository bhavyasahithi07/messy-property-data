from typing import Any

import pytest
from fastapi.testclient import TestClient
from helpers import DATA, GOOD_ROW, IMPORT_DATE, to_csv
from sqlalchemy import Engine

from app.importing import import_csv
from app.main import create_app


@pytest.fixture
def client(database: Engine) -> TestClient:
    return TestClient(create_app(database))


def send(database: Engine, *changes: dict[str, str]) -> None:
    rows = [{**GOOD_ROW, **change} for change in changes]
    import_csv(database, "file.csv", to_csv(rows), IMPORT_DATE)


def send_messy(database: Engine) -> None:
    content = (DATA / "messy-properties.csv").read_bytes()
    import_csv(database, "messy.csv", content, IMPORT_DATE)


def list_houses(client: TestClient, **params: str) -> dict[str, Any]:
    response = client.get("/api/houses", params=params)
    assert response.status_code == 200
    body: dict[str, Any] = response.json()
    return body


def open_house(client: TestClient) -> dict[str, Any]:
    """The first house in the list."""
    house_id = list_houses(client)["houses"][0]["id"]
    body: dict[str, Any] = client.get(f"/api/houses/{house_id}").json()
    return body


# The list


def test_no_houses(client: TestClient) -> None:
    assert (list_houses(client)["total"], list_houses(client)["houses"]) == (0, [])


def test_the_messy_file_lists_100_of_120_houses(
    client: TestClient, database: Engine
) -> None:
    send_messy(database)
    body = list_houses(client)
    assert (body["total"], len(body["houses"])) == (120, 100)


def test_a_house_in_the_list(client: TestClient, database: Engine) -> None:
    send(database, {"address": "12 Oak St # a", "zip": "", "list_price": "12"})
    [house] = list_houses(client)["houses"]
    house.pop("id")
    assert house == {
        "address": "12 Oak St Unit A, Dallas, TX",
        "status": "waiting for review",
        "open_questions": 1,
        "list_price": None,
        "sqft": "1500",
        "beds": "3",
        "baths": "2",
    }


# One house


def test_a_house_shows_its_values_and_blanks(
    client: TestClient, database: Engine
) -> None:
    send(database, {"zip": "", "list_price": "12"})
    house = open_house(client)
    values = {item["field"]: item["value"] for item in house["values"]}
    assert (values["sqft"], values["listed_date"]) == ("1500", "2026-05-01")
    assert (values["status"], values["list_price"]) == ("Active", None)
    # The price is waiting for a person, so it isn't called missing.
    assert house["missing_fields"] == ["zip"]
    assert (house["status"], house["open_questions"]) == ("waiting for review", 1)


def test_history_says_who_what_and_why(client: TestClient, database: Engine) -> None:
    send(
        database,
        {"record_id": "A", "zip": "", "list_price": "12", "city": "DALLAS "},
        {"record_id": "B", "source": "LEGACY", "list_price": "13"},
    )
    review_id = client.get("/api/reviews").json()["reviews"][0]["id"]
    client.post(
        f"/api/reviews/{review_id}/answer",
        json={"decision": "edit", "name": "Sam", "value": "210000"},
    )

    house = open_house(client)
    person, filled = house["history"]
    for line in (person, filled):
        assert line.pop("changed_at")
    # The newest is first.
    assert person == {
        "field": "list_price",
        "from_value": "12 (A), 13 (B)",
        "to_value": "210000",
        "who": "Sam",
        "is_person": True,
        "reason": "Typed by hand",
        "row": None,
        "file_name": None,
    }
    assert filled == {
        "field": "zip",
        "from_value": None,
        "to_value": "75236",
        "who": "filled from another row",
        "is_person": False,
        "reason": "Taken from B. Not usable: A (blank)",
        "row": "B",
        "file_name": "file.csv",
    }
    fixes = {(line["field"], line["from_value"]) for line in house["format_fixes"]}
    assert fixes == {("city", "DALLAS "), ("source", "LEGACY")}


def test_a_learned_date_is_not_hidden_with_the_format_fixes(
    client: TestClient, database: Engine
) -> None:
    clear = [
        {"address": f"9{day} Elm St", "listed_date": f"5/{day}/2026"}
        for day in (20, 21, 22)
    ]
    send(database, {"address": "1 Elm St", "listed_date": "6/7/2026"}, *clear)
    house = open_house(client)
    assert [line["field"] for line in house["history"]] == ["listed_date"]
    assert house["format_fixes"] == []


@pytest.mark.parametrize("number", [0, 999])
def test_a_house_that_does_not_exist(client: TestClient, number: int) -> None:
    response = client.get(f"/api/houses/{number}")
    assert (response.status_code, response.json()["code"]) == (404, "house_not_found")
    assert response.json()["message"] == (
        "This house doesn't exist. It may have been cleared. Go back to the list."
    )


# Search


def addresses(client: TestClient, **params: str) -> list[str]:
    return [house["address"] for house in list_houses(client, **params)["houses"]]


@pytest.mark.parametrize(
    ("search", "found"),
    [
        ("oak", ["12 Oak St, Dallas, TX", "12 Oak St Unit A, Houston, TX"]),
        ("DALLAS", ["9 Elm Ave, Dallas, TX", "12 Oak St, Dallas, TX"]),
        ("12 oak street, dallas", ["12 Oak St, Dallas, TX"]),
        ("houston unit a", ["12 Oak St Unit A, Houston, TX"]),
        ("%", []),
        ("_", []),
        ("nowhere", []),
        ("\x00oak dallas", ["12 Oak St, Dallas, TX"]),
    ],
)
def test_search_by_address_or_city(
    client: TestClient, database: Engine, search: str, found: list[str]
) -> None:
    send(
        database,
        {"address": "12 Oak St"},
        {"address": "12 Oak St Unit A", "city": "Houston"},
        {"address": "9 Elm Ave"},
    )
    assert set(addresses(client, search=search)) == set(found)
    assert list_houses(client, search=search)["total"] == len(found)
    assert list_houses(client, search="  ")["total"] == 3


def test_search_looks_past_the_first_100(client: TestClient, database: Engine) -> None:
    send_messy(database)
    first_100 = {house["address"] for house in list_houses(client)["houses"]}
    # Every house of the city that comes last can still be found.
    in_memphis = addresses(client, search="memphis")
    assert in_memphis
    assert not first_100.issuperset(in_memphis)


def test_a_very_long_search_is_refused(client: TestClient) -> None:
    response = client.get("/api/houses", params={"search": "x" * 201})
    assert (response.status_code, response.json()["code"]) == (422, "invalid_input")


def test_search_does_not_change_the_export_counts(
    client: TestClient, database: Engine
) -> None:
    send(database, {})
    assert list_houses(client, search="nowhere")["export"]["ready"] == 1


# Filter


def test_filters_of_the_messy_file(client: TestClient, database: Engine) -> None:
    send_messy(database)
    totals = {
        status: list_houses(client, status=status)["total"]
        for status in ("complete", "has gaps", "needs review", "rejected")
    }
    assert totals == {
        "complete": 68,
        "has gaps": 37,
        "needs review": 15,
        "rejected": 0,
    }


def test_filter_and_search_work_together(client: TestClient, database: Engine) -> None:
    send(
        database,
        {"address": "1 Oak St", "list_price": "12"},
        {"address": "2 Oak St"},
        {"address": "3 Elm St", "list_price": "12"},
    )
    found = addresses(client, status="needs review", search="oak")
    assert found == ["1 Oak St, Dallas, TX"]


def test_a_rejected_house_moves_to_its_own_filter(
    client: TestClient, database: Engine
) -> None:
    send(database, {"list_price": "12"})
    review_id = client.get("/api/reviews").json()["reviews"][0]["id"]
    client.post(
        f"/api/reviews/{review_id}/answer", json={"decision": "reject", "name": "Sam"}
    )
    assert len(addresses(client, status="rejected")) == 1
    assert addresses(client, status="needs review") == []


def test_needs_review_is_any_open_question(
    client: TestClient, database: Engine
) -> None:
    # A settled house keeps its status while a new row waits, as decision 16 says.
    send(database, {})
    send(database, {"source": "Legacy", "year_built": "2019"})
    assert len(addresses(client, status="needs review")) == 1
    assert len(addresses(client, status="complete")) == 1


def test_an_unknown_filter_is_refused(client: TestClient) -> None:
    response = client.get("/api/houses", params={"status": "sold"})
    assert (response.status_code, response.json()["code"]) == (422, "invalid_input")
