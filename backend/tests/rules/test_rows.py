from datetime import date
from decimal import Decimal

import pytest
from helpers import GOOD_ROW, IMPORT_DATE, make_rows

from app.rules.limits import Level
from app.rules.rows import Field, RejectedRow, read_row


def test_good_row_has_a_fine_value_in_every_field() -> None:
    [row] = make_rows({})
    assert {cell.level for cell in row.cells.values()} == {Level.FINE}
    assert set(row.cells) == set(Field)
    assert row.cells[Field.LIST_PRICE].value == Decimal(200000)
    assert row.cells[Field.LISTED_DATE].value == date(2026, 5, 1)


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ({"address": "Oak St"}, "The street is missing: no house number"),
        ({"address": ""}, "The street is missing: blank"),
        ({"city": " "}, "The city is missing: blank"),
        ({"state": "Texs"}, "The state is missing: unreadable"),
    ],
)
def test_row_without_a_place_is_rejected(change: dict[str, str], reason: str) -> None:
    row = read_row(7, {"record_id": "R6", **GOOD_ROW, **change}, {}, IMPORT_DATE)
    assert row == RejectedRow(
        number=7, name="R6", source="Partner Feed", reasons=(reason,)
    )


def test_every_reason_for_a_rejection_is_listed() -> None:
    row = read_row(7, {**GOOD_ROW, "city": "", "state": ""}, {}, IMPORT_DATE)
    assert isinstance(row, RejectedRow)
    assert len(row.reasons) == 2


@pytest.mark.parametrize(
    ("change", "field", "level", "reason"),
    [
        ({"zip": "6414"}, Field.ZIP, Level.MISSING, "unreadable"),
        ({"beds": ""}, Field.BEDS, Level.MISSING, "blank"),
        (
            {"beds": "25"},
            Field.BEDS,
            Level.MISSING,
            "Beds 25 is above the 20 maximum",
        ),
        (
            {"year_built": "2028"},
            Field.YEAR_BUILT,
            Level.MISSING,
            "Year built 2028 is above the 2027 maximum",
        ),
        (
            {"arv_estimate": "0"},
            Field.ARV,
            Level.MISSING,
            "ARV $0 is below the $5,000 minimum",
        ),
        (
            {"list_price": "12"},
            Field.LIST_PRICE,
            Level.IMPOSSIBLE,
            "Price $12 is below the $5,000 minimum",
        ),
        (
            {"list_price": "50000"},
            Field.LIST_PRICE,
            Level.SUSPICIOUS,
            "Price $50,000 is under 30% of the $250,000 ARV",
        ),
        (
            {"sqft": "400"},
            Field.SQFT,
            Level.SUSPICIOUS,
            "Sqft 400 is unusually small (300 to 500)",
        ),
    ],
)
def test_problem_keeps_its_level_reason_and_original(
    change: dict[str, str], field: Field, level: Level, reason: str
) -> None:
    [row] = make_rows(change)
    cell = row.cells[field]
    assert (cell.level, cell.reason) == (level, reason)
    assert cell.original == change[field.value]


def test_impossible_price_keeps_its_value_for_the_reviewer() -> None:
    [row] = make_rows({"list_price": "12000000"})
    assert row.cells[Field.LIST_PRICE].value == Decimal(12_000_000)


def test_date_keeps_how_it_was_read() -> None:
    [row] = make_rows({"listed_date": "17-11-2026"})
    cell = row.cells[Field.LISTED_DATE]
    assert cell.note == "day first, the only way to read it"


def test_missing_columns_are_blank_and_the_row_number_is_its_name() -> None:
    cells = {"address": "12 Oak St", "city": "Dallas", "state": "TX"}
    row = read_row(7, cells, {}, IMPORT_DATE)
    assert not isinstance(row, RejectedRow)
    assert row.origin.name == "row 7"
    assert row.origin.source is None
    assert {cell.reason for cell in row.cells.values()} == {"blank"}
