import csv
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from sqlalchemy import Connection, Engine, event, func, select, text
from sqlalchemy.exc import SQLAlchemyError

from app import importing
from app.database import Lock, wait_for_lock
from app.errors import ApiError
from app.importing import save_import
from app.rules.merge import Question
from app.tables import Base, Change, Import, Property, RawRow, Review

IMPORT_DATE = date(2026, 12, 23)
DATA = Path(__file__).parent / "data"


def read(name: str) -> list[dict[str, str]]:
    with (DATA / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def import_file(engine: Engine, name: str) -> int:
    return save_import(engine, name, read(name), IMPORT_DATE)


def count_rows(engine: Engine) -> dict[str, int]:
    with engine.connect() as connection:
        return {
            name: connection.scalar(select(func.count()).select_from(table)) or 0
            for name, table in Base.metadata.tables.items()
        }


@contextmanager
def statements(engine: Engine, start: str) -> Iterator[list[str]]:
    """Collect every statement that begins this way."""
    seen: list[str] = []

    def note(_c: object, _k: object, statement: str, *_: object) -> None:
        if statement.startswith(start):
            seen.append(statement)

    event.listen(engine, "before_cursor_execute", note)
    try:
        yield seen
    finally:
        event.remove(engine, "before_cursor_execute", note)


# The challenge file


def test_the_messy_file_is_saved(database: Engine) -> None:
    import_id = import_file(database, "messy-properties.csv")

    assert count_rows(database) == {
        "imports": 1,
        "raw_rows": 187,
        "properties": 120,
        "reviews": 15,
        "changes": 482,
    }
    with database.connect() as connection:
        saved = connection.execute(select(Import).where(Import.id == import_id)).one()
        statuses = connection.execute(
            select(Property.status, func.count()).group_by(Property.status)
        ).all()
    assert (saved.file_name, saved.import_date) == ("messy-properties.csv", IMPORT_DATE)
    assert (saved.rows_arrived, saved.houses_added, saved.rows_merged) == (187, 120, 67)
    assert (saved.rows_waiting, saved.rows_rejected, saved.rows_known) == (0, 0, 0)
    assert {status: count for status, count in statuses} == {
        "complete": 68,
        "has gaps": 37,
        "waiting for review": 15,
    }
    assert saved.details["clean_on_arrival"] == {"clean": 106, "rows": 187}
    assert saved.details["future_dates"] == 4
    assert {
        "field": "list_price",
        "before": 10,
        "after": 5,
        "conflicts": 3,
    } in saved.details["problems"]


def test_one_house_is_saved_with_its_evidence(database: Engine) -> None:
    import_file(database, "messy-properties.csv")
    with database.connect() as connection:
        house = connection.execute(
            select(Property).where(Property.street == "7562 Magnolia Blvd")
        ).one()
        rows = connection.execute(
            select(RawRow).where(RawRow.property_id == house.id).order_by(RawRow.id)
        ).all()
        review = connection.execute(
            select(Review).where(Review.property_id == house.id)
        ).one()
        [zip_change] = connection.execute(
            select(Change).where(Change.property_id == house.id, Change.field == "zip")
        ).all()

    assert (house.city, house.state, house.unit) == ("Atlanta", "GA", None)
    assert (house.status, house.list_price) == ("waiting for review", None)
    assert (house.beds, house.baths, house.zip) == (5, Decimal("1.5"), "30383")
    assert (house.listing_status, house.listed_date) == ("Pending", date(2026, 12, 2))

    assert [row.name for row in rows] == ["R0032", "R0142", "R0170"]
    assert [row.row_number for row in rows] == [33, 143, 171]
    assert {row.result for row in rows} == {"used"}
    # The original text is untouched, down to the space.
    assert rows[1].original["city"] == "Atlanta "
    assert rows[1].original["source"] == "LEGACY"

    assert (review.question, review.field) == (Question.WHICH_VALUE, "list_price")
    assert review.suggested_value == "106000"
    assert review.suggestion_reason == "$106,000 is in 2 of 3 rows"
    assert review.options[2] == {
        "raw_row_id": rows[2].id,
        "name": "R0170",
        "source": "County Records",
        "field": "list_price",
        "original": "103000",
        "value": "103000",
        "level": "fine",
        "reason": None,
    }

    assert (zip_change.from_value, zip_change.to_value) == (None, "30383")
    assert (zip_change.rule, zip_change.person) == ("filled from another row", None)
    assert zip_change.raw_row_id == rows[2].id


# The unseen file


def test_waiting_and_rejected_rows_are_saved(database: Engine) -> None:
    import_id = import_file(database, "unseen.csv")
    with database.connect() as connection:
        saved = connection.execute(select(Import).where(Import.id == import_id)).one()
        rows = {row.name: row for row in connection.execute(select(RawRow))}
        review = connection.execute(
            select(Review).where(Review.question == Question.SAME_HOUSE)
        ).one()

    counts = (
        saved.rows_arrived,
        saved.houses_added,
        saved.rows_merged,
        saved.rows_waiting,
        saved.rows_rejected,
        saved.rows_known,
        saved.rows_blank,
    )
    assert counts == (14, 9, 2, 1, 2, 0, 1)
    assert (rows["U09"].result, rows["U10"].result) == ("waiting", "waiting")
    assert rows["U09"].property_id == rows["U10"].property_id == review.property_id
    assert rows["U07"].result == "rejected"
    assert rows["U07"].reason == "The street is missing: no house number"
    assert rows["U07"].property_id is None
    assert rows["U07"].original["address"] == "Oak St"
    # Everything that could tell the two buildings apart, for each row.
    assert {
        (option["name"], option["field"], option["value"]) for option in review.options
    } >= {("U09", "year_built", "1995"), ("U10", "year_built", "2019")}
    assert (review.field, review.suggested_value) == (None, None)


def test_a_file_with_only_rejected_rows_is_saved(database: Engine) -> None:
    rows = [{**read("unseen.csv")[0], "address": ""}]
    save_import(database, "small.csv", rows, IMPORT_DATE)
    assert count_rows(database) == {
        "imports": 1,
        "raw_rows": 1,
        "properties": 0,
        "reviews": 0,
        "changes": 0,
    }


# All saved or nothing


def crash(*_: object) -> None:
    raise RuntimeError("forced")


def lose_connection(connection: Connection, *_: object) -> None:
    connection.execute(text("SELECT pg_terminate_backend(pg_backend_pid())"))


@pytest.mark.parametrize("failure", [crash, lose_connection])
@pytest.mark.parametrize(
    "step", ["save_houses", "save_raw_rows", "save_reviews", "save_changes"]
)
def test_an_error_halfway_saves_nothing(
    database: Engine,
    monkeypatch: pytest.MonkeyPatch,
    step: str,
    failure: Callable[..., None],
) -> None:
    import_file(database, "unseen.csv")
    before = count_rows(database)

    monkeypatch.setattr(importing, step, failure)
    with pytest.raises((RuntimeError, SQLAlchemyError)):
        import_file(database, "messy-properties.csv")
    assert count_rows(database) == before

    # Nothing is left behind that stops the next try.
    monkeypatch.undo()
    import_file(database, "messy-properties.csv")
    assert count_rows(database)["raw_rows"] == before["raw_rows"] + 187


# One at a time


def test_an_import_waits_its_turn_and_then_says_so(
    database: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(importing, "LONGEST_WAIT", "50ms")
    with database.begin() as other_import:
        wait_for_lock(other_import, Lock.IMPORT)
        with pytest.raises(ApiError) as refused:
            import_file(database, "messy-properties.csv")
    assert (refused.value.status, refused.value.code) == (503, "import_busy")
    assert refused.value.message == (
        "Another file is still being imported. Wait a minute and try again."
    )
    assert count_rows(database)["imports"] == 0


# Speed


def test_the_history_is_saved_in_one_batch(database: Engine) -> None:
    with statements(database, "INSERT INTO changes") as seen:
        import_file(database, "messy-properties.csv")
    assert len(seen) == 1
    assert count_rows(database)["changes"] == 482
