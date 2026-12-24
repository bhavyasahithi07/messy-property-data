from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import httpx
import pytest
from fastapi.testclient import TestClient
from helpers import DATA, GOOD_ROW, IMPORT_DATE, to_csv
from sqlalchemy import Engine, Row, select, text

from app import reviewing
from app.importing import import_csv
from app.main import create_app
from app.tables import Change, Property, RawRow, Review


@pytest.fixture
def client(database: Engine) -> TestClient:
    return TestClient(create_app(database))


def send(database: Engine, *changes: dict[str, str]) -> None:
    rows = [{**GOOD_ROW, **change} for change in changes]
    import_csv(database, "file.csv", to_csv(rows), IMPORT_DATE)


def queue(client: TestClient) -> list[dict[str, Any]]:
    reviews: list[dict[str, Any]] = client.get("/api/reviews").json()["reviews"]
    return reviews


def answer(client: TestClient, decision: str, **body: object) -> httpx.Response:
    """Answer the first open question."""
    review_id = body.pop("review_id", None) or queue(client)[0]["id"]
    response: httpx.Response = client.post(
        f"/api/reviews/{review_id}/answer",
        json={"decision": decision, "name": "Sam", **body},
    )
    return response


def assert_error(response: httpx.Response, status: int, code: str) -> str:
    assert (response.status_code, response.json()["code"]) == (status, code)
    message: str = response.json()["message"]
    return message


def houses(database: Engine) -> Sequence[Row[Any]]:
    with database.connect() as connection:
        return connection.execute(
            select(Property).order_by(Property.building_number)
        ).all()


def rows(database: Engine) -> dict[str, Row[Any]]:
    with database.connect() as connection:
        return {row.name: row for row in connection.execute(select(RawRow))}


def by_people(database: Engine) -> Sequence[Row[Any]]:
    with database.connect() as connection:
        return connection.execute(
            select(Change).where(Change.person.is_not(None)).order_by(Change.id)
        ).all()


def snapshot(database: Engine) -> list[Sequence[Row[Any]]]:
    with database.connect() as connection:
        return [
            connection.execute(select(table).order_by(table.id)).all()
            for table in (Property, Review, RawRow, Change)
        ]


A = {"record_id": "A"}
B = {"record_id": "B", "source": "Manual Entry"}
C = {"record_id": "C", "source": "Legacy"}


# The queue


def test_the_messy_file_gives_15_questions_price_first(
    client: TestClient, database: Engine
) -> None:
    content = (DATA / "messy-properties.csv").read_bytes()
    import_csv(database, "messy.csv", content, IMPORT_DATE)
    body = client.get("/api/reviews").json()
    assert (body["total"], len(body["reviews"])) == (15, 15)
    fields = [review["field"] for review in body["reviews"]]
    assert fields == ["list_price"] * 8 + ["sqft"] * 7
    suggested = {r["suggested_value"] for r in body["reviews"]} - {None}
    assert suggested == {"218000", "106000", "322000"}


def test_a_question_shows_its_reason_values_and_suggestion(
    client: TestClient, database: Engine
) -> None:
    send(database, A, {**B, "list_price": "$210,000"})
    [review] = queue(client)
    assert review["house"]["address"] == "12 Oak St, Dallas, TX"
    assert review["question"] == "Which value is right?"
    assert "Rows disagree" in review["reason"]
    assert review["suggested_value"] == "200000"
    assert "Partner Feed" in review["suggestion_reason"]
    shown = [(o["name"], o["source"], o["original"]) for o in review["options"]]
    assert shown == [
        ("A", "Partner Feed", "200000"),
        ("B", "Manual Entry", "$210,000"),
    ]


def test_an_empty_queue(client: TestClient) -> None:
    assert client.get("/api/reviews").json() == {"total": 0, "reviews": []}


# Approve


@pytest.mark.parametrize(("value", "row"), [("200000", "A"), ("210000", "B")])
def test_approving_a_value_saves_it_with_its_history(
    client: TestClient, database: Engine, value: str, row: str
) -> None:
    send(database, A, {**B, "list_price": "210000"})
    response = answer(client, "approve", value=value)
    assert response.status_code == 200
    assert response.json()["open_questions"] == 0

    [house] = houses(database)
    assert (house.list_price, house.status) == (int(value), "complete")
    [line] = by_people(database)
    assert (line.field, line.to_value, line.person) == ("list_price", value, "Sam")
    assert line.from_value == {"200000": "210000", "210000": "200000"}[value]
    assert line.raw_row_id == rows(database)[row].id
    assert line.reason == f"Approved the value from {row}"


def test_approving_an_impossible_value_needs_a_reason(
    client: TestClient, database: Engine
) -> None:
    send(database, {"list_price": "12"})
    before = snapshot(database)
    message = assert_error(answer(client, "approve", value="12"), 422, "reason_needed")
    assert message == (
        "Price $12 is below the $5,000 minimum. Write a reason to use it anyway."
    )
    assert snapshot(database) == before

    assert answer(client, "approve", value="12", note="Tax sale").status_code == 200
    assert houses(database)[0].list_price == 12
    assert by_people(database)[0].reason == "Tax sale"


