"""Uploading rows we already have adds nothing."""

import random
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from typing import Any

import pytest
from helpers import GOOD_ROW, IMPORT_DATE, read_file, to_csv
from sqlalchemy import Engine, Row, func, select

from app.importing import import_csv
from app.tables import Base, Import, Property, RawRow

MESSY = "messy-properties.csv"


def send(
    database: Engine, *changes: dict[str, str], day: date = IMPORT_DATE
) -> Row[Any]:
    return send_rows(database, [{**GOOD_ROW, **change} for change in changes], day)


def send_rows(
    database: Engine, rows: list[dict[str, str]], day: date = IMPORT_DATE
) -> Row[Any]:
    import_id = import_csv(database, "file.csv", to_csv(rows), day)
    with database.connect() as connection:
        return connection.execute(select(Import).where(Import.id == import_id)).one()


def table_sizes(database: Engine) -> dict[str, int]:
    with database.connect() as connection:
        return {
            name: connection.scalar(select(func.count()).select_from(table)) or 0
            for name, table in Base.metadata.tables.items()
        }


def test_the_same_file_a_year_later_adds_nothing(database: Engine) -> None:
    rows = read_file(MESSY)
    first = send_rows(database, rows, date(2026, 12, 23))
    before = table_sizes(database)

    second = send_rows(database, rows, date(2027, 12, 23))

    assert (first.houses_added, first.rows_known) == (120, 0)
    assert (second.rows_arrived, second.rows_known) == (187, 187)
    assert (second.houses_added, second.rows_merged, second.rows_waiting) == (0, 0, 0)
    assert table_sizes(database) == {**before, "imports": 2}
    assert before["properties"] == 120


def test_known_rows_are_not_in_clean_on_arrival(database: Engine) -> None:
    rows = read_file(MESSY)
    send_rows(database, rows)
    new = {**GOOD_ROW, "source": "Legacy"}

    again = send_rows(database, rows)
    mixed = send_rows(database, [*rows, new])

    assert again.details["clean_on_arrival"] == {"clean": 0, "rows": 0}
    assert again.details["clean_by_source"] == []
    assert mixed.details["clean_by_source"] == [
        {"source": "Legacy", "clean": 1, "rows": 1}
    ]
    assert (mixed.rows_known, mixed.houses_added) == (187, 1)


def test_a_row_repeated_in_one_file_is_saved_once(database: Engine) -> None:
    copy = {"record_id": "R2", "address": "12 OAK STREET", "list_price": "$200,000"}
    saved = send(database, {"record_id": "R1"}, copy)
    assert (saved.rows_arrived, saved.houses_added, saved.rows_known) == (2, 1, 1)
    assert saved.rows_merged == 0
    assert table_sizes(database)["raw_rows"] == 1


@pytest.mark.parametrize(
    ("first", "second", "known"), [("$12", "$1,200", 0), ("$12", "12.0", 1)]
)
def test_impossible_prices_tell_rows_apart(
    database: Engine, first: str, second: str, known: int
) -> None:
    saved = send(database, {"list_price": first}, {"list_price": second})
    assert saved.rows_known == known
    assert table_sizes(database)["raw_rows"] == 2 - known


def test_a_rejected_row_is_known_the_second_time(database: Engine) -> None:
    send(database, {"address": "Oak St"})
    again = send(database, {"address": "Oak St"})
    assert (again.rows_rejected, again.rows_known) == (0, 1)


def test_blank_rows_are_never_known(database: Engine) -> None:
    blank = dict.fromkeys(GOOD_ROW, "")
    saved = send(database, blank, {}, blank)
    assert (saved.rows_arrived, saved.rows_blank, saved.rows_known) == (1, 2, 0)


def test_dates_are_learned_from_known_rows_too(database: Engine) -> None:
    clear = [
        {"address": f"{number} Elm St", "listed_date": f"5/{number}/2026"}
        for number in (20, 21, 22)
    ]
    send(database, *clear)
    send(database, *clear, {"listed_date": "3/4/2026"})
    with database.connect() as connection:
        listed = connection.scalar(
            select(Property.listed_date).where(Property.street == "12 Oak St")
        )
    assert listed == date(2026, 3, 4)


def test_two_uploads_at_once_give_the_same_result(database: Engine) -> None:
    rows = read_file(MESSY)
    with ThreadPoolExecutor() as pool:
        runs = [pool.submit(send_rows, database, rows) for _ in range(2)]
        known = sorted(run.result().rows_known for run in runs)
    assert known == [0, 187]
    sizes = table_sizes(database)
    assert (sizes["raw_rows"], sizes["properties"], sizes["reviews"]) == (187, 120, 15)


def test_the_first_copy_is_the_one_that_is_kept(database: Engine) -> None:
    send(database, {"record_id": "R1"}, {"record_id": "R2"})
    with database.connect() as connection:
        assert connection.scalars(select(RawRow.name)).all() == ["R1"]


@pytest.mark.parametrize("seed", range(4))
def test_a_file_split_in_two_gives_the_same_houses(database: Engine, seed: int) -> None:
    rows = read_file(MESSY)
    random.Random(seed).shuffle(rows)

    first, second = send_rows(database, rows[:90]), send_rows(database, rows[90:])
    again = send_rows(database, rows)

    assert first.houses_added + second.houses_added == 120
    assert first.rows_merged + second.rows_merged == 67
    assert (again.rows_known, table_sizes(database)["raw_rows"]) == (187, 187)
    with database.connect() as connection:
        addresses = connection.execute(
            select(Property.street, Property.unit, Property.city, Property.state)
        ).all()
    assert len(addresses) == len(set(addresses)) == 120
