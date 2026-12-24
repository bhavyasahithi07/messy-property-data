from decimal import Decimal

import pytest

from app.rules.format import (
    Problem,
    Reading,
    read_label,
    read_number,
    read_source,
    read_state,
    read_text,
    read_zip,
)

BLANK_CELLS = ["", "   ", "N/A", "n/a", "null", "None", " - "]


@pytest.mark.parametrize(
    ("cell", "expected"),
    [
        ("$144,000.0", "144000"),
        ("2,630 sqft", "2630"),
        ("2630 SQFT", "2630"),
        (" 147000 ", "147000"),
        ("$12,000,000", "12000000"),
        ("2.5", "2.5"),
        ("2.50", "2.5"),
        ("0", "0"),
        # Read as it is written, so the limits can call it impossible.
        ("-5000", "-5000"),
    ],
)
def test_number_is_read(cell: str, expected: str) -> None:
    reading = read_number(cell)
    assert reading.problem is None
    # Compared as text because 144000 and 144000.0 are equal as numbers, but
    # must also look the same when rows are compared.
    assert str(reading.value) == expected


@pytest.mark.parametrize(
    "cell",
    ["call for price", "150k", "1,50", "1234,567", "1.200.000", "2 acres", "$", "٣"],
)
def test_unclear_number_is_not_guessed(cell: str) -> None:
    assert read_number(cell) == Reading(None, Problem.UNREADABLE)


def test_very_long_number_is_kept_exactly() -> None:
    digits = "9" * 60
    assert read_number(digits) == Reading(Decimal(digits))


@pytest.mark.parametrize("cell", BLANK_CELLS)
def test_blank_cells_are_blank_in_every_reader(cell: str) -> None:
    for read in (read_number, read_text, read_label, read_state, read_zip):
        assert read(cell) == Reading(None, Problem.BLANK)


@pytest.mark.parametrize(
    ("cell", "expected"),
    [("Fort Worth ", "Fort Worth"), ("  9678   Magnolia Ct", "9678 Magnolia Ct")],
)
def test_text_loses_extra_spaces(cell: str, expected: str) -> None:
    assert read_text(cell) == Reading(expected)


@pytest.mark.parametrize(
    ("cell", "expected"),
    [
        ("county_records", "County Records"),
        ("County Records", "County Records"),
        ("LEGACY", "Legacy"),
        ("manual entry", "Manual Entry"),
        ("Single-Family", "Single Family"),
        ("single family", "Single Family"),
    ],
)
def test_label_has_one_spelling(cell: str, expected: str) -> None:
    assert read_label(cell) == Reading(expected)


@pytest.mark.parametrize(
    ("cell", "expected"),
    [
        ("TX", "TX"),
        (" tx ", "TX"),
        ("Texas", "TX"),
        ("NORTH  CAROLINA", "NC"),
        ("DC", "DC"),
        ("Puerto Rico", "PR"),
    ],
)
def test_state_becomes_a_code(cell: str, expected: str) -> None:
    assert read_state(cell) == Reading(expected)


@pytest.mark.parametrize("cell", ["ZZ", "Ontario", "Texs", "T X"])
def test_unknown_state_is_unreadable(cell: str) -> None:
    assert read_state(cell) == Reading(None, Problem.UNREADABLE)


@pytest.mark.parametrize(
    ("cell", "expected"),
    [("75236", "75236"), ("75236-9363", "75236"), ("02134", "02134")],
)
def test_zip_keeps_five_digits(cell: str, expected: str) -> None:
    assert read_zip(cell) == Reading(expected)


@pytest.mark.parametrize("cell", ["6414", "752361", "75236-93", "7523A", "٧٥٢٣٦"])
def test_incomplete_zip_is_not_guessed(cell: str) -> None:
    assert read_zip(cell) == Reading(None, Problem.UNREADABLE)


@pytest.mark.parametrize(
    ("cell", "expected"),
    [
        ("Agent Listing", "Agent Spreadsheet"),
        ("agent_listing", "Agent Spreadsheet"),
        ("agent spreadsheet", "Agent Spreadsheet"),
        ("Legacy System", "Legacy"),
        ("LEGACY", "Legacy"),
        ("Zillow", "Zillow"),
    ],
)
def test_source_has_one_name(cell: str, expected: str) -> None:
    assert read_source(cell) == Reading(expected)


@pytest.mark.parametrize("cell", ['"Fort Worth"', '""Fort Worth""', ' "Fort Worth '])
def test_extra_quotes_around_a_value_are_dropped(cell: str) -> None:
    assert read_text(cell) == Reading("Fort Worth")


def test_quotes_with_nothing_inside_are_blank() -> None:
    assert read_text('""') == Reading(None, Problem.BLANK)


def test_quoted_number_is_read() -> None:
    assert read_number('"$250,000"') == Reading(Decimal(250000))


def test_accent_written_as_two_characters_becomes_one() -> None:
    # Some computers save ñ as an n followed by a separate tilde.
    assert read_text("Can\u0303on City") == Reading("Ca\u00f1on City")