def test_a_suspicious_value_can_be_approved_without_a_reason(
    client: TestClient, database: Engine
) -> None:
    send(database, {"sqft": "400"})
    assert answer(client, "approve", value="400").status_code == 200
    assert houses(database)[0].status == "complete"


def test_there_must_be_a_value_to_approve(client: TestClient, database: Engine) -> None:
    send(database, {"list_price": ""})
    for body in ({}, {"value": ""}, {"value": "5000"}):
        assert_error(answer(client, "approve", **body), 422, "value_missing")


def test_only_a_shown_value_can_be_approved(
    client: TestClient, database: Engine
) -> None:
    send(database, {"list_price": "12"})
    assert_error(answer(client, "approve", value="13"), 422, "value_not_offered")


# Edit


def test_an_edit_saves_the_typed_value(client: TestClient, database: Engine) -> None:
    send(database, {"list_price": "12"})
    assert answer(client, "edit", value="$215,000").status_code == 200
    [house] = houses(database)
    assert (house.list_price, house.status) == (215_000, "complete")
    [line] = by_people(database)
    assert (line.from_value, line.to_value) == ("12", "215000")
    assert (line.raw_row_id, line.reason) == (None, "Typed by hand")


def test_an_edit_outside_the_limits_needs_a_reason(
    client: TestClient, database: Engine
) -> None:
    send(database, {"list_price": ""})
    for value in ("12", "20000"):
        assert_error(answer(client, "edit", value=value), 422, "reason_needed")
    assert houses(database)[0].list_price is None
    answer(client, "edit", value="12000000", note="Beach villa, checked")
    assert houses(database)[0].list_price == 12_000_000


@pytest.mark.parametrize("value", [None, "", "call us", "-5", "9" * 40])
def test_an_edit_that_makes_no_sense_is_refused(
    client: TestClient, database: Engine, value: str | None
) -> None:
    send(database, {"list_price": ""})
    response = answer(client, "edit", value=value, note="Sure")
    message = assert_error(response, 422, "value_not_usable")
    assert message.endswith(".")
    assert houses(database)[0].list_price is None


# Reject


def test_rejecting_closes_the_questions_about_values(
    client: TestClient, database: Engine
) -> None:
    send(database, {"list_price": "12", "sqft": "9"})
    response = answer(client, "reject", note="Not ours")
    assert response.json()["open_questions"] == 0
    assert houses(database)[0].status == "rejected"
    with database.connect() as connection:
        answers = connection.execute(select(Review.decision, Review.decided_by)).all()
    assert [tuple(row) for row in answers] == [("rejected", "Sam")] * 2
    [line] = by_people(database)
    assert (line.field, line.to_value, line.reason) == ("house", "rejected", "Not ours")


def test_rejecting_keeps_a_question_about_another_building(
    client: TestClient, database: Engine
) -> None:
    send(database, {"list_price": "12"})
    send(database, {**B, "year_built": "2019"})
    answer(client, "reject")
    [left] = queue(client)
    assert left["question"] == "Is this the same house?"


# Answered once


def test_a_second_answer_is_told_who_was_first(
    client: TestClient, database: Engine
) -> None:
    send(database, {"list_price": "12"})
    review_id = queue(client)[0]["id"]
    answer(client, "edit", value="215000", name="Ana")
    before = snapshot(database)
    response = answer(client, "reject", review_id=review_id)
    assert assert_error(response, 409, "already_answered") == (
        "Ana already answered this question (edited). Your answer was not saved."
    )
    assert snapshot(database) == before


def test_a_later_file_can_be_first(client: TestClient, database: Engine) -> None:
    send(database, {"list_price": "12"})
    review_id = queue(client)[0]["id"]
    send(database, C)
    response = answer(client, "reject", review_id=review_id)
    message = assert_error(response, 409, "already_answered")
    assert message.startswith("A later file already answered this question")


def test_two_answers_at_once(client: TestClient, database: Engine) -> None:
    send(database, {"list_price": "12"})
    review_id = queue(client)[0]["id"]
    with ThreadPoolExecutor() as pool:
        runs = [
            pool.submit(answer, client, "edit", value=value, review_id=review_id)
            for value in ("215000", "216000")
        ]
    assert sorted(run.result().status_code for run in runs) == [200, 409]
    assert len(by_people(database)) == 1


