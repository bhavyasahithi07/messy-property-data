"""A small invented file. The expected results were written by hand first."""

from datetime import date
from decimal import Decimal

import pytest
from helpers import IMPORT_DATE, read_file

from app.rules.clean_file import CleanFile, SourceCount, clean_file
from app.rules.fixes import FixRule
from app.rules.merge import House, Question, Rule, Status
from app.rules.rows import Field


@pytest.fixture(scope="module")
def unseen() -> CleanFile:
    return clean_file(read_file("unseen.csv"), IMPORT_DATE)


@pytest.fixture(scope="module")
def houses(unseen: CleanFile) -> dict[tuple[str, ...], House]:
    return {house.rows: house for house in unseen.houses}


EXPECTED_HOUSES = {
    ("U01", "U02"): ("100 Cedar St", None, "Austin", "TX", Status.REVIEW),
    ("U03", "U04"): ("22 Elm Ave", "A", "Dallas", "TX", Status.COMPLETE),
    ("U05",): ("22 Elm Ave", "B", "Dallas", "TX", Status.COMPLETE),
    ("U08",): ("5 Palm Dr", None, "Miami", "FL", Status.REVIEW),
    ("U09", "U10"): ("40 Lake Rd", None, "Dallas", "TX", Status.REVIEW),
    ("U11",): ("7 Main St", None, "Springfield", "IL", Status.COMPLETE),
    ("U12",): ("7 Main St", None, "Springfield", "MO", Status.COMPLETE),
    ("U13",): ("9 River Rd", "3", "Cañon City", "CO", Status.COMPLETE),
    ("U14",): ("11 River Rd", None, "Cañon City", "CO", Status.GAPS),
}


def test_rows_become_the_expected_houses(
    houses: dict[tuple[str, ...], House],
) -> None:
    actual = {
        rows: (
            house.key.street,
            house.key.unit,
            house.key.city,
            house.key.state,
            house.status,
        )
        for rows, house in houses.items()
    }
    assert actual == EXPECTED_HOUSES


def test_totals(unseen: CleanFile) -> None:
    report = unseen.report
    assert report.blank_rows == 1
    assert (report.rows, report.houses, report.rejected) == (14, 9, 2)
    # U02 and U04 are merged. U10 may be another house, so it only waits.
    assert (report.merged, report.waiting) == (2, 1)
    assert (report.complete, report.gaps, report.review) == (5, 1, 3)
    # Austin twice, Miami, Springfield twice and Cañon City twice.
    assert report.unrecognised_cities == 7
    assert report.future_dates == 0


def test_problems(unseen: CleanFile) -> None:
    report = unseen.report
    before = {field: n for field, n in report.problems_before.items() if n}
    after = {field: n for field, n in report.problems_after.items() if n}
    assert before == {Field.LIST_PRICE: 1, Field.BEDS: 1, Field.ZIP: 1}
    assert after == {Field.LIST_PRICE: 1, Field.BEDS: 1}
    assert report.conflicts == {Field.LIST_PRICE: 1}
    assert report.same_house_questions == 1


def test_clean_on_arrival(unseen: CleanFile) -> None:
    assert unseen.report.clean_on_arrival == SourceCount(9, 14)
    assert unseen.report.clean_by_source == {
        "Zillow": SourceCount(2, 3),
        "County Records": SourceCount(2, 2),
        "Partner Feed": SourceCount(2, 3),
        "Agent Spreadsheet": SourceCount(1, 2),
        "Legacy": SourceCount(1, 2),
        "Manual Entry": SourceCount(1, 2),
    }


def test_fixes(unseen: CleanFile) -> None:
    assert unseen.report.fixes == {
        FixRule.FORMAT: {
            "address": 4,
            "city": 1,
            "source": 5,
            "list_price": 1,
            "sqft": 1,
            "status": 1,
            "listed_date": 3,
        },
        FixRule.SOURCE_NAME: {"source": 2},
        FixRule.DATE_ORDER: {"listed_date": 1},
        FixRule.GAP_FILLED: {"zip": 1},
    }


def test_rejected_rows_have_reasons_and_spreadsheet_row_numbers(
    unseen: CleanFile,
) -> None:
    # The blank row is row 7, so U06 and U07 are rows 8 and 9.
    assert [(row.number, row.name, row.reasons) for row in unseen.rejected] == [
        (8, "U06", ("The street is missing: blank",)),
        (9, "U07", ("The street is missing: no house number",)),
    ]


def test_slashes_are_day_first_in_this_file(
    houses: dict[tuple[str, ...], House],
) -> None:
    _, u02 = houses["U01", "U02"].values[Field.LISTED_DATE].cells
    assert u02.original == "10/7/2026"
    assert u02.value == date(2026, 7, 10)
    assert u02.note == "day first, learned from 3 dates"


def test_new_source_loses_a_tie(houses: dict[tuple[str, ...], House]) -> None:
    [review] = houses["U01", "U02"].reviews
    assert review.suggestion is not None
    assert (review.suggestion.value, review.suggestion.row) == (Decimal(310000), "U02")
    assert review.suggestion.reason == (
        "$300,000 and $310,000 are equally common. "
        "County Records comes before Zillow for this field"
    )


def test_twelve_million_dollar_house_waits_for_a_person(
    houses: dict[tuple[str, ...], House],
) -> None:
    palm = houses[("U08",)]
    [review] = palm.reviews
    assert review.field == Field.LIST_PRICE
    assert review.suggestion is None
    assert review.reason == (
        "No usable value: U08 (Price $12,000,000 is at or above the $9,999,999 limit)"
    )
    assert palm.missing_fields == ["arv_estimate"]


def test_different_years_ask_if_it_is_one_house(
    houses: dict[tuple[str, ...], House],
) -> None:
    [review] = houses["U09", "U10"].reviews
    assert review.question == Question.SAME_HOUSE
    assert review.reason == "Year built differs: 1995 (U09), 2019 (U10)"


def test_gap_is_filled_and_listing_is_the_latest(
    houses: dict[tuple[str, ...], House],
) -> None:
    elm = houses["U03", "U04"].values
    assert (elm[Field.ZIP].value, elm[Field.ZIP].row) == ("75201", "U03")
    assert elm[Field.ZIP].rule == Rule.GAP_FILLED
    assert elm[Field.LISTED_DATE].value == date(2026, 6, 1)
    assert elm[Field.STATUS].value == "Active"
    assert elm[Field.DAYS_LISTED].value == 9


def test_quotes_and_commas_inside_values(
    houses: dict[tuple[str, ...], House],
) -> None:
    river = houses[("U13",)].values
    assert river[Field.LIST_PRICE].value == Decimal(250000)
    assert river[Field.SQFT].value == 1800
    assert river[Field.STATUS].value == "Active"
    # The original keeps its quotes.
    assert river[Field.STATUS].cells[0].original == '"Active"'
