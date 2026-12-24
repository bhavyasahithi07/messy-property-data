import re
from datetime import date
from pathlib import Path

import pytest

import app.rules
from app.rules.dates import DateReading, learn_orders, read_date

IMPORT_DATE = date(2026, 12, 23)
DAY_FIRST_DASHES = ["17-11-2026", "27-05-2026", "24-03-2026"]
MONTH_FIRST_SLASHES = ["5/25/2026", "11/24/2026", "11/26/2026"]
UNCLEAR_DASH = "02-04-2026"
UNCLEAR_SLASH = "10/7/2026"


def read(cell: str, file: list[str], import_date: date = IMPORT_DATE) -> DateReading:
    return read_date(cell, learn_orders(file), import_date)


# Learning from the file


def test_dashes_are_learned_as_day_first() -> None:
    assert read(UNCLEAR_DASH, DAY_FIRST_DASHES) == DateReading(
        original=UNCLEAR_DASH,
        value=date(2026, 4, 2),
        how="day first, learned from 3 dates",
    )


def test_slashes_are_learned_as_month_first() -> None:
    assert read(UNCLEAR_SLASH, MONTH_FIRST_SLASHES) == DateReading(
        original=UNCLEAR_SLASH,
        value=date(2026, 10, 7),
        how="month first, learned from 3 dates",
    )


def test_another_file_can_use_slashes_day_first() -> None:
    day_first_slashes = ["17/11/2026", "27/05/2026", "24/03/2026"]
    assert read(UNCLEAR_SLASH, day_first_slashes).value == date(2026, 7, 10)


def test_three_clear_dates_are_enough() -> None:
    assert read(UNCLEAR_DASH, DAY_FIRST_DASHES[:3]).value == date(2026, 4, 2)


@pytest.mark.parametrize(
    ("clear_dates", "found"),
    [(2, "2 clear dates"), (1, "1 clear date"), (0, "0 clear dates")],
)
def test_fewer_than_three_clear_dates_leave_a_blank(
    clear_dates: int, found: str
) -> None:
    assert read(UNCLEAR_DASH, DAY_FIRST_DASHES[:clear_dates]) == DateReading(
        original=UNCLEAR_DASH,
        value=None,
        problem="02-04-2026 could be 2 Apr 2026 or 4 Feb 2026. "
        f"The file has {found} with dashes, and 3 are needed",
    )


def test_contradiction_leaves_unclear_dates_blank() -> None:
    file = [*DAY_FIRST_DASHES, "05-25-2026"]
    assert read(UNCLEAR_DASH, file) == DateReading(
        original=UNCLEAR_DASH,
        value=None,
        problem="02-04-2026 could be 2 Apr 2026 or 4 Feb 2026. "
        "Clear dates with dashes disagree: 3 day first, 1 month first",
    )


def test_contradiction_leaves_clear_dates_alone() -> None:
    file = [*DAY_FIRST_DASHES, "05-25-2026"]
    assert read("17-11-2026", file).value == date(2026, 11, 17)
    assert read("05-25-2026", file).value == date(2026, 5, 25)


def test_dashes_and_slashes_are_learned_separately() -> None:
    file = [*DAY_FIRST_DASHES, "05-25-2026", *MONTH_FIRST_SLASHES]
    assert read(UNCLEAR_DASH, file).value is None
    assert read(UNCLEAR_SLASH, file).value == date(2026, 10, 7)


@pytest.mark.parametrize(
    "not_evidence",
    [
        "31-02-2026",  # Doesn't exist.
        "25-25-2026",  # Doesn't exist.
        "08-08-2026",  # The same either way.
        "03-05-2026",  # Unclear itself.
        "2026-11-17",  # Starts with the year.
        "",
    ],
)
def test_some_dates_are_not_evidence(not_evidence: str) -> None:
    file = [*DAY_FIRST_DASHES[:2], not_evidence, not_evidence]
    assert read(UNCLEAR_DASH, file).value is None