def test_an_error_halfway_saves_nothing(
    client: TestClient, database: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    def crash(*_: object, **__: object) -> None:
        raise RuntimeError("forced")

    send(database, {"list_price": "12"})
    before = snapshot(database)
    monkeypatch.setattr(reviewing, "save_lines", crash)
    assert answer(client, "edit", value="215000").status_code == 500
    assert snapshot(database) == before


# Other errors


def test_a_name_is_needed(client: TestClient, database: Engine) -> None:
    send(database, {"list_price": "12"})
    for name in ("", "  ", "\x00"):
        response = answer(client, "reject", name=name)
        assert assert_error(response, 422, "name_missing") == (
            "Enter your name, so the history can show who decided."
        )


def test_text_postgres_can_not_store_is_cleaned(
    client: TestClient, database: Engine
) -> None:
    send(database, {"list_price": "12"})
    answer(client, "reject", name="S\x00am", note="Not\x00 ours")
    [line] = by_people(database)
    assert (line.person, line.reason) == ("Sam", "Not ours")


def test_an_unknown_review(client: TestClient) -> None:
    for number in (999, 0):
        response = answer(client, "reject", review_id=number or "0")
        assert_error(response, 404, "review_not_found")


def test_the_answer_must_fit_the_question(client: TestClient, database: Engine) -> None:
    send(database, {"list_price": "12"})
    assert_error(answer(client, "same"), 422, "wrong_answer")


# Is this the same house?


def test_same_house_merges_the_rows(client: TestClient, database: Engine) -> None:
    send(database, {**A, "zip": ""}, {**B, "year_built": "2019"}, C)
    assert_error(answer(client, "approve", value="1995"), 422, "wrong_answer")
    assert answer(client, "same").status_code == 200

    [house] = houses(database)
    # 1995 is in two of three rows.
    assert (house.year_built, house.zip, house.status) == (1995, "75236", "complete")
    assert {row.result for row in rows(database).values()} == {"used"}
    [line] = by_people(database)
    assert (line.field, line.to_value) == ("house", "same house")


def test_same_house_can_raise_the_price_question_that_was_on_hold(
    client: TestClient, database: Engine
) -> None:
    send(database, A, {**B, "year_built": "2019", "list_price": "210000"})
    assert answer(client, "same").json()["open_questions"] == 1
    [review] = queue(client)
    assert review["field"] == "list_price"
    assert houses(database)[0].status == "waiting for review"


def test_same_house_keeps_the_saved_facts(client: TestClient, database: Engine) -> None:
    send(database, {**A, "zip": ""})
    send(database, {**B, "year_built": "2019", "list_price": "210000"})
    answer(client, "same")
    [house] = houses(database)
    assert (house.year_built, house.list_price, house.zip) == (1995, 200_000, "75236")
    assert rows(database)["B"].result == "used"


def test_different_houses_makes_a_second_house(
    client: TestClient, database: Engine
) -> None:
    send(database, A, {**B, "year_built": "2019", "zip": "", "address": "12 OAK ST"})
    answer(client, "different")
    first, second = houses(database)
    assert (first.year_built, first.status) == (1995, "complete")
    assert (second.year_built, second.building_number) == (2019, 2)
    # Nothing is shared between two houses.
    assert (second.zip, second.status) == (None, "has gaps")
    saved = rows(database)
    assert (saved["A"].property_id, saved["B"].property_id) == (first.id, second.id)
    assert {saved["A"].result, saved["B"].result} == {"used"}
    # The history of row B moved with it.
    with database.connect() as connection:
        owners = connection.scalars(
            select(Change.property_id).where(Change.field == "address")
        ).all()
    assert owners == [second.id]
    assert {line.property_id for line in by_people(database)} == {first.id, second.id}


def test_different_from_a_settled_house(client: TestClient, database: Engine) -> None:
    send(database, A)
    before = houses(database)[0]
    send(database, {**B, "year_built": "2019"})
    answer(client, "different")
    first, second = houses(database)
    assert first == before
    assert (second.year_built, second.status) == (2019, "complete")


def test_a_row_that_fits_both_houses_is_asked_about_again(
    client: TestClient, database: Engine
) -> None:
    unclear = {**C, "year_built": "", "zip": "75224"}
    send(database, A, {**B, "year_built": "2019"}, unclear)
    answer(client, "different")

    [review] = queue(client)
    assert [b["number"] for b in review["buildings"]] == [1, 2]
    assert rows(database)["C"].result == "waiting"
    message = assert_error(answer(client, "same"), 422, "building_missing")
    assert message == "Choose which building it is."

    answer(client, "same", building=2)
    assert queue(client) == []
    first, second = houses(database)
    assert rows(database)["C"].property_id == second.id
    assert (first.zip, second.zip) == ("75236", "75236")


def test_dates_of_waiting_rows_are_read_as_in_their_file(
    client: TestClient, database: Engine
) -> None:
    clear = [
        {"address": f"{day} Elm St", "listed_date": f"5/{day}/2026"}
        for day in (20, 21, 22)
    ]
    waiting = {**B, "year_built": "2019", "listed_date": "6/7/2026"}
    send(database, *clear, A, waiting)
    answer(client, "different")
    with database.connect() as connection:
        listed = connection.scalar(
            select(Property.listed_date).where(Property.building_number == 2)
        )
    assert str(listed) == "2026-06-07"


def test_an_answer_word_the_app_does_not_know_is_refused(database: Engine) -> None:
    send(database, {"list_price": "12"})
    with (
        pytest.raises(Exception, match="reviews_decision_check"),
        database.begin() as connection,
    ):
        connection.execute(
            text("UPDATE reviews SET decision = 'maybe', decided_at = now()")
        )
