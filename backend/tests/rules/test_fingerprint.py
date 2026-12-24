import pytest
from helpers import GOOD_ROW, read_file

from app.rules.fingerprint import fingerprint


def same(changes: dict[str, str]) -> bool:
    return fingerprint({**GOOD_ROW, **changes}) == fingerprint(GOOD_ROW)


@pytest.mark.parametrize(
    "changes",
    [
        {"address": "12 OAK  Street."},
        {"city": "DALLAS "},
        {"state": "Texas"},
        {"zip": "75236-9363"},
        {"source": "partner_feed"},
        {"status": "active"},
        {"list_price": "$200,000.0"},
        {"sqft": "1,500 sqft"},
        {"listed_date": " 2026-05-01 "},
        {"record_id": "R9999"},
        {"id": "P118"},
        {"notes": "a column we don't use"},
    ],
)
def test_the_same_row_written_differently_matches(changes: dict[str, str]) -> None:
    assert same(changes)


@pytest.mark.parametrize("column", GOOD_ROW)
def test_every_column_counts(column: str) -> None:
    assert not same({column: ""})


@pytest.mark.parametrize(
    ("column", "first", "second"),
    [
        ("list_price", "$12", "$1,200"),
        ("sqft", "120", "45000"),
        ("beds", "25", "99"),
        ("zip", "6414", "6415"),
        ("list_price", "call us", "TBC"),
        ("address", "Oak St", "Elm St"),
        ("state", "Texs", "Tx."),
        ("listed_date", "5/1/2026", "2026-05-01"),
    ],
)
def test_values_we_can_not_use_still_tell_rows_apart(
    column: str, first: str, second: str
) -> None:
    rows = [{**GOOD_ROW, column: text} for text in (first, second)]
    assert fingerprint(rows[0]) != fingerprint(rows[1])


def test_an_impossible_value_is_tidied_too() -> None:
    rows = [{**GOOD_ROW, "list_price": text} for text in ("$12", "12.0")]
    assert fingerprint(rows[0]) == fingerprint(rows[1])


def test_a_value_in_another_column_is_another_row() -> None:
    first = {**GOOD_ROW, "beds": "2", "baths": ""}
    second = {**GOOD_ROW, "beds": "", "baths": "2"}
    assert fingerprint(first) != fingerprint(second)


def test_every_row_of_the_challenge_file_is_different() -> None:
    rows = read_file("messy-properties.csv")
    assert len({fingerprint(row) for row in rows}) == len(rows) == 187