def test_date_that_does_not_exist_is_not_a_contradiction() -> None:
    # 30 February written month first.
    file = [*DAY_FIRST_DASHES, "02-30-2026"]
    assert read(UNCLEAR_DASH, file).value == date(2026, 4, 2)


# Dates that need no learning


@pytest.mark.parametrize(
    ("cell", "expected", "how"),
    [
        ("2026-03-09", date(2026, 3, 9), "year first"),
        ("2026/10/11", date(2026, 10, 11), "year first"),
        ("17-11-2026", date(2026, 11, 17), "day first, the only way to read it"),
        ("5/25/2026", date(2026, 5, 25), "month first, the only way to read it"),
        ("08-08-2026", date(2026, 8, 8), "the same day first or month first"),
        (" 5/25/2026 ", date(2026, 5, 25), "month first, the only way to read it"),
    ],
)
def test_clear_date_needs_no_evidence(cell: str, expected: date, how: str) -> None:
    assert read(cell, []) == DateReading(original=cell, value=expected, how=how)


# Dates that stay blank


@pytest.mark.parametrize(
    "cell", ["31-02-2026", "25/25/2026", "02/30/2026", "2026-13-01", "2026-02-29"]
)
def test_date_that_does_not_exist_is_blank(cell: str) -> None:
    file = [*DAY_FIRST_DASHES, *MONTH_FIRST_SLASHES]
    assert read(cell, file) == DateReading(
        original=cell, value=None, problem=f"{cell} is not a real date"
    )


def test_leap_day_exists_in_a_leap_year() -> None:
    assert read("29-02-2024", []).value == date(2024, 2, 29)


@pytest.mark.parametrize(
    "cell", ["17 Nov 2026", "17.11.2026", "17/11/26", "17-11/2026", "soon"]
)
def test_other_styles_are_blank(cell: str) -> None:
    assert read(cell, []) == DateReading(
        original=cell, value=None, problem=f"{cell} is not in a date style we read"
    )


@pytest.mark.parametrize("cell", ["", "  ", "N/A"])
def test_blank_date_is_blank(cell: str) -> None:
    assert read(cell, []) == DateReading(original=cell, value=None, problem="blank")


# Future dates


def test_r0018_is_in_the_future() -> None:
    assert read("27-12-2026", []) == DateReading(
        original="27-12-2026",
        value=None,
        how="day first, the only way to read it",
        problem="27 Dec 2026 is after the import date, 23 Dec 2026",
    )


@pytest.mark.parametrize(
    ("cell", "expected"),
    [
        ("2026-12-22", date(2026, 12, 22)),
        ("2026-12-23", date(2026, 12, 23)),
        ("2026-12-24", None),
    ],
)
def test_import_day_is_the_last_day_allowed(cell: str, expected: date | None) -> None:
    assert read(cell, []).value == expected


def test_learned_order_is_not_swapped_to_avoid_the_future() -> None:
    # Day first is 5 June. Month first, 6 May, would be in the past.
    reading = read("05-06-2026", DAY_FIRST_DASHES, import_date=date(2026, 5, 20))
    assert reading == DateReading(
        original="05-06-2026",
        value=None,
        how="day first, learned from 3 dates",
        problem="5 Jun 2026 is after the import date, 20 May 2026",
    )


def test_the_import_date_decides_what_is_future() -> None:
    assert read("2030-01-01", [], import_date=date(2030, 1, 1)).value is not None
    assert read("2020-01-01", [], import_date=date(2019, 1, 1)).value is None


def test_no_rule_reads_the_clock() -> None:
    files = list(Path(app.rules.__path__[0]).glob("*.py"))
    assert files
    for file in files:
        source = file.read_text(encoding="utf-8")
        assert not re.search(r"\b(today|now|utcnow|time)\(", source), file.name
